"""Markdown and CSV reporting for assessment results."""

from __future__ import annotations

import csv
import io
from datetime import date
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Union

from .assessment import AssessmentResult, CAPABILITY_LEVELS, capability_label, capability_level
from .domains import DOMAINS, DOMAIN_NAMES, get_objective
from .gap import Gap, build_gaps, prioritise, rank_gaps

PathLike = Union[str, Path]


def _fmt(value: float) -> str:
    return f"{float(value):.2f}"


def _domain_order(domain: str) -> int:
    try:
        return DOMAINS.index(domain)
    except ValueError:
        return len(DOMAINS)


def _domain_summary_lines(result: AssessmentResult) -> List[str]:
    lines = [
        "| Domain | Name | Objectives | Avg capability | Target | Gap |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for domain in DOMAINS:
        objectives = [
            code
            for code in result.objective_scores
            if get_objective(code).domain == domain
        ]
        if not objectives:
            continue
        score = result.domain_scores.get(domain, 0.0)
        gap = max(0.0, float(result.target_level) - score)
        lines.append(
            f"| {domain} | {DOMAIN_NAMES[domain]} | {len(objectives)} | "
            f"{_fmt(score)} | {_fmt(result.target_level)} | {_fmt(gap)} |"
        )
    return lines


def _capability_distribution_lines(result: AssessmentResult) -> List[str]:
    counts: Dict[int, int] = {level: 0 for level in CAPABILITY_LEVELS}
    for score in result.objective_scores.values():
        counts[capability_level(score)] += 1

    lines = [
        "| Level | Name | Objectives |",
        "| ---: | --- | ---: |",
    ]
    for level in sorted(CAPABILITY_LEVELS):
        lines.append(f"| {level} | {CAPABILITY_LEVELS[level]} | {counts[level]} |")
    return lines


def _gap_table(gaps: Iterable[Gap]) -> List[str]:
    lines = [
        "| Rank | Code | Objective | Current | Target | Gap | Weight | Priority |",
        "| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for rank, gap in enumerate(gaps, start=1):
        lines.append(
            f"| {rank} | {gap.code} | {gap.title} | {_fmt(gap.current)} | "
            f"{_fmt(gap.target)} | {_fmt(gap.gap)} | {_fmt(gap.weight)} | "
            f"{_fmt(gap.priority)} |"
        )
    return lines


def render_markdown(
    result: AssessmentResult,
    gaps: Optional[Iterable[Gap]] = None,
    title: str = "IT Governance Assessment Report",
    respondent: Optional[str] = None,
    generated_on: Optional[str] = None,
    limit: int = 10,
) -> str:
    """Render a complete Markdown report.

    Args:
        result: assessment scores.
        gaps: optional pre-built gaps; ranked automatically when omitted.
        title: report heading.
        respondent: optional respondent label (use dummy data only).
        generated_on: optional ISO date string; defaults to today.
        limit: maximum number of gaps in the Top Gaps section.
    """

    generated = generated_on or date.today().isoformat()
    if gaps is None:
        ranked = prioritise(result)
    else:
        ranked = rank_gaps(gaps)
    positive_gaps = [gap for gap in ranked if gap.gap > 0]
    top_gaps = positive_gaps[: max(0, limit)]

    below_target = sum(
        1 for score in result.objective_scores.values() if score < result.target_level
    )
    at_or_above = len(result.objective_scores) - below_target

    lines: List[str] = [f"# {title}", ""]
    lines.append(f"- Generated: {generated}")
    if respondent:
        lines.append(f"- Respondent: {respondent}")
    lines.append(f"- Target capability level: {_fmt(result.target_level)}")
    lines.append(f"- Objectives assessed: {len(result.objective_scores)}")
    lines.append(f"- Questions answered: {result.questions_answered}")
    lines.append("")

    lines += [
        "## Executive Summary",
        "",
        (
            "The weighted overall capability score is "
            f"**{_fmt(result.overall_score)}** against a target of "
            f"**{_fmt(result.target_level)}**."
        ),
        "",
        f"- Objectives below target: {below_target}",
        f"- Objectives at or above target: {at_or_above}",
    ]
    if result.domain_scores:
        strongest = max(result.domain_scores, key=lambda domain: result.domain_scores[domain])
        weakest = min(result.domain_scores, key=lambda domain: result.domain_scores[domain])
        lines.append(
            f"- Strongest domain: **{strongest}** "
            f"({DOMAIN_NAMES[strongest]}, {_fmt(result.domain_scores[strongest])})"
        )
        lines.append(
            f"- Weakest domain: **{weakest}** "
            f"({DOMAIN_NAMES[weakest]}, {_fmt(result.domain_scores[weakest])})"
        )
    lines.append("")

    lines += ["## Domain Summary", ""]
    lines += _domain_summary_lines(result)
    lines.append("")

    lines += ["## Capability Distribution", ""]
    lines += _capability_distribution_lines(result)
    lines.append("")

    lines += ["## Top Gaps", ""]
    if top_gaps:
        lines += _gap_table(top_gaps)
    else:
        lines.append("All assessed objectives meet or exceed the target level.")
    lines.append("")

    lines += ["## Recommendations", ""]
    if top_gaps:
        for index, gap in enumerate(top_gaps[:5], start=1):
            lines.append(f"{index}. **{gap.code}** ({gap.title}): {gap.recommendation}")
    else:
        lines.append("No remediation actions are required at this time.")
    lines.append("")

    lines += ["## Objective Detail", ""]
    lines += [
        "| Code | Domain | Objective | Capability | Achieved level | Target | Gap |",
        "| --- | --- | --- | ---: | --- | ---: | ---: |",
    ]
    ordered_codes = sorted(
        result.objective_scores,
        key=lambda code: (_domain_order(get_objective(code).domain), code),
    )
    for code in ordered_codes:
        objective = get_objective(code)
        score = result.objective_scores[code]
        gap = max(0.0, float(result.target_level) - score)
        lines.append(
            f"| {code} | {objective.domain} | {objective.title} | {_fmt(score)} | "
            f"{capability_label(score)} | {_fmt(result.target_level)} | {_fmt(gap)} |"
        )
    lines.append("")

    lines += [
        "## Method and Disclaimer",
        "",
        "### Scoring method",
        "",
        "- Each question is answered on a capability scale from 0 (Incomplete) to 5 (Optimising).",
        "- An objective score is the weighted mean of its question levels.",
        "- A domain score is the weighted mean of the objective scores in that domain.",
        "- The overall score is the weighted mean of all objective scores.",
        "- Gap = max(0, target - current). Priority = gap x objective weight.",
        "- Scores are rounded to two decimals for presentation.",
        "",
        "### Disclaimer",
        "",
        (
            "The objective registry and questionnaire in this project are "
            "illustrative teaching material inspired by COBIT 2019 concepts. "
            "They are not an official COBIT publication, not a substitute for "
            "the official framework, and are not endorsed by ISACA. Do not use "
            "this toolkit as the sole basis for audit, certification or "
            "compliance decisions."
        ),
        "",
    ]

    return "\n".join(lines)


def to_csv(result: AssessmentResult, gaps: Optional[Iterable[Gap]] = None) -> str:
    """Return objective-level results as CSV text."""

    gap_map = {gap.code: gap for gap in (gaps if gaps is not None else build_gaps(result))}
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(
        [
            "code",
            "domain",
            "title",
            "current_level",
            "target_level",
            "gap",
            "weight",
            "priority",
        ]
    )
    for code in sorted(result.objective_scores):
        objective = get_objective(code)
        score = result.objective_scores[code]
        gap = gap_map.get(code)
        if gap is None:
            weight = float(result.objective_weights.get(code, 1.0))
            gap_value = round(max(0.0, float(result.target_level) - score), 2)
            priority = round(gap_value * weight, 2)
        else:
            weight = gap.weight
            gap_value = gap.gap
            priority = gap.priority
        writer.writerow(
            [
                code,
                objective.domain,
                objective.title,
                _fmt(score),
                _fmt(result.target_level),
                _fmt(gap_value),
                _fmt(weight),
                _fmt(priority),
            ]
        )
    return buffer.getvalue()


def export_csv(
    result: AssessmentResult,
    path: PathLike,
    gaps: Optional[Iterable[Gap]] = None,
) -> None:
    """Write objective-level results to ``path`` as UTF-8 CSV."""

    Path(path).write_text(to_csv(result, gaps), encoding="utf-8")


def write_report(
    result: AssessmentResult,
    markdown_path: PathLike,
    csv_path: Optional[PathLike] = None,
    gaps: Optional[Iterable[Gap]] = None,
    **markdown_options: Any,
) -> str:
    """Write the Markdown report (and optional CSV) and return the Markdown.

    Extra keyword arguments are forwarded to :func:`render_markdown`.
    """

    markdown = render_markdown(result, gaps=gaps, **markdown_options)
    Path(markdown_path).write_text(markdown, encoding="utf-8")
    if csv_path is not None:
        export_csv(result, csv_path, gaps=gaps)
    return markdown
