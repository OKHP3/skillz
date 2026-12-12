# Apply and track

Neutral owners: `okhp3-application-action-gates`,
`okhp3-job-application-completion`, `okhp3-application-submission-proof`,
`okhp3-application-status-reconcile`. Source IDs refer to [sources](sources.md).

## Route classification

| Route | How to tell | Rules that apply |
|---|---|---|
| Indeed Apply | The application finishes on Indeed. Indeed's employer policy says Indeed Apply candidates must not be sent to another site or asked to apply again elsewhere. | This package plus the neutral gates. (Documented, S11) |
| Employer site | The posting sends the candidate to the employer's own portal or applicant tracking system. | That portal's rules under the same gates. Indeed status tracking is usually unavailable. (Documented, S8) |

Record the route on the application record before preparing anything.

## Screener questions (Indeed Apply)

| Fact | Consequence | Label |
|---|---|---|
| Screeners can be text, long text, single or multiple choice, follow-up choices, dates, file uploads, information panels and repeatable groups. | Read the exact question type and options before drafting an answer. | Documented, S10 |
| A qualification can be defined on a question. For the non-blocking type, Indeed delivers every application whether or not the answers meet it. | A missed qualification does not stop delivery but is visible to the employer. Answer truthfully; never shade an answer to pass. | Documented, S10 |
| A file question allows 5 MB per file and 15 MB per application, and is not meant for résumés. | Check file size before approval. | Documented, S10 |
| Demographic questions are limited to US jobs and sit in their own section. | These are the candidate's own answers; never fill them. | Documented, S10 |
| Employers may not post more than 100 screener questions. | Expect long forms; save drafts and hand back blocked fields. | Documented, S11 |

## Final review before Submit

1. Confirm the live posting and requisition match the approved opening.
2. Confirm the live résumé file on the account is the approved file for this
   opening (one file at a time; see [profile and résumé](profile-and-resume.md)).
3. Show every screener answer and any file transfer to the candidate.
4. Check My Jobs and the tracker for an earlier attempt.
5. Submit once on the candidate's yes, then verify with
   `okhp3-application-submission-proof`.

## My Jobs statuses

| Status | Set by | What it proves |
|---|---|---|
| Applied | Indeed | Indeed recorded a submission. |
| Employer reviewing applications | Indeed | The employer is reviewing the pool, not necessarily this application. |
| Response seems unlikely | Indeed | A prediction. Not a rejection. |
| Job closed | Indeed | The posting closed or expired. Not a decision on the candidate. |
| Application viewed | Employer | The employer opened it. |
| Employer reached out | Employer | Contact through Indeed messaging. |
| Not selected by employer | Employer | A rejection. |
| Interviewing, Offer received, Hired, No longer interested | Candidate (employer can set the first three) | Whoever set it says so; check the source. |

All rows documented in S8. Also documented there: Indeed-set statuses are only
available in the mobile app; employer-site applications usually show no
employer status; withdrawing works only for applications made on Indeed and may
prevent reapplying; applications older than six months, made off Indeed, or made
under another account may not appear.

## Safety

Documented in S9: a candidate never pays to apply, never sends or receives money
for an employer (including wire transfers and check cashing), and should treat
misspelled or free-mail sender addresses, offers without an interview, a job that
differs from the one applied for, and chat-app-only contact as red flags. Route
any suspicious message to `okhp3-recruiter-legitimacy-check` before replying or
sharing anything.
