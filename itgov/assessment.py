"""Capability assessment: questionnaire responses to weighted scores.

The capability scale is 0-5. Each question answer is an integer level. An
objective score is the weighted mean of its question levels, a domain score is
the weighted mean of the objective scores in that domain, and the overall score
is the weighted mean of all objective scores.
"""

from __future__ import annotations

import json
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any, Dict, List

from .domains import DOMAINS, get_objective

CAPABILITY_LEVELS: Dict[int, str] = {
    0: "Incomplete",
    1: "Performed",
    2: "Managed",
    3: "Defined",
    4: "Quantitatively Managed",
    5: "Optimising",
}

MIN_LEVEL = 0
MAX_LEVEL = 5
DEFAULT_TARGET_LEVEL = 3


class ValidationError(ValueError):
    """Raised when questionnaire or response data is invalid.

    Attributes:
        errors: individual human-readable validation messages.
    """

    def __init__(self, errors: Iterable[str]):
        self.errors: List[str] = list(errors)
        message = "; ".join(self.errors) if self.errors else "validation failed"
        super().__init__(message)


def load_json(path: Any) -> Any:
    """Load a UTF-8 JSON document from ``path``."""

    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def load_responses(path: Any) -> Dict[str, Any]:
    """Load a responses document.

    Structural validation happens in :func:`validate_responses` / :func:`assess`.
    """

    data = load_json(path)
    if not isinstance(data, dict):
        raise ValidationError(["Responses file must contain a JSON object."])
    return data


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _question_map(questionnaire: Mapping[str, Any]) -> Dict[str, Any]:
    mapping: Dict[str, Any] = {}
    objectives = questionnaire.get("objectives")
    if not isinstance(objectives, list):
        return mapping
    for objective in objectives:
        if not isinstance(objective, dict):
            continue
        code = objective.get("code")
        questions = objective.get("questions")
        if not isinstance(questions, list):
            continue
        for question in questions:
            if isinstance(question, dict) and isinstance(question.get("id"), str):
                mapping[question["id"]] = (code, question)
    return mapping


def validate_responses(
    questionnaire: Mapping[str, Any],
    responses: Mapping[str, Any],
) -> List[str]:
    """Validate a questionnaire/responses pair and return a list of errors.

    An empty list means the pair is valid. Checks include known objective
    codes, unique question ids, positive weights, integer answers in the 0-5
    range, missing or unknown answers, and the target level range.
    """

    errors: List[str] = []
    if not isinstance(questionnaire, Mapping):
        return ["Questionnaire must be a mapping."]
    if not isinstance(responses, Mapping):
        return ["Responses must be a mapping."]

    questions = _question_map(questionnaire)
    if not questions:
        errors.append("Questionnaire contains no questions.")

    raw_objectives = questionnaire.get("objectives")
    if not isinstance(raw_objectives, list) or not raw_objectives:
        errors.append("Questionnaire must define a non-empty 'objectives' list.")
        raw_objectives = []

    seen_objectives = set()
    seen_questions = set()
    for objective in raw_objectives:
        if not isinstance(objective, dict):
            errors.append("Each questionnaire objective must be an object.")
            continue

        code = objective.get("code")
        if code in seen_objectives:
            errors.append(f"Duplicate objective in questionnaire: {code!r}")
        seen_objectives.add(code)

        try:
            get_objective(code)
        except (KeyError, TypeError):
            errors.append(f"Unknown objective code: {code!r}")

        weight = objective.get("weight", 1)
        if not _is_number(weight) or weight <= 0:
            errors.append(f"Objective {code!r} must have a positive numeric weight.")

        question_list = objective.get("questions")
        if not isinstance(question_list, list) or not question_list:
            errors.append(f"Objective {code!r} must contain at least one question.")
            continue

        for question in question_list:
            if not isinstance(question, dict):
                errors.append(f"Objective {code!r} contains a non-object question.")
                continue
            question_id = question.get("id")
            if not isinstance(question_id, str) or not question_id:
                errors.append(f"Objective {code!r} has a question without a valid id.")
            elif question_id in seen_questions:
                errors.append(f"Duplicate question id: {question_id!r}")
            else:
                seen_questions.add(question_id)

            question_weight = question.get("weight", 1)
            if not _is_number(question_weight) or question_weight <= 0:
                errors.append(
                    f"Question {question_id!r} must have a positive numeric weight."
                )

    answers = responses.get("responses")
    if not isinstance(answers, dict):
        errors.append(
            "Responses must contain a 'responses' object mapping question ids to levels."
        )
        answers = {}

    for question_id, level in answers.items():
        if question_id not in questions:
            errors.append(f"Response for unknown question id: {question_id!r}")
            continue
        if not isinstance(level, int) or isinstance(level, bool):
            errors.append(
                f"Response for {question_id!r} must be an integer capability level 0-5."
            )
        elif not (MIN_LEVEL <= level <= MAX_LEVEL):
            errors.append(
                f"Response for {question_id!r} is out of range: {level} (expected 0-5)."
            )

    missing = sorted(set(questions) - set(answers))
    if missing:
        preview = ", ".join(missing[:5])
        suffix = "" if len(missing) <= 5 else f" (+{len(missing) - 5} more)"
        errors.append(f"Missing responses for {len(missing)} question(s): {preview}{suffix}")

    target = responses.get("target_level", DEFAULT_TARGET_LEVEL)
    if not _is_number(target) or not (MIN_LEVEL <= target <= MAX_LEVEL):
        errors.append(f"target_level must be a number between 0 and 5, got {target!r}.")

    respondent = responses.get("respondent")
    if respondent is not None and not isinstance(respondent, str):
        errors.append("'respondent' must be a string when provided.")

    return errors


def score_objective(
    objective: Mapping[str, Any],
    answers: Mapping[str, int],
) -> float:
    """Return the weighted mean capability level for one objective.

    ``answers`` maps question ids to integer levels. Inputs are expected to be
    validated first (see :func:`validate_responses`).
    """

    total_weight = 0.0
    weighted_sum = 0.0
    for question in objective.get("questions", []):
        question_id = question["id"]
        weight = float(question.get("weight", 1))
        weighted_sum += float(answers[question_id]) * weight
        total_weight += weight
    if total_weight == 0:
        return 0.0
    return round(weighted_sum / total_weight, 2)


def capability_level(score: float) -> int:
    """Map a numeric score to the nearest integer capability level (0-5)."""

    try:
        bounded = max(float(MIN_LEVEL), min(float(MAX_LEVEL), float(score)))
    except (TypeError, ValueError):
        return MIN_LEVEL
    return int(bounded + 0.5)


def capability_label(score: float) -> str:
    """Return the capability level name for a numeric score."""

    return CAPABILITY_LEVELS[capability_level(score)]


def level_name(level: int) -> str:
    """Return the name for an integer capability level, or ``Unknown``."""

    try:
        return CAPABILITY_LEVELS[int(level)]
    except (KeyError, TypeError, ValueError):
        return "Unknown"


@dataclass
class AssessmentResult:
    """Scores produced by :func:`assess`.

    Attributes:
        objective_scores: objective code to weighted capability score.
        objective_weights: objective code to the weight used in aggregation.
        domain_scores: domain prefix to weighted capability score.
        target_level: desired capability level from the responses document.
        overall_score: weighted mean of all objective scores.
        questions_answered: number of answers that contributed to the scores.
    """

    objective_scores: Dict[str, float]
    objective_weights: Dict[str, float]
    domain_scores: Dict[str, float]
    target_level: float
    overall_score: float
    questions_answered: int

    def score_for(self, code: str) -> float:
        key = str(code).upper()
        try:
            return self.objective_scores[key]
        except KeyError:
            raise KeyError(f"No score for objective {code!r}") from None

    def domain_score(self, domain: str) -> float:
        key = str(domain).upper()
        try:
            return self.domain_scores[key]
        except KeyError:
            raise KeyError(f"No score for domain {domain!r}") from None

    def gap(self, code: str) -> float:
        """Return the non-negative distance between the target and a score."""

        return round(max(0.0, float(self.target_level) - self.score_for(code)), 2)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "objective_scores": dict(self.objective_scores),
            "objective_weights": dict(self.objective_weights),
            "domain_scores": dict(self.domain_scores),
            "target_level": self.target_level,
            "overall_score": self.overall_score,
            "questions_answered": self.questions_answered,
        }


def assess(
    questionnaire: Mapping[str, Any],
    responses: Mapping[str, Any],
) -> AssessmentResult:
    """Validate inputs and compute objective, domain and overall scores.

    Raises:
        ValidationError: if the questionnaire or responses are invalid.
    """

    errors = validate_responses(questionnaire, responses)
    if errors:
        raise ValidationError(errors)

    answers = responses["responses"]
    target = float(responses.get("target_level", DEFAULT_TARGET_LEVEL))

    objective_scores: Dict[str, float] = {}
    objective_weights: Dict[str, float] = {}
    domain_accumulator: Dict[str, List[float]] = {
        domain: [0.0, 0.0] for domain in DOMAINS
    }
    weighted_total = 0.0
    total_weight = 0.0

    for objective in questionnaire["objectives"]:
        code = objective["code"]
        weight = float(objective.get("weight", 1))
        score = score_objective(objective, answers)

        objective_scores[code] = score
        objective_weights[code] = weight

        domain = get_objective(code).domain
        domain_accumulator[domain][0] += score * weight
        domain_accumulator[domain][1] += weight

        weighted_total += score * weight
        total_weight += weight

    domain_scores = {
        domain: round(value / weight, 2)
        for domain, (value, weight) in domain_accumulator.items()
        if weight > 0
    }
    overall = round(weighted_total / total_weight, 2) if total_weight else 0.0

    return AssessmentResult(
        objective_scores=objective_scores,
        objective_weights=objective_weights,
        domain_scores=domain_scores,
        target_level=target,
        overall_score=overall,
        questions_answered=len(answers),
    )
