"""Synthetic checks of the evidence reducer. No browser or applicant records."""

import runpy
import unittest
from dataclasses import replace
from pathlib import Path

module = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts" / "attachment_check.py"))
Observation = module["Observation"]
assess = module["assess"]

APPROVED = {k: "v-" + k for k in "abcdef"}
FINAL = Observation("pool", "a", "final", "v-a", True, True, True, True)


class AttachmentTests(unittest.TestCase):
    def test_att_01_replacement_resets_dependent_values(self):
        """ATT-01. A verified file cannot stand in for rechecking cleared fields."""
        for field in ("contact_matches", "history_matches", "answers_match", "agreement_scope_matches"):
            for value in (False, None, "true", 1):
                with self.subTest(field=field, value=value):
                    after = replace(FINAL, **{field: value})
                    history = [FINAL, Observation("pool", "a", "changed"), after]
                    self.assertEqual(assess("pool", APPROVED, history)["drafts"]["a"], "check_fields")

    def test_att_02_correlated_selections_expire_earlier_checks(self):
        """ATT-02. Separate four observed mismatches from two possible exposures."""
        history = [FINAL] + [Observation("pool", k, "review", "old") for k in "bcde"]
        report = assess("pool", APPROVED, history)
        self.assertTrue(report["correlated"])
        self.assertEqual(report["observed_mismatches"], list("bcde"))
        self.assertEqual(report["drafts"], {
            "a": "recheck", "b": "mismatch", "c": "mismatch",
            "d": "mismatch", "e": "mismatch", "f": "recheck",
        })
        fresh = replace(FINAL, draft="b", version="v-b")
        updated = assess("pool", APPROVED, history + [fresh])
        self.assertEqual(updated["drafts"]["b"], "verified_selection_and_fields")
        self.assertEqual(updated["drafts"]["a"], "recheck")
        self.assertEqual(updated["observed_mismatches"], list("bcde"))

    def test_later_switch_inside_affected_scope(self):
        events = [Observation("pool", k, "review", "old") for k in "bc"]
        for event in (Observation("pool", "a", "changed"), Observation("pool", "b", "review", "v-b")):
            result = assess("pool", APPROVED, events + [FINAL, event])
            self.assertEqual(result["drafts"]["a"], "recheck")

    def test_att_03_reverted_after_autosave(self):
        """ATT-03. A reload invalidates the previous final view, even before readback."""
        reopened = [FINAL, Observation("pool", "a", "changed")]
        self.assertEqual(assess("pool", APPROVED, reopened)["drafts"]["a"], "recheck")
        reverted = reopened + [Observation("pool", "a", "review", "old")]
        self.assertEqual(assess("pool", APPROVED, reverted)["drafts"]["a"], "mismatch")

    def test_att_04_duplicate_labels_have_no_verified_version(self):
        """ATT-04. Ambiguous display names never become version identifiers."""
        for value in (None, "", " "):
            report = assess("pool", APPROVED, [replace(FINAL, version=value)])
            self.assertEqual(report["drafts"]["a"], "ambiguous")

    def test_same_file_can_be_approved_for_two_roles(self):
        other = replace(FINAL, draft="b")
        report = assess("pool", {"a": "v-a", "b": "v-a"}, [FINAL, other])
        self.assertFalse(report["correlated"])
        self.assertEqual(set(report["drafts"].values()), {"verified_selection_and_fields"})

    def test_repeated_observation_is_one_draft(self):
        wrong = Observation("pool", "b", "review", "old")
        report = assess("pool", APPROVED, [FINAL, wrong, wrong])
        self.assertFalse(report["correlated"])
        self.assertEqual(report["drafts"]["a"], "verified_selection_and_fields")

    def test_account_and_attempt_boundaries(self):
        for event in (replace(FINAL, scope="other"), replace(FINAL, draft="unknown")):
            with self.assertRaises(ValueError):
                assess("pool", APPROVED, [event])


if __name__ == "__main__":
    unittest.main()
