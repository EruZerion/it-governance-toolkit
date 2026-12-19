"""Load, validate and generate assessment questionnaires.

Questionnaire JSON shape::

    {
      "version": "1.0",
      "title": "IT Governance Capability Self-Assessment",
      "description": "...",
      "scale": {"min": 0, "max": 5},
      "objectives": [
        {
          "code": "EDM01",
          "weight": 1,
          "questions": [
            {"id": "EDM01-Q1", "text": "...", "weight": 1}
          ]
        }
      ]
    }

Responses are stored separately, mapping question ids to integer levels::

    {"target_level": 3, "responses": {"EDM01-Q1": 2}}
"""

from __future__ import annotations

import json
import os
from collections.abc import Mapping
from typing import Any, Dict, List, Optional, Union

from .assessment import ValidationError
from .domains import all_objectives, get_objective, objectives_by_domain

SCHEMA_VERSION = "1.0"
DEFAULT_QUESTION_WEIGHT = 1
DEFAULT_OBJECTIVE_WEIGHT = 1

QuestionnaireSource = Union[Mapping[str, Any], str, os.PathLike]

_QUESTION_TEMPLATES = (
    "Are {code} ({title}) activities performed and are outputs produced and evidenced?",
    "Is {code} ({title}) planned, owned and monitored with defined roles and performance measures?",
    "Are {code} ({title}) outcomes analysed to control performance quantitatively?",
    "Are {code} ({title}) practices continuously improved based on feedback and measurement?",
)


def _is_positive_number(value: Any) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and value > 0
    )


def validate_questionnaire(data: Mapping[str, Any]) -> List[str]:
    """Validate questionnaire structure and return a list of errors.

    An empty list means the document is valid. Checks cover required fields,
    known and unique objective codes, positive weights, non-empty question
    lists, unique question ids and the supported 0-5 scale.
    """

    if not isinstance(data, Mapping):
        return ["Questionnaire must be a JSON object."]

    errors: List[str] = []

    version = data.get("version")
    if not isinstance(version, str) or not version.strip():
        errors.append("Questionnaire 'version' must be a non-empty string.")

    title = data.get("title")
    if not isinstance(title, str) or not title.strip():
        errors.append("Questionnaire 'title' must be a non-empty string.")

    description = data.get("description")
    if description is not None and not isinstance(description, str):
        errors.append("Questionnaire 'description' must be a string when provided.")

    scale = data.get("scale", {"min": 0, "max": 5})
    if not isinstance(scale, dict):
        errors.append("Questionnaire 'scale' must be an object when provided.")
    else:
        if scale.get("min", 0) != 0 or scale.get("max", 5) != 5:
            errors.append("Questionnaire 'scale' must be 0-5.")

    objectives = data.get("objectives")
    if not isinstance(objectives, list) or not objectives:
        errors.append("Questionnaire 'objectives' must be a non-empty list.")
        return errors

    seen_codes = set()
    seen_ids = set()

    for index, objective in enumerate(objectives):
        prefix = f"objectives[{index}]"
        if not isinstance(objective, dict):
            errors.append(f"{prefix} must be an object.")
            continue

        code = objective.get("code")
        if not isinstance(code, str) or not code:
            errors.append(f"{prefix} must have a non-empty 'code'.")
        else:
            try:
                get_objective(code)
            except KeyError:
                errors.append(f"{prefix} has unknown objective code: {code!r}")
            if code in seen_codes:
                errors.append(f"Duplicate objective code: {code!r}")
            seen_codes.add(code)

        weight = objective.get("weight", DEFAULT_OBJECTIVE_WEIGHT)
        if not _is_positive_number(weight):
            errors.append(f"{prefix} must have a positive numeric 'weight'.")

        questions = objective.get("questions")
        if not isinstance(questions, list) or not questions:
            errors.append(f"{prefix} must contain a non-empty 'questions' list.")
            continue

        for question_index, question in enumerate(questions):
            question_prefix = f"{prefix}.questions[{question_index}]"
            if not isinstance(question, dict):
                errors.append(f"{question_prefix} must be an object.")
                continue

            question_id = question.get("id")
            if not isinstance(question_id, str) or not question_id:
                errors.append(f"{question_prefix} must have a non-empty 'id'.")
            elif question_id in seen_ids:
                errors.append(f"Duplicate question id: {question_id!r}")
            else:
                seen_ids.add(question_id)

            text = question.get("text")
            if not isinstance(text, str) or not text.strip():
                errors.append(f"{question_prefix} must have non-empty 'text'.")

            question_weight = question.get("weight", DEFAULT_QUESTION_WEIGHT)
            if not _is_positive_number(question_weight):
                errors.append(
                    f"{question_prefix} must have a positive numeric 'weight'."
                )

    return errors


def load_questionnaire(source: QuestionnaireSource) -> Dict[str, Any]:
    """Load and validate a questionnaire from a mapping or a JSON file path.

    Raises:
        ValidationError: if the questionnaire is invalid.
        TypeError: if ``source`` is not a mapping or path.
        OSError: if the file cannot be read.
    """

    if isinstance(source, Mapping):
        data = dict(source)
    elif isinstance(source, (str, os.PathLike)):
        with open(source, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    else:
        raise TypeError("source must be a mapping or a filesystem path")

    if not isinstance(data, dict):
        raise ValidationError(["Questionnaire file must contain a JSON object."])

    errors = validate_questionnaire(data)
    if errors:
        raise ValidationError(errors)
    return data


def save_questionnaire(data: Mapping[str, Any], path: Union[str, "os.PathLike[str]"]) -> None:
    """Write a questionnaire to ``path`` as UTF-8 JSON."""

    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False)
        handle.write("\n")


def generate_starter(
    questions_per_objective: int = 2,
    domain: Optional[str] = None,
) -> Dict[str, Any]:
    """Generate a starter questionnaire from the objective registry.

    Args:
        questions_per_objective: number of questions per objective (>= 1).
        domain: optional domain prefix (EDM, APO, BAI, DSS, MEA).

    Raises:
        ValueError: for an invalid question count or unknown domain.
    """

    if not isinstance(questions_per_objective, int) or questions_per_objective < 1:
        raise ValueError("questions_per_objective must be an integer >= 1")

    objectives = all_objectives() if domain is None else objectives_by_domain(domain)

    entries: List[Dict[str, Any]] = []
    for objective in objectives:
        questions = []
        for index in range(questions_per_objective):
            template = _QUESTION_TEMPLATES[index % len(_QUESTION_TEMPLATES)]
            questions.append(
                {
                    "id": f"{objective.code}-Q{index + 1}",
                    "text": template.format(
                        code=objective.code,
                        title=objective.title,
                    ),
                    "weight": DEFAULT_QUESTION_WEIGHT,
                }
            )
        entries.append(
            {
                "code": objective.code,
                "weight": DEFAULT_OBJECTIVE_WEIGHT,
                "questions": questions,
            }
        )

    return {
        "version": SCHEMA_VERSION,
        "title": "IT Governance Capability Self-Assessment",
        "description": (
            "Illustrative questionnaire generated from the itgov objective "
            "registry. This is not an official COBIT publication."
        ),
        "scale": {"min": 0, "max": 5},
        "objectives": entries,
    }
