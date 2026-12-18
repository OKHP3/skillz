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

    def test_cli_only_creates_new_files_in_the_verified_child(self):
        with tempfile.TemporaryDirectory() as tmp:
            role = Path(tmp) / "Example Works R-42"
            role.mkdir()
            child = role / "supporting-details"

            def run(*args):
                return subprocess.run([sys.executable, str(HERE / "decode_posting.py"),
                                       str(FIXTURE), *args], cwd=role, text=True,
                                      encoding="utf-8", capture_output=True)

            opts = ("--role-dir", str(role), "--out", "decode.json")
            self.assertIn("requirements", json.loads(run().stdout))
            self.assertEqual(2, run("--out", "decode.json").returncode)
            self.assertEqual(2, run(*opts).returncode)
            self.assertEqual([], list(role.iterdir()))
            child.mkdir()
            for name in ("../escape.json", r"..\escape.json", str(role / "escape.json"),
                         "other:stream.json", "resume.docx", ""):
                with self.subTest(name=name):
                    self.assertEqual(2, run(*opts[:-1], name).returncode)
            result = run(*opts)
            self.assertEqual(0, result.returncode, result.stderr)
            target = child / "decode.json"
            self.assertIn("R204518", json.loads(target.read_text("utf-8"))["source"]["posting_ids"])
            target.write_text("reviewed", encoding="utf-8")
            self.assertEqual(2, run(*opts).returncode)
            self.assertEqual("reviewed", target.read_text("utf-8"))
            self.assertEqual([child], list(role.iterdir()))
            self.assertEqual([target], list(child.iterdir()))

    def test_nested_child_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            role = Path(tmp)
            child = role / "supporting-details"
            child.mkdir()
            (child / "supporting-details").mkdir()
            with self.assertRaises(ValueError):
                D.save_skeleton(child, "draft.json", "{}")

    def test_redirect_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            role = Path(tmp)
            child = role / "supporting-details"
            child.mkdir()
            other = role / "R-43"
            other.mkdir()
            try:
                (other / "supporting-details").symlink_to(child, target_is_directory=True)
            except OSError as exc:
                self.skipTest(f"Directory links unavailable on this host: {exc}")
            with self.assertRaises(ValueError):
                D.save_skeleton(other, "draft.json", "{}")
            self.assertFalse((child / "draft.json").exists())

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
