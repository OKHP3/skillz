import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_docs.py"


class CheckDocsTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.git("init", "-q")

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def write(self, name, text=""):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def run_check(self, *args):
        self.git("add", "-A")
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--root", str(self.root), *args],
            capture_output=True, text=True, encoding="utf-8",
        )

    def found(self, agents, *args):
        self.write("AGENTS.md", agents)
        result = json.loads(self.run_check("--json", *args).stdout)
        return [(f["kind"], f["target"], f["line"]) for f in result["findings"]]

    def test_clean_guide_passes(self):
        self.write("src/app.js")
        self.write("package.json", '{"scripts": {"build": "x", "test": "y"}}')
        self.write("AGENTS.md", "See [src](src/app.js) and `src/app.js`.\n\n```bash\nnpm test\nnpm run build\n```\n")
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_missing_link_and_path(self):
        self.write("docs/a.md")
        found = self.found("[a](docs/a.md#top) [b](docs/b.md)\n`docs/c.md:12`\n\n[r]: docs/d.md\n")
        self.assertEqual(found, [("link", "docs/b.md", 1), ("path", "docs/c.md", 2), ("link", "docs/d.md", 4)])

    def test_moved_file_is_suggested(self):
        self.write("scripts/archive/old.py")
        self.write("AGENTS.md", "Run `scripts/old.py`.\n")
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("same name: scripts/archive/old.py", result.stdout)

    def test_ignored_sites_samples_and_other_projects_are_skipped(self):
        self.write(".gitignore", "out/report/\n")
        self.write("out/keep.md")
        self.write("docs/a.md")
        self.assertEqual(
            self.found(
                "`out/report/` `other/place.md` `docs/X.Y.Z.md` `docs/*.md` `docs/<name>.md` `and/or`\n"
                "[x](https://example.com/a.md) [m](mailto:a@example.com) [t](#top)\n"
                "`[code](docs/gone.md)` <!-- [c](docs/gone.md) -->\n\n```md\n[s](docs/gone.md)\n```\n"
            ),
            [],
        )

    def test_blank_lines_in_gitignore_hide_nothing(self):
        for ending in ("\n", "\r\n"):
            (self.root / ".gitignore").write_bytes(f"a{ending}{ending}b{ending}".encode())
            self.write("docs/a.md")
            self.assertEqual(self.found("`docs/gone.md`\n"), [("path", "docs/gone.md", 1)])

    def test_scripts(self):
        self.write("package.json", '{"scripts": {"build": "x"}, "devDependencies": {"vite": "1"}}')
        found = self.found(
            "`pnpm gone` `pnpm install` `pnpm vite` `npm ci` `npm run lost` `pnpm --filter web gone2`\n"
            "`npm --prefix app run elsewhere` `pnpm run build:*`\n\n"
            "```bash\nCI=1 yarn missing && npm test  # npm run comment\n```\n"
        )
        self.assertEqual(
            [f[1] for f in found],
            ["pnpm gone", "npm run lost", "pnpm gone2", "npm run elsewhere", "yarn missing", "npm test"],
        )

    def test_package_commands_are_not_scripts(self):
        self.write(
            "package.json",
            '{"scripts": {"build": "x"}, "devDependencies": {"typescript": "1", "@playwright/test": "1", "vite": "1"}}',
        )
        found = self.found(
            "`npm test` `npm run vite` `pnpm vite` `pnpm tsc` `pnpm playwright` `bun test` "
            "`pnpm --filter web` `pnpm --filter web run build` `pnpm -w build` `pnpm -w lost`\n"
        )
        self.assertEqual([f[1] for f in found], ["npm test", "npm run vite", "pnpm lost"])

    def test_long_lines_finish_quickly(self):
        self.write("package.json", "{}")
        flags = "--a " * 3000
        self.write(
            "AGENTS.md",
            f"```\nnpm {flags}/x\nnode {flags}/x\nnpm {'--filter ' * 3000}/x\n```\n" + "<!-- " * 20000 + "`" * 20001,
        )
        start = time.monotonic()
        self.run_check()
        self.assertLess(time.monotonic() - start, 10)

    def test_submodules_links_and_outside_paths(self):
        self.write("docs/a.md")
        try:
            (self.root / "manual").symlink_to("docs", target_is_directory=True)
            outside = tempfile.NamedTemporaryFile(suffix=".md", delete=False)
            outside.write(b"[secret](docs/gone.md)")
            outside.close()
            self.addCleanup(Path(outside.name).unlink)
            (self.root / "CLAUDE.md").symlink_to(outside.name)
        except OSError:
            self.skipTest("this system can't create links")
        self.write("AGENTS.md", "`manual/a.md` [a](manual/a.md)\n\n[1]: see notes\n\n```\npython3 ../gone.py\n./gone.sh\n```\n")
        self.git("update-index", "--add", "--cacheinfo", "160000," + "1" * 40 + ",vendor")
        result = self.run_check()
        self.assertIn("1 to review", result.stdout)
        self.assertIn("runs ./gone.sh", result.stdout)
        self.assertIn("Not checked: CLAUDE.md", result.stdout)
        self.assertNotIn("secret", result.stdout)

    def test_odd_characters_print_on_any_terminal(self):
        self.write("AGENTS.md", "[a](x\u2192.md)\n")
        self.git("add", "-A")
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--root", str(self.root)],
            capture_output=True, env={**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"},
        )
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn(b"\\u2192", result.stdout)

    def test_plain_words_are_not_commands(self):
        self.write("package.json", "{}")
        self.assertEqual(self.found("Use `the pnpm workspace` and pnpm gone.\n"), [])

    def test_command_files(self):
        self.write("tools/ok.py")
        found = self.found("```bash\npython3 tools/ok.py\nbash tools/gone.sh\n```\n\n```bash\ncd app\nnode x.js\n```\n")
        self.assertEqual(found, [("command", "tools/gone.sh", 3)])

    def test_nested_guide_resolves_from_its_folder(self):
        self.write("AGENTS.md")
        self.write("app/src/a.ts")
        self.write("app/README.md", "[a](src/a.ts) `src/a.ts` `app/src/a.ts` [b](src/b.ts)\n")
        result = json.loads(self.run_check("--json").stdout)
        self.assertEqual([f["target"] for f in result["findings"]], ["src/b.ts"])

    def test_unnamed_folders_are_notes(self):
        self.write("web/a.txt")
        self.write(".github/workflows/ci.yml")
        self.write("AGENTS.md", "Workflows live in .github.\n")
        result = self.run_check()
        self.assertEqual(result.returncode, 0)
        self.assertIn("never names web/, .github/workflows/ci.yml", result.stdout)

    def test_unreadable_package_is_reported(self):
        self.write("package.json", "{broken")
        self.write("AGENTS.md", "`pnpm gone`\n")
        result = self.run_check()
        self.assertEqual(result.returncode, 0)
        self.assertIn("Not checked: scripts, because package.json", result.stdout)

    def test_cannot_run(self):
        self.write("sub/a.txt")
        self.assertEqual(self.run_check().returncode, 2)
        self.write("AGENTS.md")
        self.assertEqual(self.run_check("NOPE.md").returncode, 2)
        self.assertEqual(self.run_check("--root", str(self.root / "sub")).returncode, 2)


if __name__ == "__main__":
    unittest.main()
