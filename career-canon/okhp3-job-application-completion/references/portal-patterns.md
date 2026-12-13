# Employer portal patterns

Patterns that recur across applicant tracking systems and employer career
sites, whatever the vendor. Use them to plan the run and to know which steps
belong to the candidate.

## Accounts

- Most employer portals keep a separate candidate account per employer
  tenant. One vendor does not mean one login.
- Accounts persist for years. An account the candidate forgot can hold an old
  résumé, old answers and old parsed history. Check for an existing account
  before creating one, and review the stored profile before reusing it.
- Creating an account is the candidate's step. So is accepting the privacy
  notice or terms that come with it.

## Sign-in

- Methods vary per tenant: password, emailed link or code, or federated
  sign-in through a work, professional-network or consumer identity.
- When a draft exists, ask which identity created it. Signing in with a
  different federated identity can create a second, empty account.
- A password-only account cannot be opened by an agent that does not handle
  passwords; hand that step to the candidate or a supported credential tool.
- Verification codes sent to the candidate's phone are theirs to enter.

## Entry paths

| Path | What it does | Watch for |
|---|---|---|
| Autofill from résumé | Parses the uploaded file into the history fields | Split or merged roles, wrong dates, duplicated entries |
| Apply manually | Blank fields typed from the approved record | Slower, but nothing to undo |
| Use my last application | Copies a previous application's data | Carries old answers and the old résumé forward |
| Professional-network import | Pulls a profile into the form | Profile wording may differ from the approved résumé |

Pick the path that leaves the least to correct, and inspect every parsed field
against the approved record.

## Saved drafts

- A saved draft is not a submission. It can sit for weeks while the
  requisition closes; recheck liveness with `okhp3-posting-verification`
  before resuming.
- Drafts store answers from the day they were saved. Compare them with the
  current answer bank before continuing.

## Uploads

- Upload the reviewed PDF unless the posting asks for another format.
- Some browser automation shows a placeholder file name after upload. Confirm
  the file by evidence that ties it to the reviewed version: a portal preview
  whose content matches it, a known upload identifier, or a copy that can be
  downloaded and compared. Size and page count can rule a file out but never
  confirm it, because two role-specific versions can share both. Without that
  evidence, report the upload unverified; never by the displayed name.
- A connector that returns a document's extracted text has not returned the
  file. Do not upload re-created text in place of the reviewed bytes.
- File names and document properties should name only this opening.

## Session fragility

- Portal sessions expire, and cloud browsers can reset between steps,
  dropping a page the candidate was about to complete. Save progress at each
  page, note the step reached, and do not assume a page survived a pause.
- Hand-off steps, such as sign-in, attestation, signature and the final
  Submit, need the candidate present. Do not stage them for a run with no one
  there to act.
- Some sites block automated browsers. When one does, stop and report the
  step; do not route around the block.

## Quick-apply routes

A job board's one-click apply is a different route from the employer's
portal. It may send a profile rather than the tailored résumé, and it may not
appear in the employer's application history. Record which route was used
and do not apply twice through different routes without the candidate's
decision.

## Confirmation

- The strongest evidence is the portal's own application history showing the
  requisition as submitted, then an identity-matched confirmation email.
- A confirmation email can arrive late or land in another mailbox. Its
  absence alone is not proof the submission failed.

## Steps that stay with the candidate

Account creation, privacy or terms acceptance, electronic signature,
attestations such as work authorization or prior employment, voluntary
self-identification, and the final Submit unless the candidate authorized
submission for that exact requisition and route.
