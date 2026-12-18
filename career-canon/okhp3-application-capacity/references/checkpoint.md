# Capacity checkpoint

Retain the evidence source, observation time, trusted owner, last notified
decision and verification status for every requested destination in the
candidate's private record. Separate a changed blocker from a repeated poll.
For a scheduled check, suppress only unchanged routine results. On a direct
request, report the observation with its limits.

## Optional local replay

Pipe one JSON object to the [standard library planner](../scripts/capacity.py)
with Python 3.11 or newer. It reads standard input and returns one proposed
decision. It cannot acquire a lock, determine freshness, verify a receipt,
monitor a site, or grant permission. Supply verified evidence only.
Malformed checkpoint keys fail with a nonzero exit. Treat errors as holds.

~~~json
{
  "pool": "pool-A", "target": "role-B", "worker": "owner-C", "revision": "r2",
  "identity_verified": true, "attempt": "clear", "posting": "open",
  "priority": ["role-B", "role-D"], "pending": [],
  "capacity": {"pool": "pool-A", "revision": "r2", "complete": true,
               "limit": 2, "count": 1, "active": ["role-A"]},
  "claim": {"pool": "pool-A", "target": "role-B", "worker": "owner-C",
            "revision": "r2", "exclusive": true},
  "review": {"pool": "pool-A", "target": "role-B", "revision": "r2",
             "eligible": true, "file_verified": true, "answers_verified": true,
             "authorized": true, "agreements": true}
}
~~~

- Pool identifies the employer tenant, candidate account and shared limit.
  Use the same opaque role keys for capacity units and queue entries. Bind
  each target to its exact route, draft and attempt in the private crosswalk.
  Resolve duplicates and aliases first. If these units cannot be reconciled,
  leave capacity incomplete. Count is the independently verified employer total.
- Use a fresh revision for one uninterrupted review. Change it on a new
  observation, a different actor, any relevant state change or a pause.
  Invalidate the old claim, checks and count. Never relabel old proof.
- Attempt is clear only after prior history, exact receipts, pending actions
  and contradictory evidence have been resolved. Use confirmed only for exact
  proof. Set reconciled to true only after verifying all requested updates.
  Other attempt states block release. A closed posting requires verified closure.
- Priority is the current ordered candidate instruction. Pending lists unresolved
  attempts across the pool. Exclusive requires an actual sole-worker handoff
  or enforced coordination. Keep each review gate false when unknown. Agreements
  is true when no acknowledgment remains outstanding under current rules.

The example returns handoff for role-B. A second worker cannot infer a right
to role-D from that result. Serialize decisions, refresh under the claim and
record any attempted action before relinquishing it. If the submitting worker
disappears, reconcile the outcome before assigning a successor. A verified
failed attempt requires fresh authority and a new review before re-entry.
