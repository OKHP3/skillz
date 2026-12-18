"""Synthetic account-level release decisions. No portal, credentials or scheduler."""
import json
import runpy
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
planner = runpy.run_path(str(ROOT / "scripts" / "capacity.py"))
decide = planner["decide"]


def snapshot():
    # Exercise the example distributed with the package.
    doc = (ROOT / "references" / "checkpoint.md").read_text(encoding="utf-8")
    return json.loads(doc.split("~~~json", 1)[1].split("~~~", 1)[0])


class CapacityTests(unittest.TestCase):
    def setUp(self):
        self.r = snapshot()

    def expect(self, decision, reason):
        self.assertEqual(decide(self.r), {
            "target": self.r["target"], "decision": decision, "reason": reason,
        })

    def test_cap_01_full_does_not_request_approval(self):
        self.r["capacity"]["limit"] = 1
        del self.r["review"]
        self.expect("wait", "full")

    def test_cap_02_one_vacancy_one_priority(self):
        self.expect("handoff", "recheck_at_action")
        self.r["priority"].reverse()
        self.expect("hold", "verify_priority")

    def test_cap_03_notice_does_not_override_portal(self):
        self.r["decline_notice"] = "role-A"
        self.r["capacity"]["limit"] = 1
        self.expect("wait", "full")

    def test_cap_04_competing_workers(self):
        self.r["claim"]["target"] = "role-D"
        self.expect("hold", "verify_owner")
        self.r["claim"].update(target="role-B", worker="other")
        self.expect("hold", "verify_owner")
        self.r["pending"] = ["role-D"]
        self.expect("hold", "check_pending")

    def test_cap_05_closure_stops_even_at_capacity(self):
        self.r["capacity"]["limit"] = 1
        self.r["posting"] = "closed"
        self.expect("stop", "closed")
        self.r["attempt"] = "uncertain"
        self.expect("hold", "verify_attempt")

    def test_closure_conflicts_with_active_or_pending_target(self):
        self.r["posting"] = "closed"
        self.r["capacity"]["active"] = ["role-B"]
        self.expect("hold", "verify_attempt")
        self.r.update(capacity=None, pending=["role-B"])
        self.expect("hold", "verify_attempt")
        self.r["pending"] = []
        self.expect("stop", "closed")

    def test_cap_06_no_substitution(self):
        self.r["posting"] = "closed"
        self.expect("stop", "closed")
        self.r.update(target="role-D", posting="open")
        self.expect("hold", "verify_priority")

    def test_unverified_or_changed_account(self):
        for field, value in (("pool", "other"), ("revision", "r1"), ("complete", 1)):
            with self.subTest(field=field):
                self.r = snapshot()
                self.r["capacity"][field] = value
                self.expect("hold", "refresh_capacity")

    def test_counts_must_balance(self):
        for edits in ({"count": 0}, {"count": True}, {"limit": False},
                      {"active": ["a", "a"], "count": 2}, {"active": [""]}):
            with self.subTest(edits=edits):
                self.r = snapshot()
                self.r["capacity"].update(edits)
                self.expect("hold", "resolve_count")

    def test_confirmed_target_resumes_only_reconciliation(self):
        self.r.update(attempt="confirmed", capacity=None, posting="closed")
        self.expect("reconcile", "confirmed")
        self.r["reconciled"] = True
        self.expect("stop", "already_reconciled")
        self.r["identity_verified"] = False
        self.expect("hold", "verify_identity")

    def test_active_conflict_and_unknown_attempt(self):
        self.r["capacity"]["active"] = ["role-B"]
        self.expect("hold", "verify_attempt")
        self.r = snapshot()
        del self.r["attempt"]
        self.expect("hold", "verify_attempt")

    def test_policy_and_every_review_gate_fail_closed(self):
        for gate in ("eligible", "file_verified", "answers_verified", "authorized", "agreements"):
            for value in ("true", False, None):
                with self.subTest(gate=gate, value=value):
                    self.r = snapshot()
                    self.r["review"][gate] = value
                    self.expect("hold", "check_" + gate)

    def test_old_review_and_newly_filled_slot(self):
        self.r["review"]["revision"] = "r1"
        self.expect("hold", "refresh_review")
        self.r = snapshot()
        self.expect("handoff", "recheck_at_action")
        self.r["capacity"].update(active=["role-A", "role-E"], count=2)
        self.expect("wait", "full")

    def test_missing_or_duplicate_keys(self):
        with self.assertRaises(ValueError):
            decide({})
        with self.assertRaises(ValueError):
            json.loads('{"role":"x","role":"y"}', object_pairs_hook=planner["unique_fields"])


if __name__ == "__main__":
    unittest.main()
