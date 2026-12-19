"""Gap and priority ranking tests for itgov.gap."""

import unittest

from itgov.assessment import assess
from itgov.gap import Gap, build_gaps, gaps_by_domain, prioritise, rank_gaps

QUESTIONNAIRE = {
    "version": "1.0",
    "title": "Gap test questionnaire",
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


class GapTests(unittest.TestCase):
    def setUp(self):
        self.result = assess(QUESTIONNAIRE, RESPONSES)

    def test_gap_values(self):
        gaps = {gap.code: gap for gap in build_gaps(self.result)}
        self.assertEqual(gaps["EDM01"].gap, 0.5)
        self.assertEqual(gaps["APO01"].gap, 3.0)
        self.assertEqual(gaps["EDM01"].priority, 1.0)
        self.assertEqual(gaps["APO01"].priority, 3.0)

    def test_rank_puts_highest_priority_first(self):
        ranked = prioritise(self.result)
        self.assertEqual([gap.code for gap in ranked], ["APO01", "EDM01"])

    def test_rank_ties_break_on_gap_then_code(self):
        low = Gap("EDM01", "A", "EDM", 2.0, 4.0, 1.0)
        same = Gap("APO01", "B", "APO", 2.0, 4.0, 1.0)
        bigger = Gap("DSS01", "C", "DSS", 1.0, 4.0, 1.0)
        ranked = rank_gaps([low, same, bigger])
        self.assertEqual([gap.code for gap in ranked], ["DSS01", "APO01", "EDM01"])

    def test_gap_never_negative(self):
        gap = Gap("EDM01", "A", "EDM", 4.0, 3.0, 2.0)
        self.assertEqual(gap.gap, 0.0)
        self.assertEqual(gap.priority, 0.0)
        self.assertIn("Maintain", gap.recommendation)

    def test_recommendation_mentions_code(self):
        for gap in build_gaps(self.result):
            self.assertIn(gap.code, gap.recommendation)
            self.assertTrue(gap.recommendation.strip())

    def test_recommendation_scales_with_gap(self):
        minor = Gap("EDM01", "A", "EDM", 3.5, 4.0, 1.0)
        major = Gap("EDM01", "A", "EDM", 0.0, 5.0, 1.0)
        self.assertNotEqual(minor.recommendation, major.recommendation)
        self.assertIn("minor gaps", minor.recommendation)
        self.assertIn("priority", major.recommendation)

    def test_gaps_by_domain(self):
        grouped = gaps_by_domain(build_gaps(self.result))
        self.assertEqual(sorted(grouped), ["APO", "EDM"])
        self.assertEqual([gap.code for gap in grouped["EDM"]], ["EDM01"])


if __name__ == "__main__":
    unittest.main()
