"""Markdown and CSV reporting tests for itgov.report."""

import pathlib
import tempfile
import unittest

from itgov.assessment import assess
from itgov.report import export_csv, render_markdown, to_csv, write_report

QUESTIONNAIRE = {
    "version": "1.0",
    "title": "Report test questionnaire",
    "objectives": [
        {
            "code": "EDM01",
            "weight": 2,
            "questions": [
                {"id": "EDM01-Q1", "text": "Q1", "weight": 1},
                {"id": "EDM01-Q2", "text": "Q2", "weight": 3},
            ],
        },
        {
            "code": "APO01",
            "weight": 1,
            "questions": [{"id": "APO01-Q1", "text": "Q1", "weight": 1}],
        },
    ],
}

RESPONSES = {
    "target_level": 4,
    "responses": {"EDM01-Q1": 2, "EDM01-Q2": 4, "APO01-Q1": 1},
}

EXPECTED_SECTIONS = (
    "## Executive Summary",
    "## Domain Summary",
    "## Capability Distribution",
    "## Top Gaps",
    "## Recommendations",
    "## Objective Detail",
    "## Method and Disclaimer",
)


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.result = assess(QUESTIONNAIRE, RESPONSES)

    def test_markdown_contains_expected_sections(self):
        text = render_markdown(
            self.result,
            title="Test Report",
            respondent="Dummy Respondent",
            generated_on="2026-01-01",
        )
        self.assertIn("# Test Report", text)
        for section in EXPECTED_SECTIONS:
            self.assertIn(section, text)
        self.assertIn("Dummy Respondent", text)
        self.assertIn("2026-01-01", text)

    def test_markdown_contains_data_and_disclaimer(self):
        text = render_markdown(self.result, generated_on="2026-01-01")
        self.assertIn("EDM01", text)
        self.assertIn("APO01", text)
        self.assertIn("EDM", text)
        self.assertIn("APO", text)
        self.assertIn("COBIT", text)
        self.assertIn("not an official COBIT publication", text)
        self.assertIn("Priority = gap x objective weight", text)

    def test_markdown_handles_no_positive_gaps(self):
        questionnaire = {
            "version": "1.0",
            "title": "Perfect",
            "objectives": [
                {
                    "code": "EDM01",
                    "weight": 1,
                    "questions": [{"id": "EDM01-Q1", "text": "Q1", "weight": 1}],
                }
            ],
        }
        responses = {"target_level": 0, "responses": {"EDM01-Q1": 5}}
        result = assess(questionnaire, responses)
        text = render_markdown(result, generated_on="2026-01-01")
        self.assertIn("meet or exceed the target level", text)
        self.assertIn("No remediation actions", text)

    def test_csv_export(self):
        text = to_csv(self.result)
        lines = text.strip().splitlines()
        self.assertEqual(
            lines[0],
            "code,domain,title,current_level,target_level,gap,weight,priority",
        )
        self.assertEqual(len(lines), 3)
        self.assertTrue(any(line.startswith("EDM01,") for line in lines[1:]))
        self.assertTrue(any(line.startswith("APO01,") for line in lines[1:]))

    def test_export_csv_writes_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "scores.csv"
            export_csv(self.result, path)
            self.assertTrue(path.is_file())
            self.assertIn("EDM01", path.read_text(encoding="utf-8"))

    def test_write_report_writes_both_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            markdown_path = pathlib.Path(tmp) / "report.md"
            csv_path = pathlib.Path(tmp) / "report.csv"
            returned = write_report(
                self.result,
                markdown_path,
                csv_path,
                generated_on="2026-01-01",
            )
            self.assertTrue(markdown_path.is_file())
            self.assertTrue(csv_path.is_file())
            self.assertEqual(
                returned,
                markdown_path.read_text(encoding="utf-8"),
            )
            self.assertIn("## Executive Summary", returned)


if __name__ == "__main__":
    unittest.main()
