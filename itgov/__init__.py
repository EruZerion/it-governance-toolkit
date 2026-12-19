"""itgov - illustrative IT governance capability assessment toolkit.

A small, dependency-free Python package for teaching IT governance assessment:
an objective registry, questionnaire handling, weighted capability scoring,
gap prioritisation and Markdown/CSV reporting.

The registry is illustrative and is **not** an official COBIT publication.
"""

from .assessment import (
    AssessmentResult,
    ValidationError,
    assess,
    capability_label,
    capability_level,
    level_name,
    load_responses,
    score_objective,
)
from .domains import (
    DOMAINS,
    DOMAIN_NAMES,
    OBJECTIVE_CODES,
    OBJECTIVES,
    Objective,
    all_objectives,
    domain_of,
    get_objective,
    objectives_by_domain,
)
from .gap import Gap, build_gaps, gaps_by_domain, prioritise, rank_gaps, recommendation_for
from .questionnaire import (
    generate_starter,
    load_questionnaire,
    save_questionnaire,
    validate_questionnaire,
)
from .report import export_csv, render_markdown, to_csv, write_report

__version__ = "0.1.0"

__all__ = [
    "AssessmentResult",
    "DOMAINS",
    "DOMAIN_NAMES",
    "Gap",
    "OBJECTIVES",
    "OBJECTIVE_CODES",
    "Objective",
    "ValidationError",
    "all_objectives",
    "assess",
    "build_gaps",
    "capability_label",
    "capability_level",
    "domain_of",
    "export_csv",
    "gaps_by_domain",
    "generate_starter",
    "get_objective",
    "level_name",
    "load_questionnaire",
    "load_responses",
    "objectives_by_domain",
    "prioritise",
    "rank_gaps",
    "recommendation_for",
    "render_markdown",
    "save_questionnaire",
    "score_objective",
    "to_csv",
    "validate_questionnaire",
    "write_report",
    "__version__",
]
