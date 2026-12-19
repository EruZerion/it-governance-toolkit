"""Illustrative IT governance objective registry.

Objectives are grouped by the five COBIT-style domains: EDM, APO, BAI, DSS
and MEA. Codes and short English titles are illustrative teaching material.
This project is **not** an official COBIT publication and is not endorsed by
ISACA.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

DOMAINS: Tuple[str, ...] = ("EDM", "APO", "BAI", "DSS", "MEA")

DOMAIN_NAMES: Dict[str, str] = {
    "EDM": "Evaluate, Direct and Monitor",
    "APO": "Align, Plan and Organise",
    "BAI": "Build, Acquire and Implement",
    "DSS": "Deliver, Service and Support",
    "MEA": "Monitor, Evaluate and Assess",
}


@dataclass(frozen=True)
class Objective:
    """A single governance or management objective in the registry."""

    code: str
    title: str
    domain: str
    description: str = ""


_OBJECTIVE_DATA: Tuple[Tuple[str, str, str], ...] = (
    (
        "EDM01",
        "Governance framework",
        "Set and maintain the governance framework, including principles, decision rights and accountability.",
    ),
    (
        "EDM02",
        "Benefits delivery",
        "Ensure that IT investments deliver agreed benefits and value to the organisation.",
    ),
    (
        "EDM03",
        "Risk optimisation",
        "Identify, assess and optimise IT-related risk within acceptable limits.",
    ),
    (
        "EDM04",
        "Resource optimisation",
        "Optimise the sourcing, use and performance of IT resources.",
    ),
    (
        "EDM05",
        "Stakeholder engagement",
        "Engage stakeholders and communicate IT performance, risk and value transparently.",
    ),
    (
        "APO01",
        "Management framework",
        "Align the IT management framework with enterprise governance and operating practices.",
    ),
    (
        "APO02",
        "Strategy management",
        "Define IT direction and align strategy with enterprise goals and constraints.",
    ),
    (
        "APO03",
        "Enterprise architecture",
        "Establish and maintain a coherent enterprise architecture.",
    ),
    (
        "APO04",
        "Innovation management",
        "Manage innovation opportunities and evaluate emerging technology.",
    ),
    (
        "APO05",
        "Portfolio management",
        "Govern the IT investment portfolio and balance value, risk and resources.",
    ),
    (
        "APO06",
        "Budget and cost management",
        "Plan and monitor IT budgets, costs and financial accountability.",
    ),
    (
        "APO07",
        "Human resource management",
        "Manage IT personnel, skills, roles and organisational change.",
    ),
    (
        "APO08",
        "Relationship management",
        "Build trusted relationships between IT and business stakeholders.",
    ),
    (
        "APO09",
        "Service agreement management",
        "Define and manage IT service agreements and service expectations.",
    ),
    (
        "APO10",
        "Supplier management",
        "Manage IT suppliers and third-party service delivery.",
    ),
    (
        "APO11",
        "Quality management",
        "Establish quality management practices for IT products and services.",
    ),
    (
        "APO12",
        "Risk management",
        "Integrate IT risk management into enterprise risk activities.",
    ),
    (
        "APO13",
        "Security management",
        "Define and operate an information security management system.",
    ),
    (
        "APO14",
        "Data management",
        "Manage data as a strategic asset, including quality, ownership and lifecycle.",
    ),
    (
        "BAI01",
        "Programme management",
        "Manage programmes and projects as an integrated portfolio of investments.",
    ),
    (
        "BAI02",
        "Requirements definition",
        "Define and maintain business and functional requirements.",
    ),
    (
        "BAI03",
        "Solution design and build",
        "Design, build and test IT solutions in line with requirements.",
    ),
    (
        "BAI04",
        "Availability and capacity",
        "Plan for availability, capacity and resilience of IT services.",
    ),
    (
        "BAI05",
        "Organisational change",
        "Manage organisational change and change readiness.",
    ),
    (
        "BAI06",
        "IT change management",
        "Manage IT changes in a controlled and traceable way.",
    ),
    (
        "BAI07",
        "Release and deployment",
        "Manage release, deployment and post-implementation verification.",
    ),
    (
        "BAI08",
        "Knowledge management",
        "Capture, share and reuse knowledge to support IT delivery.",
    ),
    (
        "BAI09",
        "Asset management",
        "Manage IT assets and their lifecycle.",
    ),
    (
        "BAI10",
        "Configuration management",
        "Establish and maintain configuration baselines and dependency records.",
    ),
    (
        "BAI11",
        "Project management",
        "Deliver projects on scope, time and budget with effective governance.",
    ),
    (
        "DSS01",
        "Operations management",
        "Perform IT operations and monitor infrastructure and environments.",
    ),
    (
        "DSS02",
        "Service request and incident",
        "Handle service requests and incidents to restore service quickly.",
    ),
    (
        "DSS03",
        "Problem management",
        "Identify root causes of problems and improve service stability.",
    ),
    (
        "DSS04",
        "Business continuity",
        "Establish business continuity and disaster recovery capabilities.",
    ),
    (
        "DSS05",
        "Security services",
        "Deliver security services for information, access and infrastructure.",
    ),
    (
        "DSS06",
        "Business process controls",
        "Define business process controls that embed IT in process ownership.",
    ),
    (
        "MEA01",
        "Performance monitoring",
        "Monitor IT performance against goals and report progress.",
    ),
    (
        "MEA02",
        "Internal control",
        "Operate an internal control system for IT.",
    ),
    (
        "MEA03",
        "Compliance management",
        "Monitor and ensure compliance with policies, laws and contracts.",
    ),
    (
        "MEA04",
        "Assurance management",
        "Provide independent assurance over IT governance and operations.",
    ),
)


def _build_registry() -> Dict[str, Objective]:
    registry: Dict[str, Objective] = {}
    for code, title, description in _OBJECTIVE_DATA:
        domain = code[:3]
        registry[code] = Objective(
            code=code,
            title=title,
            domain=domain,
            description=description,
        )
    return registry


OBJECTIVES: Dict[str, Objective] = _build_registry()
OBJECTIVE_CODES: Tuple[str, ...] = tuple(OBJECTIVES)


def all_objectives() -> List[Objective]:
    """Return every registered objective in registry order."""

    return list(OBJECTIVES.values())


def get_objective(code: str) -> Objective:
    """Look up one objective by code.

    Raises:
        KeyError: if the code is not in the registry.
    """

    key = str(code).upper()
    try:
        return OBJECTIVES[key]
    except KeyError:
        raise KeyError(f"Unknown objective code: {code!r}") from None


def objectives_by_domain(domain: str) -> List[Objective]:
    """Return all objectives that belong to ``domain``.

    Raises:
        ValueError: if the domain is not one of :data:`DOMAINS`.
    """

    key = str(domain).upper()
    if key not in DOMAINS:
        raise ValueError(
            f"Unknown domain {domain!r}; expected one of {', '.join(DOMAINS)}"
        )
    return [objective for objective in OBJECTIVES.values() if objective.domain == key]


def domain_of(code: str) -> str:
    """Return the domain prefix for an objective code."""

    return get_objective(code).domain
