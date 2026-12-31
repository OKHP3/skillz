"""Tests for scripts/check_skill_text.py. Run: python3 -m unittest scripts.test_check_skill_text"""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_skill_text as cst  # noqa: E402

HEADER = "---\nname: a\ndescription: Say <this> in the header.\n---\n"


def lines(body: str) -> list[int]:
    return [number - 4 for number, _ in cst.check_text(HEADER + body)]


class CheckSkillText(unittest.TestCase):
    def test_bare_placeholders_fail(self):
        for text in ("as of <date>.", "| <role/name where permitted> |", "from the <ROLE> side", "</name>"):
            with self.subTest(text):
                self.assertEqual(lines(text), [1])

    def test_every_placeholder_is_reported(self):
        self.assertEqual(lines("ok\nfrom <name>, <date>"), [2, 2])

    def test_placeholder_that_wraps_is_reported_where_it_starts(self):
        self.assertEqual(lines("ok\nmark it as <owner or\nunassigned> now"), [2])
        self.assertEqual(lines("a < b\n\nc > d"), [])

    def test_code_marks_pass(self):
        for text in ("as of `<date>`", "``a ` <date>``", "wrapped `Bearer\n<token>` code", "\\<date>", "&lt;date&gt;"):
            with self.subTest(text):
                self.assertEqual(lines(text), [])

    def test_code_marks_do_not_reach_across_a_blank_line(self):
        self.assertEqual(lines("a stray ` here\n\n<date> and ` there"), [3])
        self.assertEqual(lines("| a ` |\n| <date> ` |"), [2])
        self.assertEqual(lines("- a `\n- <date> `"), [2])
        self.assertEqual(lines("\\`<date>\\`"), [1])

    def test_comment_marks_inside_code_are_code(self):
        self.assertEqual(lines("use `<!--` then <date> and `-->`"), [1])

    def test_unclosed_fence_is_reported(self):
        self.assertEqual(lines("ok\n```\n<date>"), [2])

    def test_fenced_code_passes(self):
        for text in ("```\n<date>\n```", "- ```text\n  <date>\n  ```", "~~~\n```\n<date>\n~~~", "````\n```\n<date>\n````"):
            with self.subTest(text):
                self.assertEqual(lines(text), [])
        self.assertEqual(lines("```\n<date>\n```\n<date>"), [4])

    def test_html_links_and_comments_pass(self):
        for text in ("a<br>b<br />", '<a href="x">y</a>', "<!-- <date>\n<name> -->", "<https://example.com>",
                     "<a@example.com>", "<jane.doe@example.com>", "<details open>", "1 < 2 and 3 > 2", '<img src="x" alt="y">'):
            with self.subTest(text):
                self.assertEqual(lines(text), [])

    def test_html_with_its_closing_tag_passes(self):
        for text in ("<table>\n<tr><td>x</td></tr>\n</table>", "press <code>x</code>", "<video controls>x</video>",
                     '<picture>\n<source srcset="x">\n</picture>', "<figure>x</figure>", "<center>x</center>"):
            with self.subTest(text):
                self.assertEqual(lines(text), [])
        self.assertEqual(lines("</code> then <code>"), [1])

    def test_html_names_used_as_placeholders_fail(self):
        for text in ("<source label>", "from <source>", "the <code>"):
            with self.subTest(text):
                self.assertEqual(lines(text), [1])

    def test_header_may_end_with_a_space(self):
        self.assertEqual(cst.check_text("---\nname: <a>\n--- \nbody\n"), [])

    def test_bar_inside_table_code_fails(self):
        self.assertEqual(lines("| `a` | `true|false` |"), [1])
        self.assertEqual(lines("| `a` | `true\\|false` | `b` |"), [])
        self.assertEqual(lines("Use `true|false` here."), [])

    def test_run_skips_records_and_imported_skills(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            subprocess.run(["git", "init", "-q", folder], check=True)
            for name in ("family/a", ".agents/skills/b", "community/c", "docs/archive/d"):
                (root / name).mkdir(parents=True)
                (root / name / "SKILL.md").write_text(HEADER + "<date>\n", encoding="utf-8")
            subprocess.run(["git", "add", "-A"], cwd=folder, check=True)
            self.assertEqual(sorted(cst.run(root)), [".agents/skills/b/SKILL.md", "family/a/SKILL.md"])


if __name__ == "__main__":
    unittest.main()
