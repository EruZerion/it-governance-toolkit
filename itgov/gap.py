"""Gap analysis against a target capability level.

A gap is the non-negative distance between the target level and the current
objective score. Priorities combine the size of the gap with the objective's
weight, so heavily weighted objectives rise to the top of the remediation list.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List

from .assessment import AssessmentResult
from .domains import get_objective


@dataclass(frozen=True)
class Gap:
    """One objective compared against the target capability level."""

    code: str
    title: str
    domain: str
    current: float
    target: float
    weight: float

    @property
    def gap(self) -> float:
        """Distance still to close (never negative)."""

        return round(max(0.0, float(self.target) - float(self.current)), 2)

    @property
    def priority(self) -> float:
        """Gap multiplied by the objective weight."""

        return round(self.gap * float(self.weight), 2)

    @property
    def recommendation(self) -> str:
        """Suggested remediation text for this gap."""

        return recommendation_for(self)


def recommendation_for(gap: Gap) -> str:
    """Return remediation guidance based on the size of ``gap``."""

    if gap.gap <= 0:
        return (
            f"Maintain current practices for {gap.code} ({gap.title}) and "
            "re-assess periodically to protect the achieved level."
        )
    if gap.gap <= 1:
        return (
            f"Close minor gaps in {gap.code} ({gap.title}) by documenting "
            "existing practices, assigning an owner and keeping evidence."
        )
    if gap.gap <= 2:
        return (
            f"Standardise {gap.code} ({gap.title}): define the process, roles "
            "and performance measures, then monitor outcomes."
        )
    if gap.gap <= 3:
        return (
            f"Establish basic capability for {gap.code} ({gap.title}): assign "
            "accountability, define process steps and start tracking performance."
        )
    return (
        f"Treat {gap.code} ({gap.title}) as a priority: secure sponsorship, "
        "define the process and plan staged capability improvements."
    )


def build_gaps(result: AssessmentResult) -> List[Gap]:
    """Create a :class:`Gap` for every scored objective in ``result``."""

    gaps: List[Gap] = []
    for code, score in result.objective_scores.items():
        objective = get_objective(code)
        gaps.append(
            Gap(
                code=code,
                title=objective.title,
                domain=objective.domain,
                current=score,
                target=float(result.target_level),
                weight=float(result.objective_weights.get(code, 1.0)),
            )
        )
    return gaps


def rank_gaps(gaps: Iterable[Gap]) -> List[Gap]:
    """Sort gaps by priority (desc), then gap size (desc), then code."""

    return sorted(gaps, key=lambda item: (-item.priority, -item.gap, item.code))


def prioritise(result: AssessmentResult) -> List[Gap]:
    """Build and rank the gaps for an assessment result."""

    return rank_gaps(build_gaps(result))


def gaps_by_domain(gaps: Iterable[Gap]) -> Dict[str, List[Gap]]:
    """Group gaps by domain while preserving each group's order."""

    grouped: Dict[str, List[Gap]] = {}
    for gap in gaps:
        grouped.setdefault(gap.domain, []).append(gap)
    return grouped
