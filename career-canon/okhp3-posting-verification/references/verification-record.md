# Verification record

One record per opening per check. File it with both captures in the verified
role's private `supporting-details` child when authorized. Report unsaved
captures explicitly. Values below are synthetic.

```yaml
opening:
  employer: Northwind Distribution
  title_at_source: Principal Enterprise Architect
  title_as_seen: Principal Enterprise Architect, Digital
  requisition: REQ-10421
  lineage: [REQ-09877]          # earlier requisitions for the same title, if any
lead:
  seen_in: job-board alert
  seen_at: 2026-01-05
checked_at: 2026-01-06T14:10:00Z
sources:
  - kind: employer-requisition-page
    read_method: browser
    state: open
  - kind: aggregator
    read_method: fetch
    state: closed               # reported, not trusted
facts:
  locations: [Springfield, Riverton]
  arrangement: unknown          # remote | hybrid | on-site | unknown
  in_office_days: unknown
  travel: "up to 20%"
  pay_as_shown: private         # keep figures in the private capture only
  posted: 2025-12-20
  close_date: none stated
verdict: live-verified          # live-verified | live-unconfirmed | closed | not-found-at-source | conflict
conflicts:
  - field: locations
    board: Springfield only
    employer: Springfield, Riverton
constraints:
  result: passes                # passes | fails | unknown
  failing_field: null
  question_to_settle: null
prior_application:
  tracker_row: none found
  sent_mail: none found
  portal_notices: none found
capture:
  role_child: supporting-details
  full_text: posting-full-2026-01-06.md
  requirements_only: job-description-2026-01-06.md
next_action:
  action: decode the posting and tailor
  owner: agent
```

Rules:

- `verdict` comes only from the employer source. Other sources go under
  `sources` and `conflicts`.
- `constraints.result` is `unknown` whenever any compared field is unknown.
- `prior_application` lists where you looked, so "none found" is checkable.
