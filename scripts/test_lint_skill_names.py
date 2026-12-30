"""Tests for scripts/lint_skill_names.py. Run: python3 -m unittest scripts.test_lint_skill_names"""
from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lint_skill_names as lsn  # noqa: E402

REPO = Path(__file__).resolve().parent.parent

VOCAB = {
    "maxLength": 40, "minTokens": 2, "maxTokens": 5,
    "reservedSubstrings": ["claude", "anthropic"],
    "coreSuffix": {"token": "core", "rule": "exact <noun>-core only"},
    "verbs": {"draft": "", "build": "", "translate": "", "find": ""},
    "nouns": ["linkedin", "gpt", "locale", "mermaid", "thread", "propertytax"],
    "exceptions": [],
}


def make_skill(root: Path, family: str, folder: str, name: str | None = None) -> None:
    d = root / family / folder
    d.mkdir(parents=True, exist_ok=True)
    (d / "SKILL.md").write_text(f"---\nname: {name or folder}\ndescription: test\n---\n# T\n", encoding="utf-8")


class CheckNameTests(unittest.TestCase):
    def ok(self, name):
        self.assertEqual(lsn.check_name(name, VOCAB), [], name)

    def bad(self, name, rule):
        problems = lsn.check_name(name, VOCAB)
        self.assertTrue(any(p.startswith(rule) for p in problems), f"{name}: {problems}")

    def test_valid_names(self):
        for n in ["gpt-build", "linkedin-draft-post", "locale-translate-es-mx",
                  "gpt-build-askjamie", "mermaid-core", "propertytax-find-records-texas"]:
            self.ok(n)

    def test_pattern(self):
        self.bad("Gpt-build", "pattern")
        self.bad("gpt_build", "pattern")
        self.bad("gpt--build", "pattern")
        self.bad("gpt-build-", "pattern")

    def test_token_bounds(self):
        self.bad("gpt", "tokens")
        self.bad("gpt-build-a-b-c-d", "tokens")

    def test_length(self):
        self.bad("gpt-build-" + "x" * 31, "length")

    def test_reserved(self):
        self.bad("thread-find-claude", "reserved")
        self.bad("gpt-build-anthropic", "reserved")

    def test_noun_and_verb(self):
        self.bad("tiktok-draft-post", "noun")
        self.bad("gpt-make", "verb")

    def test_core_only_as_two_tokens(self):
        self.ok("thread-core")
        self.bad("thread-core-chatgpt", "core")


class LintTreeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.vocab = copy.deepcopy(VOCAB)

    def tearDown(self):
        self.tmp.cleanup()

    def run_lint(self):
        return lsn.lint(self.root, self.vocab)

    def test_clean_tree(self):
        make_skill(self.root, "social", "linkedin-draft-post")
        make_skill(self.root, "mermaid", "mermaid-core")
        r = self.run_lint()
        self.assertEqual(r["checked"], 2)
        self.assertEqual(r["errors"], [])

    def test_skip_dirs_and_tombstones_ignored(self):
        make_skill(self.root, "docs", "Bad_Name")
        make_skill(self.root, ".agents", "okhp3-old-name")
        tomb = self.root / "social" / "okhp3-linkedin-post"
        tomb.mkdir(parents=True)
        (tomb / "README.md").write_text("redirect", encoding="utf-8")
        make_skill(self.root, "social", "linkedin-draft-post")
        r = self.run_lint()
        self.assertEqual(r["checked"], 1)
        self.assertEqual(r["errors"], [])

    def test_folder_must_equal_frontmatter_name(self):
        make_skill(self.root, "social", "linkedin-draft-post", name="linkedin-draft-reply")
        r = self.run_lint()
        self.assertIn("folder", r["errors"][0]["problems"][0])

    def test_duplicate_across_families(self):
        make_skill(self.root, "a", "gpt-build")
        make_skill(self.root, "b", "gpt-build")
        r = self.run_lint()
        self.assertTrue(any("duplicate" in p for e in r["errors"] for p in e["problems"]))

    def test_nested_skill_is_error(self):
        (self.root / "glee-fully").mkdir()
        (self.root / "glee-fully" / "FAMILY.md").write_text("x", encoding="utf-8")
        make_skill(self.root / "glee-fully", "organized-life", "propertytax-find-records-texas")
        r = self.run_lint()
        self.assertTrue(any("nested" in p for e in r["errors"] for p in e["problems"]))

    def test_nested_only_family_without_marker_is_reported(self):
        make_skill(self.root / "new-family", "group", "gpt-build")
        r = self.run_lint()
        self.assertEqual(r["checked"], 0)
        self.assertEqual(len(r["errors"]), 1)
        error = r["errors"][0]
        self.assertEqual(error["family"], "new-family")
        self.assertEqual(error["name"], "group/gpt-build/SKILL.md")
        self.assertTrue(error["problems"][0].startswith("nested:"))

    def test_dependency_skills_outside_families_are_ignored(self):
        make_skill(self.root / "app", "node_modules", "gpt-build")
        self.assertEqual(self.run_lint()["errors"], [])

    def test_skill_md_inside_package_content_is_not_nested(self):
        make_skill(self.root, "social", "linkedin-draft-post")
        ref = self.root / "social" / "linkedin-draft-post" / "references" / "example"
        ref.mkdir(parents=True)
        (ref / "SKILL.md").write_text("---\nname: example\n---\n", encoding="utf-8")
        self.assertEqual(self.run_lint()["errors"], [])

    def test_exception_reported_not_failed(self):
        make_skill(self.root, "community", "brand-guidelines")
        self.vocab["exceptions"] = [{"name": "brand-guidelines", "family": "community", "reason": "deferred"}]
        r = self.run_lint()
        self.assertEqual(r["errors"], [])
        self.assertEqual(r["exceptions"][0]["name"], "brand-guidelines")

    def test_stale_exception_missing(self):
        make_skill(self.root, "social", "linkedin-draft-post")
        self.vocab["exceptions"] = [{"name": "brand-guidelines", "family": "community", "reason": "deferred"}]
        r = self.run_lint()
        self.assertIn("no longer exists", r["errors"][0]["problems"][0])

    def test_stale_exception_now_passing(self):
        make_skill(self.root, "social", "linkedin-draft-post")
        self.vocab["exceptions"] = [{"name": "linkedin-draft-post", "family": "social", "reason": "x"}]
        r = self.run_lint()
        self.assertIn("now passes", r["errors"][0]["problems"][0])

    def test_main_exit_codes(self):
        make_skill(self.root, "social", "linkedin-draft-post")
        vp = self.root / "vocab.json"
        vp.write_text(json.dumps(self.vocab), encoding="utf-8")
        self.assertEqual(lsn.main(["--root", str(self.root), "--vocab", str(vp)]), 0)
        make_skill(self.root, "social", "tiktok-draft-post")
        self.assertEqual(lsn.main(["--root", str(self.root), "--vocab", str(vp)]), 1)
        warn = dict(self.vocab, mode="warn")
        vp.write_text(json.dumps(warn), encoding="utf-8")
        self.assertEqual(lsn.main(["--root", str(self.root), "--vocab", str(vp)]), 0)
        self.assertEqual(lsn.main(["--root", str(self.root), "--vocab", str(vp), "--strict"]), 1)


class RepositoryTests(unittest.TestCase):
    def test_repository_names_pass(self):
        vocab = json.loads((REPO / "docs" / "naming-vocabulary.json").read_text(encoding="utf-8"))
        result = lsn.lint(REPO, vocab)
        if vocab.get("mode") == "warn":
            self.skipTest(f"warn mode: {len(result['errors'])} names still to migrate")
        self.assertEqual(result["errors"], [], json.dumps(result["errors"], indent=2))

    def test_vocabulary_is_well_formed(self):
        vocab = json.loads((REPO / "docs" / "naming-vocabulary.json").read_text(encoding="utf-8"))
        self.assertNotIn("core", vocab["verbs"])
        self.assertEqual(len(vocab["nouns"]), len(set(vocab["nouns"])))
        for word in list(vocab["verbs"]) + vocab["nouns"]:
            self.assertRegex(word, r"^[a-z0-9]+$")
        for verb, definition in vocab["verbs"].items():
            self.assertTrue(definition.strip(), f"verb '{verb}' needs a definition")


if __name__ == "__main__":
    unittest.main()
