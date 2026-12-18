"""Synthetic decision tests. No portals, storage or message delivery."""

import runpy
import unittest
from pathlib import Path

plan = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                          "scripts" / "tracker_exception.py"))["plan"]


class TrackerExceptionTests(unittest.TestCase):
    def setUp(self):
        self.key = ["account-a", "tenant-b", "role-c", "direct", "attempt-d", "full"]
        self.proof = dict(key=self.key, kind="exact_receipt", milestone="event-a")
        self.row = dict(key=self.key, milestone="event-a", kind="tracker", owner="writer",
                        state="pending", authorized=True, guarded=True,
                        expected_stage="Applied", stage="Applied")
        self.rows = {"board": self.row}
        self.request = dict(key=self.key, actor="writer", override_authorized=True,
                            evidence=self.proof, destinations=self.rows)

    def test_rec_01_display_does_not_set_submission(self):
        self.proof.update(kind="draft", milestone=None)
        self.assertEqual(plan(**self.request), {"state": "waiting"})

    def test_rec_02_same_stage_only_supersedes_warning(self):
        self.proof["submitted_on"] = "2031-06-01"
        self.assertEqual(plan(**self.request), {
            "state": "reconciling", "milestone": "event-a", "submitted_on": "2031-06-01",
            "actions": {"board": "plan_note_only"}})
        self.row["state"] = "verified"
        self.assertEqual(plan(**self.request)["state"], "resolved")

    def test_rec_03_resume_only_missing_destinations(self):
        self.proof["kind"] = "portal_submitted"
        self.rows["archive"] = dict(self.row, kind="record", state="blocked")
        self.rows["ledger"] = dict(self.row, kind="record", state="uncertain")
        self.row["state"] = "verified"
        result = plan(**self.request)
        self.assertIsNone(result["submitted_on"])
        self.assertEqual(result["state"], "reconciling")
        self.assertEqual(result["actions"], {"board": "unchanged", "ledger": "check_readback",
                                             "archive": "inspect_destination"})
        self.rows["archive"]["state"] = "pending"
        self.rows["ledger"]["state"] = "verified"
        self.assertEqual(plan(**self.request)["actions"], {
            "board": "unchanged", "archive": "plan_record_delta", "ledger": "unchanged"})

    def test_scope_includes_account_route_form_and_attempt(self):
        for i in range(len(self.key)):
            with self.subTest(index=i):
                other = self.key.copy()
                other[i] = "other"
                self.proof["key"] = other
                self.assertEqual(plan(**self.request), {"state": "verify_identity"})
                self.proof["key"] = self.key
                self.row["key"] = other
                self.assertEqual(plan(**self.request)["actions"]["board"], "verify_identity")

    def test_prior_verification_cannot_resolve_another_milestone(self):
        self.row.update(state="verified", milestone="old")
        self.assertEqual(plan(**self.request)["actions"]["board"], "verify_identity")

    def test_newer_tracker_stage_overrides_old_verification(self):
        self.row.update(state="verified", stage="Interview")
        report = plan(**self.request)
        self.assertEqual(report["state"], "reconciling")
        self.assertEqual(report["actions"]["board"], "reconcile_newer_stage")

    def test_ownership_stage_changes_and_missing_guards(self):
        for change, action in [({"owner": "other"}, "handoff"), ({"authorized": False}, "stage_only"),
                               ({"guarded": "false"}, "stage_only"),
                               ({"stage": "Interview"}, "reconcile_newer_stage")]:
            with self.subTest(change=change):
                self.rows["board"] = {**self.row, **change}
                self.assertEqual(plan(**self.request)["actions"]["board"], action)

    def test_listing_closure_is_separate_from_attempt_outcome(self):
        for kind in ("listing_closed", "reminder", "uncertain", "conflict"):
            self.proof["kind"] = kind
            self.assertEqual(plan(**self.request), {"state": "verify_attempt"})
        self.proof["kind"] = "closed_unsubmitted"
        self.assertEqual(plan(**self.request), {"state": "review_closure"})

    def test_no_implicit_override_or_vacuous_resolution(self):
        self.request["override_authorized"] = False
        self.assertEqual(plan(**self.request), {"state": "verify_override"})
        self.rows.clear()
        with self.assertRaises(ValueError):
            plan(**self.request)


if __name__ == "__main__":
    unittest.main()
