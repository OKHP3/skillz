---
name: okhp3-linkedin-application-route
description: >
  Classify a LinkedIn job's apply route and run the LinkedIn-specific part of
  an approved application: Easy Apply steps up to the review screen, or the
  hand-off from a LinkedIn listing to the employer's own site. Use when asked
  to apply to, fill or prepare a LinkedIn posting, to choose the résumé file
  for Easy Apply, or to settle what LinkedIn's Applied label proves. Generic
  approval gates, completion and receipt proof stay with their own packages.
license: MIT
metadata:
  author: Jamie Hill (OverKill Hill P³)
  version: 0.1.1
  maturity: draftable
  category: career-operations
  origin: okhp3/askjamie-foundry
  homepage: https://overkillhill.com
  author-github: https://github.com/OKHP3
  in_scope: "Apply-route classification, Easy Apply field mapping and stop at review, résumé file selection, external hand-off, and LinkedIn status semantics."
  out_of_scope: "Final Submit, attestations, personal or legal answers the candidate has not supplied, passwords, recruiter messaging, and tracker writes."
---

# okhp3-linkedin-application-route

**OverKill Hill P³** · [overkillhill.com](https://overkillhill.com) · [github.com/OKHP3](https://github.com/OKHP3)

LinkedIn offers two apply routes that behave differently. Decide the route
first, then apply the shared gates from `okhp3-application-action-gates`.
This package holds the platform notes; it adds no authority. Obtain the
candidate, opening, approved résumé file and answers from the current task.

## Workflow

1. **Bind the opening.** Record the LinkedIn job ID, listed employer and title,
   and the employer requisition once seen. Confirm the posting is still open
   and that an earlier attempt does not exist in LinkedIn's applied list or the
   candidate's tracker. Work only in the candidate's own signed-in browser
   session; hosted browsers are commonly refused. If the session is signed out,
   stop: sign-in is the candidate's.
2. **Classify the route.** `easy-apply` keeps the application inside LinkedIn.
   `company-site` sends the candidate to the employer or its applicant system.
   Record which. A company-site route leaves this package at step 5.
3. **Pick the file.** Use the résumé file the candidate approved for this exact
   opening, as a PDF unless the posting asks otherwise. Check its file name
   before upload: the employer sees it, and a name carrying another
   requisition, employer or draft label must be fixed first. LinkedIn keeps
   recently used résumés; selecting a stored one is a file choice that needs
   the same check, because the newest stored file may belong to another role.
   File-picker uploads may need the candidate when the agent cannot drive the
   system dialog.
4. **Run Easy Apply to review, not past it.** Follow
   [the Easy Apply field map](references/easy-apply.md). Contact details are
   prefilled from the profile; confirm, do not invent. Answer screening
   questions only from the candidate's supplied answers or approved career
   record; a numeric years question needs the candidate's own figure. Work
   authorization, sponsorship, self-identification, disability, veteran and
   any statement the candidate certifies are the candidate's. On the review
   screen, read what will be sent, report any default such as a follow-the-
   employer checkbox, and stop. Submit is the candidate's unless their
   current, explicit approval covers Submit for this opening and the shared
   gates all clear; even then attempt it once.
5. **Hand off a company-site route.** Record the job ID to requisition
   crosswalk and the destination host, then continue with
   `okhp3-job-application-completion` under the shared gates. Applicant-system
   accounts, passwords, privacy consents, e-signatures and Submit stay with the
   candidate.
6. **Read LinkedIn's status correctly.** An Applied label after Easy Apply is
   good evidence that LinkedIn sent the application; route proof to
   `okhp3-application-submission-proof`. For a company-site route, LinkedIn may
   only record a click or ask whether the candidate applied. A click, a saved
   job or that prompt is not a submission. Answering the prompt changes the
   candidate's record, so leave it to them or ask first.
7. **Keep recruiter threads separate.** A recruiter may screen in LinkedIn
   messages with a résumé attached while the posting apply runs in parallel.
   Track the message and the application as separate milestones. Mail
   notifications show relay addresses and cannot see the conversation, so an
   empty inbox proves nothing; re-read the live thread before any reply, and
   route wording to the messaging packages.

Return one row per opening using [the route record](references/route-record.md).
[Synthetic development cases](evals/evals.json) cover route choice, file
names, screening answers, review-screen stops and status semantics. Easy Apply
steps beyond field observation are marked as platform behavior to verify on
screen. No live benchmark or unseen holdout has been run for this version.

**Filing handoff.** This covers local preparation, independently of any platform draft, upload or submission.
Route any preparation files for one opening to `okhp3-career-file-routing`
for the direct `supporting-details` child of its verified private role-specific
résumé folder. Match the employer and requisition or posting first.
Return unresolved routes unsaved. This handoff grants no write authority.

## About

Built by [Jamie Hill](https://overkillhill.com) · [OverKill Hill P³](https://overkillhill.com)
Published at [github.com/OKHP3](https://github.com/OKHP3)
Part of [AskJamie FoundRy](https://github.com/OKHP3/askjamie-foundry).
[MIT License](LICENSE.md). Free to use, fork, and adapt.
