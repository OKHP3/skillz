"""Offline examples for the optional search counter. Run with unittest discovery."""

import json
import runpy
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COUNTER = runpy.run_path(str(ROOT / "scripts" / "search_review.py"))
summarize = COUNTER["summarize"]


def sample():
    guide = (ROOT / "references" / "feedback.md").read_text(encoding="utf-8")
    return json.loads(guide.split("```json")[1].split("```")[0])


class ReviewTests(unittest.TestCase):
    def test_documented_comparison(self):
        result = summarize(sample())
        routes = result["passes"]
        self.assertEqual(result["overall"]["first_seen"], 4)
        self.assertEqual(sum(p["first_seen"] for p in routes.values()), 4)
        self.assertEqual(routes["remote"]["also_seen"], 1)
        self.assertEqual(routes["remote"]["verified_saves"], 0)
        self.assertEqual(routes["metro"]["verified_saves"], 1)
        self.assertEqual(routes["metro"]["decisions"]["recommend"], 2)
        self.assertEqual(routes["alternate"]["first_seen"], 0)
        self.assertEqual(routes["metro"]["recommendations_per_hour"], 20)

    def test_pending_is_not_a_vote(self):
        result = summarize(sample())
        self.assertEqual(result["overall"]["explicit_decisions"], 1)
        self.assertEqual(result["overall"]["feedback"]["pending"], 1)
        self.assertEqual(result["overall"]["approval_fraction"], 1)
        self.assertIsNone(result["by_level"]["high"]["approval_fraction"])
        self.assertEqual(result["match_effect"]["promote"], 1)
        self.assertEqual(result["match_depth"]["unavailable"], 1)

    def test_declines_and_unknowns(self):
        data = sample()
        data["passes"]["metro"] = None
        data["rows"][3]["feedback"] = "decline"
        result = summarize(data)
        self.assertEqual(result["overall"]["approval_fraction"], .5)
        self.assertIsNone(result["passes"]["metro"]["recommendations_per_hour"])

    def test_no_coverage_or_decisions(self):
        result = summarize({"passes": {"alerts": 0}, "rows": []})
        self.assertIsNone(result["overall"]["approval_fraction"])
        self.assertIsNone(result["passes"]["alerts"]["recommendations_per_hour"])

    def test_unavailable_is_neutral(self):
        data = sample()
        data["rows"][1].update(decision="recommend", saved=True)
        self.assertEqual(summarize(data)["overall"]["verified_saves"], 2)

    def test_invalid_records(self):
        for patch in ({"key": "b"}, {"sources": []}, {"sources": ["mistyped"]},
                      {"sources": ["metro", "metro"]}, {"decision": "bypass"},
                      {"saved": "false"}, {"depth": "unavailable"}, {"notes": "text"},
                      {"depth": "skipped", "effect": "unavailable"}):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                data = sample()
                data["rows"][0].update(patch)
                summarize(data)

    def test_invalid_minutes(self):
        for minutes in (-1, True, float("nan")):
            with self.subTest(minutes=minutes), self.assertRaises(ValueError):
                summarize({"passes": {"local": minutes}, "rows": []})

    def test_duplicate_fields(self):
        with self.assertRaises(ValueError):
            json.loads('{"rows": [], "rows": []}', object_pairs_hook=COUNTER["distinct_keys"])


if __name__ == "__main__":
    unittest.main()
