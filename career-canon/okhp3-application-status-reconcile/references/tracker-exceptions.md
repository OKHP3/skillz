# Intentional tracker differences

Use this procedure when the candidate has expressly requested a local tracker
stage ahead of the employer milestone. Verify the instruction, its scope and
the meaning of the control. An organizational preference cannot authorize a
false attestation to a platform or employer. If the label has that effect,
keep the discrepancy in a permitted private note instead.

1. **Record the exception.** In the existing private record, bind the listing
   and row to the account, employer tenant, requisition, route, attempt and
   form. Preserve the observed employer state, displayed stage, reason,
   authority, decision date, owner for each destination and return condition.
   For example, a local Applied grouping can carry a current warning of
   "Draft awaiting capacity as of 2031-05-30." Leave the submission date blank.
   Count the underlying employer milestone once, independent of tracker labels.
2. **Check the trigger.** Require an authenticated receipt or employer record
   for that exact attempt and form. A reminder or a vacancy opening leaves
   the warning active. Resolve conflicts and uncertain attempts through
   evidence review without another submission. A closed listing alone leaves
   the outcome open. If the draft closed unsubmitted, retain that outcome,
   end the wait and review the authorized closure correction separately.
   Never infer permission to archive, discard or switch applications.
3. **Reconcile in place.** Preserve the confirmed event immediately with its
   stable identity, even if a downstream record is inaccessible. Recheck
   each current owner, scope, audience and row. If Applied already matches,
   change only the warning in the note. Keep it as dated history alongside
   the new current fact, for example "Submission confirmed on 2031-06-02 by
   employer receipt." Record a submission date only if independently supplied
   by the evidence. Preserve unrelated text and any later disposition.
   A newer stage or revoked instruction requires fresh reconciliation.
4. **Recover independently.** Require an authorized atomic precondition or
   verified exclusive writer through commit, with per-event deduplication.
   Stage a proposal when that guard is unavailable. Verify the actual note
   and every intended field at each destination. Do not replay uncertain
   writes while investigating. Retain successful readbacks and resume only
   missing work with its current owner. Retire the exception once every
   required destination verifies the current facts. Keep prior decisions
   and any separate outstanding actions.

## Offline planning

The optional [Python helper](../scripts/tracker_exception.py) takes normalized
observations and proposes actions. The caller verifies evidence, mappings,
scope and freshness. The helper has no write or submission capability. See
the [synthetic calls](../evals/test_tracker_exception.py) for inputs.

- Pass the six opaque identity strings from step 1 in order as the key, plus
  the current actor and explicit display authority. Use no private artifacts.
- Evidence carries its own key and kind. Use exact_receipt or portal_submitted
  only for verified submission events. Supply one stable milestone across
  corroborating sources. Use null for an unknown submission date.
- Include every required destination, even blocked ones. Bind each to the
  same key and milestone. Use tracker for an existing stage override and
  record for other field updates. The expected stage is the approved local
  grouping. Mark pending only after a fresh read identifies a safe delta.
  Mark uncertain after a possible write and verified only after readback
  confirms the complete intended result, including the current note.
  The owner, authorized and guarded fields apply to that specific correction.
