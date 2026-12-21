# it-governance-toolkit

A small, dependency-free Python toolkit for IT governance capability
self-assessments. It provides an illustrative objective registry structured by
the five COBIT-style domains, JSON questionnaires and responses, weighted
scoring, target-gap prioritisation, and Markdown/CSV reporting.

The project is designed for students, lecturers and small IT teams who want a
transparent, hackable example of how governance assessment data can be
modelled, validated, scored and reported in plain Python.

> **Disclaimer**
>
> This project is illustrative teaching material inspired by COBIT 2019
> concepts. It is **not** an official COBIT publication, is **not** a
> substitute for the official framework, and is **not** endorsed by ISACA.
> The objective titles, descriptions and questionnaire content are our own
> simplified wording. Do not use this toolkit as the sole basis for audit,
> certification or compliance decisions.

## 📸 Preview

![Preview](./docs/preview-it-governance-toolkit.png)

*Keluaran nyata dari `python quickstart.py` (snippet Quick start README) dan `head -n 11 report.md`.*

## Features

- **Objective registry** across `EDM`, `APO`, `BAI`, `DSS` and `MEA`, with
  unique codes, short English titles and a domain lookup API.
- **Capability scoring** on the 0-5 scale, with weighted aggregation per
  question, objective and domain.
- **Strict validation**: unknown objective codes, duplicate ids, non-positive
  weights, missing answers, non-integer answers and out-of-range levels are
  reported as readable errors.
- **Gap analysis**: gap against a target level, priority ranking by
  `gap x weight`, and recommendation text.
- **Reporting**: a complete Markdown report with summary tables, top gaps and
  recommendations, plus CSV export for spreadsheets.
- **Questionnaire tooling**: validate questionnaire JSON and generate a
  starter questionnaire from the registry.
- **Standard library only** and a `unittest` suite that runs offline.

## Requirements

- Python 3.10 or newer (developed and tested with Python 3.14).
- No third-party packages.

## Installation

```bash
git clone https://github.com/EruZerion/it-governance-toolkit.git
cd it-governance-toolkit
```

There is nothing to install: the package lives in `itgov/` and uses only the
Python standard library. Run commands from the repository root so that Python
can import it.

## Quick start

```python
from itgov import (
    assess,
    export_csv,
    load_questionnaire,
    load_responses,
    prioritise,
    render_markdown,
)

questionnaire = load_questionnaire("data/sample-questionnaire.json")
responses = load_responses("data/sample-responses.json")

result = assess(questionnaire, responses)
gaps = prioritise(result)

print(f"Overall capability: {result.overall_score:.2f} (target {result.target_level:.2f})")
for gap in gaps[:5]:
    print(f"{gap.code}: gap={gap.gap:.2f} priority={gap.priority:.2f}")
    print(f"  {gap.recommendation}")

report = render_markdown(
    result,
    gaps=gaps,
    respondent=responses.get("respondent"),
)
with open("report.md", "w", encoding="utf-8") as handle:
    handle.write(report)

export_csv(result, "report.csv", gaps=gaps)
```

Generate a fresh questionnaire from the registry:

```python
from itgov import generate_starter, save_questionnaire

questionnaire = generate_starter(questions_per_objective=2)
save_questionnaire(questionnaire, "data/my-questionnaire.json")
```

Only one domain:

```python
from itgov import generate_starter

edm_questionnaire = generate_starter(questions_per_objective=3, domain="EDM")
```

## Repository layout

```text
it-governance-toolkit/
|-- itgov/
|   |-- __init__.py          # public API
|   |-- domains.py           # illustrative objective registry
|   |-- assessment.py        # validation, capability scoring
|   |-- gap.py               # gaps, priority ranking, recommendations
|   |-- questionnaire.py     # schema validation, loading, generation
|   `-- report.py            # Markdown report and CSV export
|-- data/
|   |-- sample-questionnaire.json
|   `-- sample-responses.json
|-- tests/
|   |-- test_assessment.py
|   |-- test_domains.py
|   |-- test_gap.py
|   |-- test_questionnaire.py
|   `-- test_report.py
|-- CONTRIBUTING.md
|-- CODE_OF_CONDUCT.md
|-- SECURITY.md
|-- LICENSE
`-- README.md
```

## JSON formats

### Questionnaire

```json
{
  "version": "1.0",
  "title": "IT Governance Capability Self-Assessment",
  "description": "Illustrative questionnaire. Not an official COBIT publication.",
  "scale": {"min": 0, "max": 5},
  "objectives": [
    {
      "code": "EDM01",
      "weight": 1,
      "questions": [
        {
          "id": "EDM01-Q1",
          "text": "Are EDM01 activities performed and evidenced?",
          "weight": 1
        }
      ]
    }
  ]
}
```

Rules: `version`, `title` and a non-empty `objectives` list are required;
objective codes must exist in the registry and be unique; question ids must be
unique; weights must be positive numbers; the supported scale is 0-5.

### Responses

```json
{
  "respondent": "Sample Respondent (dummy data)",
  "target_level": 3,
  "responses": {
    "EDM01-Q1": 2
  }
}
```

Every question in the questionnaire must be answered exactly once with an
integer from 0 to 5. `target_level` is optional and defaults to 3. Use dummy
respondent data only.

## Scoring method

Each answer is a capability level:

| Level | Name |
| ---: | --- |
| 0 | Incomplete |
| 1 | Performed |
| 2 | Managed |
| 3 | Defined |
| 4 | Quantitatively Managed |
| 5 | Optimising |

Given question levels `Lq` with question weights `wq`, objective weights `Wo`
and a target level `T`:

```text
objective score  = sum(Lq * wq) / sum(wq)
domain score     = sum(objective_score * Wo) / sum(Wo)
overall score    = sum(objective_score * Wo) / sum(Wo)   # across all objectives
gap              = max(0, T - objective_score)
priority         = gap * Wo
```

Scores are rounded to two decimals for presentation. Gaps are ranked by
priority (descending), then by gap size, then by objective code. The achieved
capability label shown in reports is the nearest integer level to the score.

## Testing

```bash
python -m unittest discover -s tests -v
```

The suite covers registry integrity (unique codes, domain prefixes), the
scoring mathematics, validation errors, gap ranking and recommendation text,
report sections and CSV output, questionnaire schema errors, starter
generation, and the bundled sample data.

## Roadmap

- Command-line interface (`python -m itgov`) for end-to-end runs.
- Multi-respondent aggregation with agreement indicators.
- Configurable domain-level targets and objective weight profiles.
- Additional report formats (HTML, PDF via a stdlib-only path where feasible).
- More validation diagnostics with machine-readable error codes.
- Localisation of the questionnaire and report text.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and
[CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). Security issues should follow
[SECURITY.md](SECURITY.md).

## License

MIT License. See [LICENSE](LICENSE).

Copyright (c) 2026 EruZerion.
