# Outreach Tracker Lifecycle

A tracker turns each cycle into the same small set of steps. This reference
fits a spreadsheet or a database such as Notion. Map the names to the
sender's own schema; do not invent fields the schema lacks.

## Statuses

| Status | Meaning | Who moves it out |
|---|---|---|
| Needs triage | New candidate, not yet screened | Agent, after the exclusion screen |
| Needs note | In lane, screened, no draft yet | Agent, after drafting |
| Drafted, awaiting approval | Note written and gated | Sender, by approving or editing |
| Approved, queued | Sender approved the note | Sender, after verified manual send |
| Sent, pending | Invitation sent with the approved note | Platform, on accept or decline |
| Connected | Accepted | Terminal |
| Follow only | Low-odds or no hook; follow instead | Sender |
| Recruiter hold | Recruiter or sales profile held for a deliberate decision | Sender |
| Excluded | Matched an exclusion; reason recorded | Sender only |
| Email-gated | Connect requires the recipient's email | Terminal; never guess |
| Blocked | Connect unavailable or restricted | Terminal |

## Field rules

- Keep the note, its counted length, and a reviewer remark. The remark names
  the hook source and the rung, such as profile-based, and holds no private or
  sensitive detail.
- The approval field belongs to the sender. An agent never sets it, even when
  asked to approve a batch on the sender's behalf. A cleared approval on an
  edited note means the edit needs review again.
- Record timestamps for approved, sent, accepted, and last checked, in the
  sender's time zone.
- Before updating a row, confirm the row's title matches the intended person.
  Positional or cached row identifiers drift.
- A row can carry approval and an Excluded status at the same time when the
  sender approved before the screen ran. Excluded wins; never send it.

## Cycle

1. Intake: refresh statuses for sent rows, add new candidates, run the
   exclusion screen, and draft notes for in-lane rows. A small daily shortlist
   keeps review effort low.
2. Review: the sender edits and approves in the tracker.
3. Send: the sender sends approved rows by hand. Approval is not evidence of
   sending. Recheck relationship state, exclusions, and holds before handoff.
   Do not hand off pending, connected, excluded, follow-only, held, or
   unverified rows.
4. Feedback: run `wave-feedback.md` before the next batch.

Scheduled or unattended runs stop after step 1. Nothing in the cycle sends on
a timer, and nothing paces sends to look human.
