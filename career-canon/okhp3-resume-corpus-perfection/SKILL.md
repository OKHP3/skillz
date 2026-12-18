---
name: okhp3-resume-corpus-perfection
description: >
  Upgrade every role-specific résumé in a folder to its best honest version by
  writing a -PFCT sibling beside each original, never editing the original. Use
  when past résumés will guide future ones and weak versions must stop teaching
  bad habits. Grades, shards across parallel workers, verifies originals and
  logs every claim the candidate must confirm.
license: MIT
metadata:
  author: Jamie Hill (OverKill Hill P³)
  version: 0.2.2
  maturity: draftable
  category: career-operations
  origin: okhp3/askjamie-foundry
  homepage: https://overkillhill.com
  author-github: https://github.com/OKHP3
  in_scope: "Corpus grading, sharded perfection runs, original-file hashing, -PFCT sibling creation, number-provenance checks and consolidated confirmation lists."
  out_of_scope: "Editing or deleting originals, inventing facts, harmonizing conflicting figures without the candidate, submitting applications or changing sharing."
---

# okhp3-resume-corpus-perfection

**OverKill Hill P³** · [overkillhill.com](https://overkillhill.com) · [github.com/OKHP3](https://github.com/OKHP3)

Old résumés are training data for new ones. When half of them are mediocre,
every future draft inherits the mediocrity. This skill raises the whole corpus
to the gold standard in one controlled run, keeps every original untouched, and
leaves a clear list of what only the candidate can settle.

## Scope

Own the batch run: grading, sharding, -PFCT creation, verification and the
confirmation list. Scoring belongs to `okhp3-resume-quality-gate`; fact
conflicts belong to `resume-evidence-reconciliation`; new tailored résumés
belong to `okhp3-targeted-resume`.

## Prerequisites

- `okhp3-resume-quality-gate` and a current private ledger for the candidate.
- A gold reference (one or two of the candidate's best résumés) and the master
  sources named in the ledger.
- Write access to the résumé folders, and a private run folder outside them for
  shards, hashes and reports.
- The candidate's explicit request for the run. This creates many files.

## Procedure

1. **Grade the corpus** with the quality gate in catalog mode. Read the rank,
   the gate failures and the most common findings.
2. **Write the run playbook** from [references/playbook.md](references/playbook.md):
   the binding rules, the candidate's settled facts, disclosure boundaries and
   the evidence bank of verified numbers. Store it privately.
3. **Plan and hash:**
   ```
   python3 scripts/pfct_run.py plan --root <resumes> --run-dir <private-run> \
     --grades <resume-grades.json> --shards 5
   ```
   This records a SHA-256 for every original and balances shards by folder so
   versions of the same role stay with one worker.
4. **Perfect each file** (one worker per shard when parallel agents are
   available; brief them with [references/worker-brief.md](references/worker-brief.md)):
   open a copy with `scripts/pfct_tools.py`, apply ledger fixes, resolve every
   TODO by hand, strengthen the summary, evidence and tailoring from verified
   sources only, save `<stem>-PFCT.docx` with a stamp record so the copy is
   marked `hindsight`, names its original as parent and keeps the original's
   application date ([stamp contract](references/stamp.md)), re-grade, render to
   confirm pages, and read the final text start to finish.
5. **Conflicts are logged, not resolved.** When originals disagree with each
   other or with the evidence bank, keep the original's figure in that file and
   log it. Never pick a number the candidate has not chosen.
6. **Verify:**
   ```
   python3 scripts/pfct_run.py verify --root <resumes> --run-dir <private-run> \
     --ledger <ledger.json> --career-root <root>
   ```
   Pass requires zero changed originals, zero missing siblings, zero unreadable
   or near-empty siblings, and zero numbers that appear in a -PFCT file but in
   neither its original nor the masters. Then run
   `python3 scripts/resume_stamp.py check --file <each -PFCT file>`; every copy
   needs a passing stamp.
7. **Consistency pass and report.** Sweep for wording that workers resolved
   differently, fix the -PFCT files only, re-grade the corpus, and write a run
   summary: before and after grade counts, verification results, and one
   consolidated "for the candidate to confirm" list.

**Filing handoff.** Keep corpus reports in the private run area and preserve the required -PFCT sibling placement.
Route any preparation files for one opening to `okhp3-career-file-routing`
for the direct `supporting-details` child of its verified private role-specific
résumé folder. Match the employer and requisition or posting first.
Return unresolved routes unsaved. This handoff grants no write authority.

## Guardrails

- Same job, same story: keep the original's target role, positioning and
  length (about plus or minus 15% of words, same rendered page count, three pages
  at most).
- Unverifiable numbers lose the number and keep the claim, and go on the list.
- Workers keep scratch files in their own subfolders and run document rendering
  with private profiles; shared scratch files collide.
- Future drafting starts from -PFCT siblings. Originals remain history.
- A run is a field observation, not a benchmark. Do not claim behavioral uplift.

## About

Built by [Jamie Hill](https://overkillhill.com) · [OverKill Hill P³](https://overkillhill.com)
Published at [github.com/OKHP3](https://github.com/OKHP3)
Part of [AskJamie FoundRy](https://github.com/OKHP3/askjamie-foundry).
[MIT License](LICENSE.md). Free to use, fork, and adapt.
