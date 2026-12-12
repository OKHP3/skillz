# Apply paths on Monster

Labels and sources are in [platform facts](platform-facts.md).

## Classify first

| Job page shows | Path | Where the application lives | Proof comes from |
|---|---|---|---|
| Quick Apply button (card tag Instant Apply) | Monster's own apply flow | Monster, then the employer's system | Monster's confirmation page or email |
| Apply button that opens an employer or applicant-tracking page | Redirect | The employer's career site | The employer site's confirmation |
| Apply button that stays on Monster with employer questions | Monster apply through an employer integration | Monster and the employer's system | Monster's confirmation, plus any employer email |

Record the path and the destination host before filling anything. A redirect to a
host that does not match the employer, or a page that asks for a payment, a bank
detail or an ID number, stops the application; check the employer and any
recruiter with `okhp3-recruiter-legitimacy-check`.

## Quick Apply data

Monster's partner guide lists what an Easy Apply sends: name, email, phone,
city, region, postal code, country, work authorization, the résumé file,
screening answers, the job reference and source attribution. Show the user each
value that will go before the first Quick Apply on an account. Work
authorization and screening answers that state facts about the user are theirs
to give.

## The gate sequence

1. Decode the posting (`okhp3-job-description-decoder`) and confirm fit.
2. Pick or tailor the résumé and pass `okhp3-resume-quality-gate`.
3. Run `okhp3-application-action-gates` for this opening: account, requisition,
   file, path, and every action that needs the user's yes.
4. Fill with `okhp3-job-application-completion` up to the first answer or step
   that is the user's, and stop there.
5. Before submit, read back the employer, the exact title, the listing ID (the
   UUID after the double hyphen in the job URL) and the attached file name.
6. Submit only on the user's yes for this requisition, or leave the submit to them.
7. Record proof with `okhp3-application-submission-proof`: account, listing ID,
   requisition if shown, file, time, path and the confirmation itself.

## Staffing firms

Staffing firms post client roles under the firm's name, often as hourly W-2
contracts. Keep the firm and the client as separate fields. Two listings for one
client role from different firms are one opportunity with two routes; ask the
user which route to use before applying to either, since two firms submitting the
same candidate can start a dispute over who represents them.
