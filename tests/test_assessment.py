"""Scoring and validation tests for itgov.assessment."""

import copy
import json
import pathlib
import unittest

from itgov.assessment import (
    ValidationError,
    assess,
    capability_label,
    capability_level,
    level_name,
    load_responses,
    score_objective,
)

DATA_DIR = pathlib.Path(__file__).resolve().parents[1] / "data"

QUESTIONNAIRE = {
    "version": "1.0",
    "title": "Test questionnaire",
    "scale": {"min": 0, "max": 5},
    "objectives": [
        {
            "code": "EDM01",
            "weight": 2,
            "questions": [
                {"id": "EDM01-Q1", "text": "Question one", "weight": 1},
                {"id": "EDM01-Q2", "text": "Question two", "weight": 3},
            ],
        },
        {
            "code": "APO01",
            "weight": 1,
            "questions": [
                {"id": "APO01-Q1", "text": "Question one", "weight": 1},
            ],
        },
    ],
}

RESPONSES = {
    "respondent": "Dummy Respondent",
    "target_level": 4,
    "responses": {
        "EDM01-Q1": 2,
        "EDM01-Q2": 4,
        "APO01-Q1": 1,
    },
}


def _responses():
    return copy.deepcopy(RESPONSES)


def _questionnaire():
    return copy.deepcopy(QUESTIONNAIRE)


class ScoringTests(unittest.TestCase):
    def test_score_objective_uses_question_weights(self):
        self.assertEqual(
            score_objective(QUESTIONNAIRE["objectives"][0], RESPONSES["responses"]),
            3.5,
        )

    def test_objective_scores(self):
        result = assess(QUESTIONNAIRE, RESPONSES)
        self.assertEqual(result.objective_scores["EDM01"], 3.5)
        self.assertEqual(result.objective_scores["APO01"], 1.0)

    def test_domain_scores(self):
        result = assess(QUESTIONNAIRE, RESPONSES)
        self.assertEqual(result.domain_scores, {"EDM": 3.5, "APO": 1.0})

    def test_overall_score_is_weighted_mean(self):
        result = assess(QUESTIONNAIRE, RESPONSES)
        self.assertEqual(result.overall_score, 2.67)
        self.assertEqual(result.target_level, 4.0)
        self.assertEqual(result.questions_answered, 3)

    def test_gap_helper(self):
        result = assess(QUESTIONNAIRE, RESPONSES)
        self.assertEqual(result.gap("EDM01"), 0.5)
        self.assertEqual(result.gap("APO01"), 3.0)

    def test_unknown_score_lookups_raise(self):
        result = assess(QUESTIONNAIRE, RESPONSES)
        with self.assertRaises(KeyError):
            result.score_for("XXX99")
        with self.assertRaises(KeyError):
            result.domain_score("ZZZ")

    def test_to_dict_round_trip(self):
        result = assess(QUESTIONNAIRE, RESPONSES)
        payload = result.to_dict()
        self.assertEqual(payload["objective_scores"], result.objective_scores)
        self.assertEqual(payload["target_level"], 4.0)
        json.dumps(payload)  # must be serialisable

    def test_capability_helpers(self):
        self.assertEqual(capability_level(3.5), 4)
        self.assertEqual(capability_level(2.4), 2)
        self.assertEqual(capability_level(99), 5)
        self.assertEqual(capability_level(-1), 0)
        self.assertEqual(capability_label(3.5), "Quantitatively Managed")
        self.assertEqual(level_name(0), "Incomplete")
        self.assertEqual(level_name(5), "Optimising")
        self.assertEqual(level_name(9), "Unknown")

    def test_default_target_level(self):
        responses = _responses()
        del responses["target_level"]
        result = assess(QUESTIONNAIRE, responses)
        self.assertEqual(result.target_level, 3.0)


class ValidationTests(unittest.TestCase):
    def assert_invalid(self, questionnaire, responses, fragment):
        with self.assertRaises(ValidationError) as context:
            assess(questionnaire, responses)
        self.assertTrue(
            any(fragment in error for error in context.exception.errors),
            f"{fragment!r} not found in {context.exception.errors!r}",
        )

    def test_valid_pair_has_no_errors(self):
        result = assess(QUESTIONNAIRE, RESPONSES)
        self.assertIsNotNone(result)

    def test_level_out_of_range(self):
        responses = _responses()
        responses["responses"]["EDM01-Q1"] = 6
        self.assert_invalid(QUESTIONNAIRE, responses, "out of range")

    def test_negative_level(self):
        responses = _responses()
        responses["responses"]["EDM01-Q1"] = -1
        self.assert_invalid(QUESTIONNAIRE, responses, "out of range")

    def test_non_integer_level(self):
        responses = _responses()
        responses["responses"]["EDM01-Q1"] = 3.5
        self.assert_invalid(QUESTIONNAIRE, responses, "must be an integer")

    def test_boolean_level_is_rejected(self):
        responses = _responses()
        responses["responses"]["EDM01-Q1"] = True
        self.assert_invalid(QUESTIONNAIRE, responses, "must be an integer")

    def test_unknown_question_id(self):
        responses = _responses()
        responses["responses"]["ZZZ99-Q1"] = 2
        self.assert_invalid(QUESTIONNAIRE, responses, "unknown question id")

    def test_unknown_objective_code(self):
        questionnaire = _questionnaire()
        questionnaire["objectives"][0]["code"] = "ZZZ99"
        questionnaire["objectives"][0]["questions"][0]["id"] = "ZZZ99-Q1"
        questionnaire["objectives"][0]["questions"][1]["id"] = "ZZZ99-Q2"
        responses = _responses()
        responses["responses"]["ZZZ99-Q1"] = responses["responses"].pop("EDM01-Q1")
        responses["responses"]["ZZZ99-Q2"] = responses["responses"].pop("EDM01-Q2")
        self.assert_invalid(questionnaire, responses, "Unknown objective code")

    def test_missing_response(self):
        responses = _responses()
        del responses["responses"]["APO01-Q1"]
        self.assert_invalid(QUESTIONNAIRE, responses, "Missing responses")

    def test_target_level_out_of_range(self):
        responses = _responses()
        responses["target_level"] = 9
        self.assert_invalid(QUESTIONNAIRE, responses, "target_level")

    def test_target_level_must_be_numeric(self):
        responses = _responses()
        responses["target_level"] = "high"
        self.assert_invalid(QUESTIONNAIRE, responses, "target_level")

    def test_responses_must_be_object(self):
        responses = _responses()
        responses["responses"] = []
        self.assert_invalid(QUESTIONNAIRE, responses, "'responses' object")

    def test_objective_weight_must_be_positive(self):
        questionnaire = _questionnaire()
        questionnaire["objectives"][0]["weight"] = 0
        self.assert_invalid(questionnaire, RESPONSES, "positive numeric weight")

    def test_question_weight_must_be_positive(self):
        questionnaire = _questionnaire()
        questionnaire["objectives"][0]["questions"][0]["weight"] = -2
        self.assert_invalid(questionnaire, RESPONSES, "positive numeric weight")

    def test_empty_objectives(self):
        questionnaire = _questionnaire()
        questionnaire["objectives"] = []
        self.assert_invalid(questionnaire, RESPONSES, "non-empty 'objectives'")

    def test_duplicate_question_id(self):
        questionnaire = _questionnaire()
        questionnaire["objectives"][1]["questions"][0]["id"] = "EDM01-Q1"
        responses = _responses()
        del responses["responses"]["APO01-Q1"]
        self.assert_invalid(questionnaire, responses, "Duplicate question id")


class SampleDataTests(unittest.TestCase):
    def test_sample_questionnaire_and_responses(self):
        from itgov.questionnaire import load_questionnaire

        questionnaire = load_questionnaire(DATA_DIR / "sample-questionnaire.json")
        with open(DATA_DIR / "sample-responses.json", encoding="utf-8") as handle:
            responses = json.load(handle)
        result = assess(questionnaire, responses)
        self.assertEqual(len(result.objective_scores), 40)
        self.assertEqual(len(result.domain_scores), 5)
        self.assertEqual(result.questions_answered, 80)

    def test_load_responses_from_path(self):
        responses = load_responses(DATA_DIR / "sample-responses.json")
        self.assertIn("responses", responses)


if __name__ == "__main__":
    unittest.main()
