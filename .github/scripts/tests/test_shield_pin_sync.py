import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import shield_pin_sync as sync  # noqa: E402

OLD, NEW, DOCS = "a" * 40, "b" * 40, "c" * 40


def fake(green=(NEW, DOCS), status="ahead", files=("skill_security/vendors.py",)):
    def fetch(path):
        if path.startswith("repos/OKHP3/skillz-shield/commits?"):
            return [{"sha": DOCS, "commit": {"committer": {"date": "2026-12-10T00:00:00Z"}}},
                    {"sha": NEW, "commit": {"committer": {"date": "2026-12-09T00:00:00Z"}}},
                    {"sha": OLD, "commit": {"committer": {"date": "2026-12-01T00:00:00Z"}}}]
        if "/check-runs" in path:
            sha = path.split("/commits/")[1].split("/")[0]
            conclusion = "success" if sha in green else "failure"
            return {"check_runs": [{"name": "contracts", "status": "completed", "conclusion": conclusion},
                                   {"name": "verify / live-engines", "status": "completed", "conclusion": conclusion}]}
        if "/compare/" in path:
            head = path.rsplit("...", 1)[1]
            return {"status": status, "files": [{"filename": "docs/x.md"}] if head == DOCS else [{"filename": f} for f in files]}
        raise AssertionError(path)
    return fetch


class ShieldPinSyncTests(unittest.TestCase):
    def test_skips_docs_only_commit_and_takes_newest_verified_control_change(self):
        self.assertEqual(sync.candidate(OLD, fake()), (NEW, "2026-12-09"))

    def test_unverified_commits_are_never_adopted(self):
        self.assertIsNone(sync.candidate(OLD, fake(green=())))

    def test_never_moves_backward_or_sideways(self):
        self.assertIsNone(sync.candidate(OLD, fake(status="diverged")))

    def test_every_pin_is_rewritten_together(self):
        text = f"uses: OKHP3/skillz-shield@{OLD} # old\n  uses: OKHP3/skillz-shield@{OLD} # old\n"
        updated = sync.rewrite(text, NEW, "2026-12-09")
        self.assertEqual(sync.current_pin(updated), NEW)
        self.assertEqual(updated.count("# verified Shield main 2026-12-09"), 2)

    def test_mixed_pins_fail_closed(self):
        with self.assertRaises(ValueError):
            sync.current_pin(f"OKHP3/skillz-shield@{OLD}\nOKHP3/skillz-shield@{NEW}\n")


if __name__ == "__main__":
    unittest.main()
