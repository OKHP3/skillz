"""Run with Python 3.9+ from any directory. Uses synthetic local inputs."""

import json
from pathlib import Path
import subprocess
import sys
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "balance_queue.py"


class QueueTests(unittest.TestCase):
    def setUp(self):
        self.data = {
            "snapshots": [{"badge": 6, "visible": ["a", "a", "b", "c", "d", "f"]},
                          {"badge": None, "visible": ["g", "e", "a"]}],
            "links": {"a": "A", "f": "A", "b": "B", "c": "C", "d": "D",
                      "g": "A", "e": "E"},
            "roles": {"A": "confirmed", "B": "pending", "C": "confirmed",
                      "D": "closed_without_submission", "E": "pending"},
            "actions": [{"role": "B", "owner": "one", "task": "slot"},
                        {"role": "E", "owner": "two", "task": "login"}]
        }

    def check_queue(self, code=0, raw=None):
        result = subprocess.run([sys.executable, "-B", str(SCRIPT)], capture_output=True,
                                text=True, input=raw if raw is not None else json.dumps(self.data))
        self.assertEqual(result.returncode, code, result.stderr)
        if code:
            self.assertFalse(result.stdout)
            return
        return json.loads(result.stdout)

    def test_reposts_and_badge(self):
        out = self.check_queue()
        self.assertEqual(out["snapshots"], [{"visible": 5, "badge_gap": 1, "new_roles": 4},
                                            {"visible": 3, "badge_gap": None, "new_roles": 1}])
        self.assertEqual((out["distinct_listings"], out["distinct_roles"]), (7, 5))
        self.assertEqual(out["roles"]["confirmed"], ["A", "C"])
        self.assertEqual(out["roles"]["pending"], ["B", "E"])

    def test_replay_and_transfer(self):
        before = self.check_queue()
        self.data["actions"].append(dict(self.data["actions"][0]))
        self.assertEqual(self.check_queue(), before)
        self.data["actions"][1]["owner"] = "one"
        after = self.check_queue()
        self.assertEqual(after["roles"], before["roles"])
        self.assertEqual(after["actions_by_owner"], {"one": 2})

    def test_followup_and_unlinked(self):
        self.data["links"]["g"] = None
        self.data["actions"].append({"role": "A", "task": "full", "owner": "two"})
        result = self.check_queue()
        self.assertEqual(result["unlinked"], ["g"])
        self.assertEqual(result["roles_with_actions"], 3)
        self.assertIn("A", result["roles"]["confirmed"])

    def test_conflicting_assignment(self):
        self.data["actions"].append({"role": "B", "owner": "two", "task": "slot"})
        self.check_queue(2)

    def test_duplicate_key(self):
        self.check_queue(2, '{"roles": {}, ' + json.dumps(self.data)[1:])

    def test_missing_next_action(self):
        self.data["roles"]["D"] = "unresolved"
        self.check_queue(2)

    def test_bad_mapping(self):
        del self.data["links"]["a"]
        self.check_queue(2)


if __name__ == "__main__":
    unittest.main()
