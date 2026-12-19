"""Registry integrity tests for itgov.domains."""

import re
import unittest

from itgov import domains


class DomainRegistryTests(unittest.TestCase):
    def test_registry_is_not_empty(self):
        self.assertGreater(len(domains.all_objectives()), 0)

    def test_objective_codes_are_unique(self):
        codes = [objective.code for objective in domains.all_objectives()]
        self.assertEqual(len(codes), len(set(codes)))

    def test_objective_codes_match_domain_prefix(self):
        pattern = re.compile(r"^(EDM|APO|BAI|DSS|MEA)\d{2}$")
        for objective in domains.all_objectives():
            self.assertRegex(objective.code, pattern)
            self.assertEqual(objective.code[:3], objective.domain)
            self.assertIn(objective.domain, domains.DOMAINS)

    def test_every_domain_has_objectives(self):
        for domain in domains.DOMAINS:
            objectives = domains.objectives_by_domain(domain)
            self.assertTrue(objectives, f"domain {domain} is empty")
            self.assertTrue(all(item.domain == domain for item in objectives))

    def test_objectives_by_domain_accepts_lowercase(self):
        self.assertEqual(
            [item.code for item in domains.objectives_by_domain("edm")],
            [item.code for item in domains.objectives_by_domain("EDM")],
        )

    def test_objective_lookup(self):
        objective = domains.get_objective("EDM01")
        self.assertEqual(objective.code, "EDM01")
        self.assertEqual(objective.domain, "EDM")
        self.assertIs(objective, domains.get_objective("edm01"))

    def test_unknown_objective_raises(self):
        with self.assertRaises(KeyError):
            domains.get_objective("XXX99")

    def test_unknown_domain_raises(self):
        with self.assertRaises(ValueError):
            domains.objectives_by_domain("ZZZ")

    def test_titles_and_descriptions_are_present(self):
        for objective in domains.all_objectives():
            self.assertTrue(objective.title.strip(), objective.code)
            self.assertTrue(objective.description.strip(), objective.code)

    def test_domain_of(self):
        self.assertEqual(domains.domain_of("DSS05"), "DSS")

    def test_registry_shape(self):
        self.assertEqual(len(domains.DOMAINS), 5)
        self.assertEqual(len(domains.all_objectives()), 40)


if __name__ == "__main__":
    unittest.main()
