# Submission evidence record

Keep the record with the exact role's existing evidence. Use the same field names for a read-only report and include only values the response audience and surface may receive. When authorization is unclear, omit identifying details and private pointers.

| Field | Record |
| --- | --- |
| Application identity | Employer, exact requisition, privacy-safe applicant or account reference, target source, known posting or portal crosswalk, and authorized private record pointer. Use a provisional posting ID only for discovery. |
| Attempt identity | Stable attempt ID or uniquely identifying evidence. Record whether the evidence belongs to this attempt, an earlier submission, or an unresolved attempt. |
| Preflight | `ready_for_handoff`, `blocked`, or `not_checked`. Include the last verified requisition and selection, gate status, and remaining owner action. |
| Submission | `confirmed`, `not_submitted`, or `submission_uncertain`. Include submitting actor when known, evidence type and location, displayed application date, exact submission time if shown, confirmation event time if shown, and observation time. Preserve timezone and date precision for each. |
| Attachment | Approved source identifier and local SHA-256 if available, observed upload identifier or unique filename, last selection observation, and selection status. Track employer-stored byte verification separately. |
| Snapshot | Pointers to the exact available submitted-source résumé, cover letter if used, posting, and confirmation. Identify any missing item. Keep originals and earlier receipts intact. |
| Evidence write | For each receipt or snapshot, record destination, authorization, exact item, and `verified`, `unverified`, `blocked`, or `not_requested`. Check for an existing receipt using the applicant, requisition, and attempt identity. Use atomic create-if-absent or an append with a version guard. Stage the proposed receipt if an intervening edit could be overwritten. Keep an uncertain write unverified. A negative read alone does not resolve a write still in flight. An exact match resolves only that item. Report partial completion and hold replay for unresolved items. Retry only after definitive failure or with the same enforced idempotency identity and preservation of prior evidence. |
| Handoff | Remaining check, owner, and whether a repeat attempt must wait. |

## Evidence handling

- A named attachment on final review can verify selection when the name is unique and traceable to the approved upload. A duplicate display name, a profile-level upload, or a stale screenshot leaves selection unverified. Recheck after draft reopening or any edit that could change the selection. A preflight verification applies only to the observed form state. Preserve it as an observation when the selection at submission is unknown.
- Preserve the approved source file and its hash as source evidence. An exact receipt may confirm submission even when final attachment selection or employer-stored bytes are unavailable.
- If a prior submission is already confirmed, retain that evidence and classify the new attempt independently. Avoid a duplicate submission or packet.
- If an attempt may have executed, inspect authorized candidate history or role-specific correspondence. An unavailable portal, an ambiguous receipt, or silence leaves the attempt uncertain. An explicit form rejection can establish failure when bound to the attempt and uncontradicted.
- Keep personal answers, contact data, private links, attachments, and full receipt content within the authorized private destination. Report the minimum safe status when the audience or destination is unverified. Request a private destination before recording or sharing the underlying evidence. Public examples use synthetic identifiers and no real candidate records.

## When a selection changes

Group outstanding drafts by employer tenant and candidate account. Record a dated
observation per requisition, route and attempt. Distinguish the intended version,
the observed selection and the latest final review. A matching version on two
roles can be deliberate. A repeated observation on one draft counts once.

When the same **unexpected** version appears on two or more distinct drafts,
mark the potentially affected group for fresh review. Identify directly observed
mismatches separately from unchecked or previously correct drafts. Flag gaps in
inventory coverage. Leave other accounts and confirmed receipts alone. Shared
selections do not establish how the portal stores files or whether an employer
received them. Route any replacement or investigation of shared file dependencies
to the authorized owner.

For each affected draft, require a fresh final selection and comparison of all
dependent values with approved evidence. Include cleared or truncated contact
fields, parsed work history, eligibility answers and the scope of the current
agreements. Keep unknowns blocked and record only categories needing review.
A changed agreement goes to its authorized owner. A later switch, edit, reload
or loss of context invalidates prior checks in the affected group. If the portal
reverts after autosave, preserve the observed sequence and hold until a stable,
verified final review is available. Do not repeatedly change selections to test it.

### Optional offline check

The [Python helper](../scripts/attachment_check.py) processes supplied evidence
only. Use an opaque scope, a mapping of distinct draft keys to approved version
IDs and a chronological list of observations. Supply a version ID only when the
selection can be disambiguated. Record each context change with stage `changed`
before its readback. Use `review` for an intermediate selection and `final` for
the immediately current view. Only mark checks true if verified on that view,
including verified inapplicability. Omit personal values. Start a new assessment
if the approved versions change. Keep prior evidence in the private record.

```python
from scripts.attachment_check import Observation, assess

events = [Observation("group", k, "review", "previous") for k in ("a", "b")]
result = assess("group", {"a": "one", "b": "two", "c": "three"}, events)
# a and b have observed mismatches. c needs rechecking.
```

A verified selection and fields clear only this part of preflight. Authority,
duplicate checks and confirmation remain separate. The [offline tests](../evals/test_attachment_check.py)
exercise the helper with synthetic evidence.
