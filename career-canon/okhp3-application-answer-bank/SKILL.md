---
name: okhp3-application-answer-bank
description: >
  Keep a private bank of the candidate's own answers to recurring application
  and profile questions, each with its source, date, scope and sensitivity
  class, and map a new form's questions to it. Covers hard constraints used
  for screening (location, relocation, travel, arrangement), availability,
  employment history as stated, and the classes an agent must never answer
  alone: legal attestations, voluntary self-identification and compensation.
  Detects stale or conflicting answers, including old data held in employer
  portal profiles created years earlier. Use before filling an application or
  profile, when a form asks something new, or when the candidate updates a
  preference.
license: MIT
metadata:
  author: Jamie Hill (OverKill Hill P³)
  version: 0.2.1
  maturity: draftable
  category: career-operations
  origin: okhp3/askjamie-foundry
  homepage: https://overkillhill.com
  author-github: https://github.com/OKHP3
  in_scope: "Candidate-stated answers with provenance, sensitivity classes, question mapping, staleness and conflict checks, and portal profile drift."
  out_of_scope: "Inventing answers, answering attestations or self-identification for the candidate, storing government or account numbers, and submitting forms."
---

# okhp3-application-answer-bank

**OverKill Hill P³** · [overkillhill.com](https://overkillhill.com) · [github.com/OKHP3](https://github.com/OKHP3)

Every employer portal asks the same thirty questions in slightly different
words, and a few of them carry legal weight. An agent that improvises an
answer once will improvise a different one next week. The bank fixes that:
one answer per question, in the candidate's words, with where it came from
and how far the agent may use it.

## Scope

Own the answers. Filling the form belongs to `okhp3-job-application-completion`;
approvals for attestations and submission belong to
`okhp3-application-action-gates`; screening a posting against hard
constraints belongs to `okhp3-posting-verification`; the evidence behind
résumé claims belongs to `okhp3-career-evidence-canon`.

## Sensitivity classes

| Class | Examples | Agent may |
|---|---|---|
| ordinary | Preferred name, availability date, notice period, how they heard of the role | Use as stored when still current |
| constraint | Home metro, relocation terms, onsite days, travel cap, arrangement | Use for screening; answer on forms as stored |
| history | Employers, titles, dates, education as the candidate states them | Use as stored; never smooth gaps or merge roles |
| compensation | Floor, target, current pay | Hold privately; enter only where the candidate approved that figure for that form |
| attestation | Work authorization, sponsorship, non-compete, prior employment with the employer, background consent | Prefill only from the candidate's own stated answer; the candidate confirms each one |
| self-id | Voluntary gender, race, veteran, disability questions | Leave for the candidate without making a default selection |
| never-stored | Government ID numbers, bank or card numbers, passwords, verification codes | Do not store; the candidate types them |

## Procedure

1. **Load the bank and check freshness.** Read each entry's date. Constraint
   and compensation entries older than the candidate's review interval, or
   older than any newer statement in the conversation, are stale; ask before
   using them.
2. **Map the form.** For each question on the form, find the bank entry that
   answers it, including reworded versions ("Are you willing to relocate?",
   "Can you work from our office in…"). Record the mapping as exact, reworded
   or none.
   For dates and duration, [match the event](references/answer-bank-schema.md#employment-events)
   and precision before treating two questions as equivalent. Keep a
   role-specific exception scoped to that role and action. An exception to a
   screening limit does not change the default or answer a form question.
3. **Apply the class rules.** Fill ordinary, constraint and history answers.
   Mark attestation answers as prefilled-for-confirmation. Leave voluntary
   self-identification to the candidate. Enter compensation only when that
   figure was approved for that specific form.
4. **Never infer.** A question with no entry stays blank and goes on the
   candidate's list. Do not derive an answer from a résumé, a profile, a past
   form or a likely guess. Do not round dates, titles or degrees.
5. **Detect conflicts.** Compare the bank with the résumé version being
   submitted and with any portal profile the employer already holds. Portal
   accounts persist for years and keep the history, résumé and answers from
   the last application; parsed history often splits or merges roles. List
   every field where the portal, the résumé and the bank disagree, and which
   value the bank says is current.
6. **Capture new answers from the candidate.** When the candidate answers a
   new question, store it with source (their message), date, scope (all
   forms, this employer, this kind of role) and class. Do not store their
   answer to a never-stored item. On correction, identify affected drafts,
   duration calculations and documents by source and field. Recheck only
   dependent answers and approvals. Preserve submitted snapshots and flag
   any material discrepancy for separate review.
7. **Verify, then return the mapping.** Before returning, check every
   proposed answer against its entry's class rule and date; fix and re-check
   until none fails. Give the form's questions with the proposed answer, the
   class, the bank entry used and the action needed (none, confirm, candidate
   types, ask).

**Filing handoff.** Keep protected answers and the reusable bank in their approved store. Never export restricted fields into preparation notes.
Route any preparation files for one opening to `okhp3-career-file-routing`
for the direct `supporting-details` child of its verified private role-specific
résumé folder. Match the employer and requisition or posting first.
Return unresolved routes unsaved. This handoff grants no write authority.

## Output

```text
Form: employer, requisition, page or step
Question | Proposed answer | Class | Bank entry | Action
Stale entries: list with dates
Conflicts: portal vs résumé vs bank, with the current value
Unanswered: questions for the candidate, in form order
```

## Rules that do not bend

- The bank holds what the candidate said, not what an agent concluded.
- Attestations, self-identification and signatures are the candidate's, even
  when the stored answer is certain.
- Compensation figures never go into shared notes, file names, trackers
  visible to others or messages the candidate did not approve.
- The bank lives in the candidate's private store, never in a public repository.

## Resources

- [references/answer-bank-schema.md](references/answer-bank-schema.md):
  entry fields, a synthetic example and the mapping record.
- [Development cases](evals/evals.json) cover reworded questions, stale
  relocation terms, a portal profile from years earlier, attestation prefill,
  a missing answer and a request to store a government number. Draftable
  0.2.0 adds date precision and dependent corrections. No live benchmark, unseen holdout or
  native-host acceptance is claimed.

## About

Built by [Jamie Hill](https://overkillhill.com) · [OverKill Hill P³](https://overkillhill.com)
Published at [github.com/OKHP3](https://github.com/OKHP3)
Part of [AskJamie FoundRy](https://github.com/OKHP3/askjamie-foundry).
[MIT License](LICENSE.md). Free to use, fork, and adapt.
