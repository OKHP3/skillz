# LinkedIn lead record

One row per LinkedIn job ID. Keep the full record in the candidate's private
tracker or workspace; public examples stay synthetic.

| Field | Record |
| --- | --- |
| Listing key | `linkedin:<job ID>`; link reposts to the first key |
| Employer and requisition | Listed employer; staffing firm and client kept separate; requisition from the employer posting when shown |
| Title, location, arrangement | As listed on LinkedIn, and as listed at the employer when different |
| Apply route | `easy-apply`, `company-site`, or `unseen` |
| Source and time | Alert email, search page or supplied export, with the date read |
| Verification | `confirmed-open`, `linkedin-only`, `mismatch`, `closed-at-source`, or `unchecked` |
| Screens | Each hard constraint as pass, fail or unknown, with the quoted reason |
| Next owner | Triage, decoder, legitimacy check, candidate, or none |

Counts are observed, not complete, unless every alert and page in scope was
read. Report the last item reached when coverage stops early.
