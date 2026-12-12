# LinkedIn search and alert notes

Platform behavior changes without notice. Each note carries its basis:
**field** (seen during supervised use of this workflow) or **platform**
(general LinkedIn behavior or help-center guidance, not rechecked here).
Verify on screen before relying on either.

## What the platform can filter

| Criterion | LinkedIn control | Basis |
|---|---|---|
| Title and keywords | Keyword box; quoted phrases, `AND`, `OR`, `NOT` and parentheses | platform |
| Location, remote, hybrid, on-site | Location box plus work-arrangement filter | platform |
| Recency | Date posted (for example past 24 hours, week, month) | platform |
| Seniority | Experience level | platform |
| Contract or permanent | Job type | platform |
| Easy Apply only | Easy Apply filter | platform |
| Pay | Salary filter where the region and posting support it | platform |

## What must be screened from the posting text

Travel share, overnight travel, on-call or 24/7 queues, hands-on coding load,
language requirements, quota or bookings-based pay, staffing-firm client
identity, relocation terms, and a different location on the employer's own
posting. These never reach a platform filter reliably. **field**

## Field observations

- Most strong matches in one sweep used company-site apply, not Easy Apply. An
  Easy Apply filter alone would have hidden them. **field**
- A posting appeared in an alert but not on the employer's careers site, and
  another showed a different city on LinkedIn than on the employer's posting.
  **field**
- A listing still shown on LinkedIn was already closed at the employer. **field**
- Alert emails show counts of connections or alumni at the employer, not names.
  **field**
- Loading many profiles or pages quickly brought a temporary restriction that
  also blocked sending. Pace reads and stop on the first warning. **field**
- Hosted and automated browsers were refused; work ran only in the candidate's
  own signed-in browser. **field**

## Alert spec format

| Field | Example (synthetic) |
|---|---|
| Name | Architecture, remote, US |
| Keywords | `("enterprise architect" OR "solutions architect") NOT intern` |
| Filters | Remote; past week; mid-senior and director; full-time |
| Frequency and channel | Daily; email |
| Screens left to text | Travel cap, coding load, on-call |
| Approval | Candidate creates it, or approves this named alert for agent entry |
