"""Questionnaire schema, loading and generation tests."""

import copy
import json
import pathlib
import tempfile
import unittest

from itgov.assessment import ValidationError
from itgov.domains import all_objectives
from itgov.questionnaire import (
    generate_starter,
    load_questionnaire,
    save_questionnaire,
    validate_questionnaire,
)


class StarterGenerationTests(unittest.TestCase):
    def test_generate_starter_is_valid(self):
        data = generate_starter()
        self.assertEqual(validate_questionnaire(data), [])
        self.assertEqual(data["scale"], {"min": 0, "max": 5})

    def test_generate_starter_covers_every_objective(self):
        data = generate_starter()
        codes = [objective["code"] for objective in data["objectives"]]
        self.assertEqual(codes, [objective.code for objective in all_objectives()])
        self.assertEqual(len(codes), 40)

    def test_generate_starter_question_ids_are_unique(self):
        data = generate_starter(questions_per_objective=3)
        ids = [
            question["id"]
            for objective in data["objectives"]
            for question in objective["questions"]
        ]
        self.assertEqual(len(ids), 120)
        self.assertEqual(len(ids), len(set(ids)))

    def test_generate_single_question(self):
        data = generate_starter(questions_per_objective=1)
        self.assertTrue(all(len(obj["questions"]) == 1 for obj in data["objectives"]))

    def test_generate_for_one_domain(self):
        data = generate_starter(domain="EDM")
        self.assertTrue(data["objectives"])
        self.assertTrue(all(obj["code"].startswith("EDM") for obj in data["objectives"]))

    def test_generate_rejects_bad_count(self):
        with self.assertRaises(ValueError):
            generate_starter(0)
        with self.assertRaises(ValueError):
            generate_starter("two")

    def test_generate_rejects_unknown_domain(self):
        with self.assertRaises(ValueError):
            generate_starter(domain="ZZZ")

    def test_starter_survives_json_round_trip(self):
        data = generate_starter()
        self.assertEqual(validate_questionnaire(json.loads(json.dumps(data))), [])


class QuestionnaireValidationTests(unittest.TestCase):
    def setUp(self):
        self.data = generate_starter()

    def test_valid_questionnaire(self):
        self.assertEqual(validate_questionnaire(self.data), [])

    def test_non_mapping(self):
        self.assertEqual(validate_questionnaire([]), ["Questionnaire must be a JSON object."])

    def test_missing_version(self):
        self.data["version"] = ""
        errors = validate_questionnaire(self.data)
        self.assertTrue(any("version" in error for error in errors))

    def test_missing_title(self):
        del self.data["title"]
        errors = validate_questionnaire(self.data)
        self.assertTrue(any("title" in error for error in errors))

    def test_empty_objectives(self):
        self.data["objectives"] = []
        errors = validate_questionnaire(self.data)
        self.assertTrue(any("objectives" in error for error in errors))

    def test_unknown_objective(self):
        self.data["objectives"][0]["code"] = "ZZZ99"
        errors = validate_questionnaire(self.data)
        self.assertTrue(any("unknown objective code" in error for error in errors))

    def test_duplicate_objective(self):
        self.data["objectives"].append(copy.deepcopy(self.data["objectives"][0]))
        errors = validate_questionnaire(self.data)
        self.assertTrue(any("Duplicate objective code" in error for error in errors))

    def test_duplicate_question_id(self):
        questions = self.data["objectives"][0]["questions"]
        questions[1]["id"] = questions[0]["id"]
        errors = validate_questionnaire(self.data)
        self.assertTrue(any("Duplicate question id" in error for error in errors))

    def test_non_positive_question_weight(self):
        self.data["objectives"][0]["questions"][0]["weight"] = 0
        errors = validate_questionnaire(self.data)
        self.assertTrue(any("positive numeric 'weight'" in error for error in errors))

    def test_non_positive_objective_weight(self):
        self.data["objectives"][0]["weight"] = -1
        errors = validate_questionnaire(self.data)
        self.assertTrue(any("positive numeric 'weight'" in error for error in errors))

    def test_empty_questions(self):
        self.data["objectives"][0]["questions"] = []
        errors = validate_questionnaire(self.data)
        self.assertTrue(any("questions" in error for error in errors))

    def test_question_requires_text(self):
        self.data["objectives"][0]["questions"][0]["text"] = "  "
        errors = validate_questionnaire(self.data)
        self.assertTrue(any("text" in error for error in errors))

    def test_invalid_scale(self):
        self.data["scale"] = {"min": 1, "max": 5}
        errors = validate_questionnaire(self.data)
        self.assertTrue(any("scale" in error for error in errors))

    def test_non_objective_entry(self):
        self.data["objectives"].append("not an object")
        errors = validate_questionnaire(self.data)
        self.assertTrue(any("must be an object" in error for error in errors))


class QuestionnaireLoadingTests(unittest.TestCase):
    def test_load_from_mapping(self):
        data = generate_starter()
        loaded = load_questionnaire(data)
        self.assertEqual(loaded["version"], data["version"])
        self.assertEqual(loaded["objectives"], data["objectives"])

    def test_load_from_path(self):
        data = generate_starter()
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "questionnaire.json"
            save_questionnaire(data, path)
            loaded = load_questionnaire(path)
        self.assertEqual(loaded, data)

    def test_load_invalid_raises(self):
        data = generate_starter()
        data["version"] = ""
        with self.assertRaises(ValidationError):
            load_questionnaire(data)

    def test_load_rejects_wrong_type(self):
        with self.assertRaises(TypeError):
            load_questionnaire(42)

    def test_save_writes_utf8_json(self):
        data = generate_starter()
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "questionnaire.json"
            save_questionnaire(data, path)
            text = path.read_text(encoding="utf-8")
        self.assertTrue(text.endswith("\n"))
        self.assertEqual(json.loads(text)["version"], data["version"])


if __name__ == "__main__":
    unittest.main()
