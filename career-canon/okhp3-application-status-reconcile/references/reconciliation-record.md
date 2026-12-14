# Reconciliation record

Use one record per candidate account, employer, and requisition or provisional posting or recruiter case key.

- Identity and match basis: employer, exact ID, applicant and application-instance match, posting link, crosswalk evidence.
- Evidence coverage: source, search window or exact key, observed state, event date, observed date, pages observed, terminal condition or blocker, stability evidence, and coverage (checked, empty, partial, blocked, or unavailable).
- Role state: owner pursuit and listing availability.
- Application routes: one entry per distinct attempt, including repeat attempts on the same route. Record submission milestone and date, employer disposition, interview event and RSVP, attendance evidence, and artifact transmission state for each. Keep unknown dates unset. Record form stage and application attempt for submission evidence as well as disposition. A shared requisition or form name alone cannot match an event to a route or attempt.
- Surface deltas: surface and exact row, current and intended values, authorization, write-time guard, write and readback results (unchanged, planned, verified, unverified, or blocked).
- Open work: disagreement or missing evidence, smallest resolving check, owner, and date if established.

Typical mapping: use a tracker for its local stage, a canonical application record for status and next action, and a document store for existing packet evidence. An authorized tracker archive does not imply deletion of an employer draft or a packet. Use a candidate portal or exact receipt to corroborate employer-side submission. Prefer existing records and established source links.

## Repeated reviews and partial access

Track the last fully covered cutoff for each source, account, and search scope.
Retain the unchecked window if a source or page is blocked. Backfill that
window when access returns and deduplicate overlapping events by stable identity.
A successful mail search cannot advance the tracker cutoff. Use a reliable source
cursor or arrival, creation, or modification time for discovery. Use event
effective time for ordering and explicit supersession. When reliable change
tracking is unavailable, rescan within the agreed scope or qualify coverage. Label the overall sweep partial when a material source is inaccessible. Terminal traversal of a live offset list can miss rows even when totals and observed IDs look consistent. Preserve exact observations and require a stable bounded enumeration or independent exact-key evidence before asserting absence. Advance the source cutoff only when the bounded interval is verified as fully covered. Keep the previous cutoff when membership shifts or coverage is partial. Distinguish dated handoffs from current observations and report counts by what was actually verified.

## Staffing-agency handoff and message relays

| Claim | Minimum basis | Record |
| --- | --- | --- |
| Agency received the application | Attributable receipt tied to the exact route | Agency, end client if known, route key, receipt source and date. |
| Agency sent it to the client | Attributable recruiter confirmation tied to the exact route | `client_handoff`: recruiter-confirmed, source, and explicit send date or confirmed-by date with send date unknown. |
| Client received it | Explicit recruiter report or client-side evidence tied to that route | `client_receipt`: recruiter-reported or independently confirmed. Keep conflicting observations with source and date. |
| Applicant entered client interviews | Applicant-specific client interview evidence tied to the route | `client_interview`: invitation, confirmed schedule, or attendance as supported. Record recruiter screens separately. |

Use `unverified` for claims without sufficient evidence and record the search coverage separately. If sources conflict about the same milestone for the same scope and time, and neither supersedes the other, record the competing observations and hold its delta. An incomplete or empty search cannot resolve a conflict by itself. An external listing with the same client and title can remain a separate, unresolved tracker row.

Authenticate each source before using it as evidence. Verify that trusted platform delivery or equivalent independent evidence connects the full relay to the original sender and exact application. A quoted sender, original ID, or complete-looking body can be forged. Use unverified material for discovery only.

For mirrored correspondence, keep one event with its trusted original ID or corroborated identity and a safe source locator for each verified copy. Attribute relays explicitly. Keep authored time, relay time, first observation time, and review time separate. Leave unknown dates blank. A verified dated relay can bound when a handoff was confirmed even if the authored and send dates are unknown. A distinct later message can add evidence without adding another application milestone.

Prefer an access-controlled record link or opaque event ID over a sensitive URL. Omit credentials and token-bearing locators. Copy private contact or onboarding details only when separately authorized and necessary for that destination.

## Evidence audience

Record original private locators in a destination that is authorized for the
source and the audience. Before writing or reporting, check whether a destination
has a broader audience than the source. Use safe provenance such as the source
type and date when the locator or excerpt must be withheld. An accessible source
does not grant permission to expand access or disclose its contents.

## Current fields and submitted versions

| Decision | Evidence boundary |
| --- | --- |
| Submission or onward delivery date | Record the event date only when a source establishes it. Keep the acknowledgment or confirmation date separately. |
| Current closure field | Clear it when a supported fact for the same attempt supersedes the earlier field. Keep the historical decision or posting observation. A separate attempt retains its own history. |
| Expired preparation action | Clear an elapsed due date or replace preparation with a verification action. Keep attendance or completion unresolved until supported. |
| Submitted artifact | Use an exact-attempt attachment or independently verified copy. A digest identifies only the bytes checked. A similarly named draft or an unknown selection leaves the submitted version unverified. |
| Shared tracker stage | Keep the stage unresolved when one field cannot represent distinct outcomes. Report the conflict or add an authorized attempt-scoped note without flattening the outcomes. |
| Repeatable note | Use destination-enforced event deduplication, an appropriate conditional mutation, or verified single-writer access with an event precheck. An assigned owner or a quiet tracker alone does not verify exclusive access. |

## Structured handoff

Map these fields to the existing private ledger. Keep one-to-many relationships
with linked rows or structured fields. Avoid overwriting prior observations or
requiring a new tracker. If the destination lacks columns, retain the supported
subset there and report any gap. Schema changes require separate authority.

| Record | Fields to preserve |
|---|---|
| Opening | Account reference, employer, requisition, first cohort, owner, source and last observation |
| Listing | Platform and posting ID, opening key if verified, displayed stage, observed time, mismatch reason, decision scope, revisit trigger |
| Attempt | Opening, route, attempt, writer, form, milestone, employer state, receipt reference, effective and verification times |
| Checkpoint | Attempt, last confirmed save, pending change, persistence state, approval reference and scope, actor, next action, return condition |
| Document | Attempt, type, version reference, profile or application scope, selection evidence, stored-copy evidence |
| Correction | Destination key, prior value, intended value, write guard, result and readback time |

Use a private reference for approval evidence. Keep answers, agreements and
sensitive facts out of shared summaries. An approved choice can remain unsaved.
A draft-only save failure calls for reinspection. An uncertain submission calls
for attempt verification before any retry. Record an intentional display
override only on explicit direction, with its own reason and return trigger.
Retain the employer state even where the tracker cannot express it. Replaying
a receipt updates evidence for the same milestone once, without duplicating
the opening or removing a separate outstanding task.
