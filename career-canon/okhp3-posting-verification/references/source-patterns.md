# Source patterns for direct-apply openings

Recurring ways an opening's sources disagree. Each pattern names the trap, what
it looks like, and the safe handling. None of these is tied to one vendor; the
same shapes appear across applicant tracking systems and job boards.

## Identity

| Trap | Looks like | Handling |
|---|---|---|
| Title drift | The board says "Lead GenAI Architect"; the employer lists no such title | Search the employer by duties and location too. If still absent, verdict `not-found-at-source`, and say the board listing may be a quick-apply or staffing route |
| Reposted requisition | Old requisition page "does not exist"; same title appears under a new number | Treat as a new opening. Record the old number as lineage only |
| Recruiter role vs board role | A company recruiter writes about one role while the candidate saw another at the same company | Keep two openings. Ask the recruiter which requisition they mean before sending anything |
| Duplicate work items | Two tasks or tracker rows for one requisition | Merge on employer plus requisition; keep the newer materials and note the superseded ones |
| Board-only quick apply | One-click apply on a board, with no matching employer requisition | A separate route. Its confirmation comes from the board, and it may never create an employer-side record |

## Location and arrangement

| Trap | Looks like | Handling |
|---|---|---|
| Single-city board label | Board shows one city; employer lists two or more | Record every employer location. The board city is one of them, or a guess |
| Contradicting locations | Board says one metro; employer page says another state | Employer page wins. Report the conflict; the constraint result is `fails` or `unknown`, not `passes` |
| Primary location in the URL | The page address carries one city while the body lists more | Read the body, not the address |
| Arrangement silence | No remote, hybrid or on-site wording | `unknown`. A "flexible work" benefit line is not a remote arrangement |
| Travel stated as a ceiling | "Up to 25% travel" against a candidate's lower cap | `unknown` with the question to ask, unless the candidate's rule is stated as absolute |

## Liveness

| Trap | Looks like | Handling |
|---|---|---|
| Stale aggregator | Two copies say open, one says closed | Ignore all three for liveness. Read the employer page |
| Age label | "Posted 3 months ago" | Still open if the page says so, but flag as likely near close |
| Rolling window | "Open a minimum of 5 days, accepting until filled" | No close date exists; recheck right before applying |
| Closed while drafting | A saved portal draft outlives the posting | Recheck liveness immediately before resuming any application |
| Script-rendered page | A plain fetch returns navigation only | Authorized browser read, or `live-unconfirmed` |

## Capture

- Save the full posting and a requirements-only extract. Compensation,
  benefits, equal opportunity and legal text inflate keyword matching and
  should not drive tailoring.
- Match the role folder by employer and requisition or verified posting.
  Keep its actual name and use the direct `supporting-details` child.
  Use distinct dated names for the full posting and the job-description
  requirements extract. Pass the extract's verified location to grading.
- Record capture method (browser read, employer search result, supplied text).
  A summary produced by a fetch tool is not a capture of the text.
