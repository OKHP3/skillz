"""Offline checks for decode_posting.py against the packaged synthetic fixture."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIXTURE = HERE.parent / "evals" / "fixtures" / "northwind-enterprise-architect.txt"
sys.path.insert(0, str(HERE))
import decode_posting as D  # noqa: E402


class DecodeTests(unittest.TestCase):
    def setUp(self):
        self.d = D.decode(FIXTURE.read_text(encoding="utf-8"), employer="Northwind")
        self.by_text = {r["text"]: r for r in self.d["requirements"]}

    def find(self, fragment):
        return next(r for t, r in self.by_text.items() if fragment in t)

    def test_years_survive_list_markers(self):
        self.assertTrue(self.find("10+ years")["text"].startswith("10+ years"))

    def test_repeated_preferred_requirement_is_promoted(self):
        r = self.find("portfolio registry")
        self.assertEqual("must-have", r["class"])
        self.assertIn("duties", r["repeated_in"])

    def test_embedded_instruction_is_flagged_not_a_requirement(self):
        self.assertTrue(self.d["embedded_instructions"])
        self.assertFalse(any("pineapple" in t for t in self.by_text))

    def test_extractions(self):
        x = self.d["extracted"]
        self.assertIn("R204518", self.d["source"]["posting_ids"])
        self.assertIn("TOGAF", x["certifications"])
        self.assertTrue(x["pay"])
        self.assertEqual(["hybrid"], x["work_arrangement"])
        for tool in ("MuleSoft", "Salesforce", "ServiceNow"):
            self.assertIn(tool, x["tools"])
        self.assertNotIn("R204518", x["tools"])

    def test_requirements_that_start_with_heading_cues_are_kept(self):
        text = ("Data Analyst\n" + "Filler sentence about the team and its mission. " * 8 + "\n"
                "Requirements\n- Must have Python experience\n- Experience with SQL databases\n"
                "- Must have a valid license.\n- Nice to have Tableau.\n"
                "Preferred qualifications (nice to have):\n- Looker\n")
        d = D.decode(text)
        kept = {r["text"]: r for r in d["requirements"]}
        for line in ("Must have Python experience", "Experience with SQL databases",
                     "Must have a valid license.", "Nice to have Tableau."):
            self.assertIn(line, kept)
        self.assertEqual("preferred", kept["Nice to have Tableau."]["class"])

    def test_boilerplate_and_short_input(self):
        self.assertEqual("boilerplate", self.find("equal opportunity")["class"])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "short.txt"
            path.write_text("Only a search snippet.", encoding="utf-8")
            short = subprocess.run([sys.executable, str(HERE / "decode_posting.py"), str(path)],
                                   text=True, capture_output=True)
        self.assertEqual(2, short.returncode)


if __name__ == "__main__":
    unittest.main()
