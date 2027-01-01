"""Tests for check_notion_installs.py. All data here is made up."""

import contextlib
import io
import os
import pathlib
import subprocess
import tempfile
import unittest

from scripts import check_notion_installs as check

SKILL = """---
name: demo-skill
---

# Demo

| In scope | Out of scope |
|---|---|
| Proxy one call | Anything else |

Refuse callers without a code.
"""


class WordComparison(unittest.TestCase):
    def test_layout_rewrites_are_not_drift(self):
        rewritten = ("---\nname: other\n---\n# Demo\n"
                     "| In scope | Out of scope |\n| --- | --- |\n"
                     "| Proxy one call | Anything else |\n"
                     "Refuse callers<br />without a code\\.\n")
        self.assertFalse(check.missing_words(SKILL, rewritten))

    def test_missing_rule_is_reported_with_its_line(self):
        stale = SKILL.replace("Refuse callers without a code.\n", "")
        missing = check.missing_words(SKILL, stale)
        self.assertIn("refuse", missing)
        self.assertEqual(check.missing_lines(SKILL, stale, missing),
                         ["Refuse callers without a code."])


class EndToEnd(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        base = pathlib.Path(self.temp.name)
        self.root = base / "repo"
        self.downloads = base / "downloads"
        self.inventory = base / "inventory.tsv"
        package = self.root / "family" / "demo-skill"
        package.mkdir(parents=True)
        self.downloads.mkdir()
        (package / "SKILL.md").write_text(SKILL, encoding="utf-8")
        env = {**os.environ, "GIT_COMMITTER_DATE": "2026-03-02T12:00:00Z"}
        for command in (["init", "-q"], ["add", "."],
                        ["-c", "user.name=t", "-c", "user.email=t@example.com",
                         "-c", "commit.gpgsign=false", "commit", "-qm", "add"]):
            subprocess.run(["git", "-C", str(self.root), *command], check=True, env=env)

    def run_check(self, installed_at, copy=None):
        self.inventory.write_text(f"demo-skill\t{installed_at}\ngone\t{installed_at}\n",
                                  encoding="utf-8")
        if copy is not None:
            (self.downloads / "demo-skill.md").write_text(copy, encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check.main([str(self.inventory), "--root", str(self.root),
                               "--downloads", str(self.downloads)])
        return code, out.getvalue()

    def test_old_install_is_a_candidate_and_current_copy_passes(self):
        code, out = self.run_check("2026-03-01T00:00:00Z", SKILL)
        self.assertEqual(code, 0)
        self.assertIn("changed\tdemo-skill", out)
        self.assertIn("unknown\tgone", out)

    def test_bom_and_missing_download(self):
        self.inventory.write_text("\ufeffdemo-skill\t2026-03-03T00:00:00Z\n",
                                  encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            check.main([str(self.inventory), "--root", str(self.root),
                        "--downloads", str(self.downloads)])
        self.assertIn("not-downloaded\tdemo-skill", out.getvalue())
        self.assertNotIn("unknown\t", out.getvalue())

    def test_bad_download_folder_is_an_error(self):
        self.inventory.write_text("demo-skill\t2026-03-03T00:00:00Z\n", encoding="utf-8")
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as stop:
            check.main([str(self.inventory), "--root", str(self.root),
                        "--downloads", str(self.root / "nowhere")])
        self.assertEqual(stop.exception.code, 2)

    def test_stale_copy_fails(self):
        code, out = self.run_check("2026-03-03T00:00:00Z",
                                   SKILL.replace("without a code", ""))
        self.assertEqual(code, 1)
        self.assertNotIn("changed\t", out)
        self.assertIn("behind\tdemo-skill", out)


if __name__ == "__main__":
    unittest.main()
