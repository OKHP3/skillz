"""Tests for scripts/check_skill_format.py. Run: python3 -m unittest scripts.test_check_skill_format

Needs the packages in .github/skill-format/requirements.txt.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_skill_format as csf  # noqa: E402


class CheckSkillFormat(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)

    def problems(self, headers: dict[str, str], exemptions: dict[str, list[str]] | None = None):
        for package, header in headers.items():
            (self.root / package).mkdir(parents=True, exist_ok=True)
            name = package.split("/")[-1]
            text = f"---\nname: {name}\ndescription: test\n{header}---\n# T\n"
            (self.root / package / "SKILL.md").write_text(text, encoding="utf-8")
        (self.root / "docs").mkdir(exist_ok=True)
        (self.root / csf.EXEMPTIONS).write_text(json.dumps({"exemptions": exemptions or {}}), encoding="utf-8")
        subprocess.run(["git", "add", "-A"], cwd=self.root, check=True)
        return csf.run(self.root)

    def test_plain_header_passes(self):
        self.assertEqual(self.problems({"a/good": "license: MIT\nmetadata:\n  depends_on:\n    - other\n"}), {})

    def test_inline_collection_fails(self):
        self.assertIn("a/flow", self.problems({"a/flow": "metadata:\n  depends_on: [other]\n"}))

    def test_extra_field_fails_unless_exempted(self):
        header = {"community/hint": "argument-hint: file\n"}
        self.assertIn("argument-hint", self.problems(header)["community/hint"][0])
        self.assertEqual(self.problems(header, {"community/hint": ["argument-hint"]}), {})

    def test_exemption_covers_only_the_named_field(self):
        header = {"community/hint": "argument-hint: file\nenabled: true\n"}
        found = self.problems(header, {"community/hint": ["argument-hint"]})
        self.assertIn("enabled", found["community/hint"][0])

    def test_stale_exemptions_fail(self):
        found = self.problems({"a/good": ""}, {"a/good": ["enabled"], "a/gone": ["enabled"]})
        self.assertIn("no longer", found["a/good"][0])
        self.assertIn("does not exist", found["a/gone"][0])

    def test_long_compatibility_fails(self):
        self.assertIn("a/long", self.problems({"a/long": f"compatibility: {'x' * 501}\n"}))

    def test_archived_copies_are_left_alone(self):
        self.assertEqual(self.problems({"docs/archive/old": "metadata: {a: b}\n"}), {})


if __name__ == "__main__":
    unittest.main()
