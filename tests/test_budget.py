from pathlib import Path
import unittest

from casefoundry.budget import recommend
from casefoundry.generator import generate_suite
from casefoundry.parser import parse_requirements


class ReviewBudgetTests(unittest.TestCase):
    def test_frozen_budget_tradeoff(self):
        prd = Path(__file__).resolve().parents[1] / "data/sample-prd.md"
        cases = generate_suite(parse_requirements(prd.read_text()))
        report = recommend(cases, 10)
        self.assertEqual((len(report["selected_ids"]), report["full_count"]), (10, 16))
        self.assertFalse(report["uncovered_requirements"])
        self.assertTrue(report["preserves_fixture_kills"])
        self.assertEqual(report["selected_mutations"]["killed"], 4)
        self.assertEqual(report, recommend(cases[::-1], 10))
        self.assertEqual(recommend(cases, 6)["selected_mutations"]["killed"], 2)
        self.assertTrue(recommend(cases, 1)["uncovered_requirements"])
        with self.assertRaises(ValueError):
            recommend(cases, 0)
