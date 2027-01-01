"""Keep checkouts free of line-ending noise on every computer.

Git for Windows checks text files out with CRLF unless the repository says
otherwise. When a Git without that setting reads the same folder, it lists
unchanged files as modified. The first rule in .gitattributes prevents that.
OverKill Hill's tests/test-line-endings.py checks the same rule there.
"""
from pathlib import Path
import os
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RULE = "* text=auto eol=lf"
FIXTURES = {
    "page.html": b"<p>one</p>\n<p>two</p>\n",
    "notes.md": b"one\ntwo\n",
    "legacy-crlf.txt": b"one\r\ntwo\r\n",
    "legacy-mixed.txt": b"one\r\ntwo\n",
    "image.png": b"\x89PNG\r\n\x1a\n\x00\x00data\r\n",
}


def git(cwd, *args):
    # Ignore the computer's own Git settings so that the test sets autocrlf itself.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    return subprocess.run(
        ["git", "-c", "safe.directory=*", "-c", "user.name=test", "-c", "user.email=test@example.invalid", *args],
        cwd=cwd, env=env, check=True, stdout=subprocess.PIPE, text=True,
    ).stdout


class LineEndingTests(unittest.TestCase):
    def windows_clone_read_elsewhere(self, attributes):
        """Check out with autocrlf=true, then list changes with autocrlf=false."""
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        source, clone = Path(temp.name, "source"), Path(temp.name, "clone")
        source.mkdir()
        git(source, "init", "-q")
        for name, data in FIXTURES.items():
            (source / name).write_bytes(data)
        # Store the bytes as they are, then add the rules, as this repository did.
        git(source, "-c", "core.autocrlf=false", "add", ".")
        git(source, "commit", "-qm", "files")
        (source / ".gitattributes").write_bytes(attributes)
        git(source, "-c", "core.autocrlf=false", "add", ".gitattributes")
        git(source, "commit", "-qm", "rules")

        git(temp.name, "clone", "-q", "-c", "core.autocrlf=true", str(source), str(clone))
        git(clone, "config", "core.autocrlf", "false")
        # A new mtime makes Git compare content instead of trusting its index.
        for name in FIXTURES:
            os.utime(clone / name, (1, 1))
        return clone, git(clone, "diff", "--name-only").split()

    def test_windows_checkout_is_clean_and_keeps_every_byte(self):
        clone, changed = self.windows_clone_read_elsewhere((ROOT / ".gitattributes").read_bytes())
        self.assertEqual(changed, [])
        for name, data in FIXTURES.items():
            self.assertEqual((clone / name).read_bytes(), data, name)

    def test_fixture_shows_the_noise_without_the_rule(self):
        _, changed = self.windows_clone_read_elsewhere(b"")
        self.assertEqual(changed, ["notes.md", "page.html"])

    def test_default_rule_is_first(self):
        # Later rules win, so a default that comes later would undo the others.
        lines = (ROOT / ".gitattributes").read_text(encoding="utf-8").splitlines()
        rules = [line for line in lines if line.strip() and not line.startswith("#")]
        self.assertEqual(rules[0], DEFAULT_RULE)


if __name__ == "__main__":
    unittest.main()
