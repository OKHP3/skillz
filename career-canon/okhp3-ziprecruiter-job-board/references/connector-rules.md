# ZipRecruiter connector rules

ZipRecruiter publishes an MCP connector. Tool names below are the connector's
own, read from its tool descriptions on 2026-12-12. An agent without the
connector does the same steps in the website, and the same rules apply. Check
the descriptions again when the connector updates; they are the contract.

| Tool | Changes the account? | Gate before calling |
|---|---|---|
| connection_status | No | None |
| connect_account | Starts a sign-in the candidate completes | Candidate asked to connect |
| search_jobs | No (signed-in searches may shape alerts) | None |
| get_profile | No | None |
| get_resume | No | None |
| update_profile | Yes, visible to employers | Yes for each approved field |
| upload_resume | Yes, replaces the résumé on file | Yes naming the file |
| create_application | Starts a draft; does not submit | Candidate chose the opening |
| submit_application | Yes, sends to the employer; may change the profile and résumé | Yes naming the opening and file |

## Search

- Location is a city, state, ZIP or postal code in the United States or
  Canada. Omitting it searches nationwide and returns a warning.
- Pay range is an overlap filter. Record the posted range for every result and
  compare it with the floor yourself.
- Echo the conversation identifier the tool returns on the next call.
- Never show the internal listing key as a user-facing identifier. Keep it
  privately as the listing's identity for deduplication, beside employer,
  title as posted, location, posted pay, the link as captured and the capture
  date.

## Profile writes

1. Call get_profile.
2. For each list field to change, copy the full current list, apply the
   change, and check the limits.
3. Show the candidate the before and after for each field.
4. Call update_profile with only the approved fields.
5. On violations, nothing saved. Fix every violation and resend the whole
   approved change.
6. Call get_profile again and compare.

## Applying

1. create_application for the chosen opening. Keep the job token.
2. Read `required`, the screening questions, the résumé alternative list and
   any continue link. A continue link means the rest happens on another page.
3. Collect every answer from the candidate. Dates as year and month.
4. Prepare submit_application: the job token, every answer, a location with a
   ZIP or postal code, the approved résumé file (a file, not encoded text),
   work history or education only if the alternative list names them, and no
   profile updates unless the candidate approved them for the profile itself.
5. Wait for the candidate's yes to that submission, then call it once.
6. Record the response and capture proof elsewhere; the response is not the
   employer's receipt.

## Failure handling

- A refused or failed write is not retried with altered content the candidate
  did not see.
- A sign-in that lapses mid-task goes back to the candidate.
- Report what the tool returned, not what was intended.
