# Improve the next search

## Close the loop

1. Before the next run, read the last checkpoint, new tracker outcomes and
   explicit feedback. Distinguish interest, declines with reasons, holds,
   applications, interviews and offers. Group praise leaves individual
   decisions pending. Employer rejection alone does not change candidate
   preferences. Do not infer disinterest from silence.
2. Attribute new openings to the first confirmed discovery. Also record
   all other routes and the first route used for review. If earlier sources
   are unknown, label the reconstruction and avoid comparative claims.
3. Compare similar windows, geography and effort. For each pass report
   unique new recommendations, verified saves, decisions, overlaps and
   minutes. Show approvals over explicit decisions alongside the pending
   count. Report useful leads per full review only when full reviews were
   counted consistently. Show zero-result passes. No denominator means
   unknown. The best source by volume may have taken the most time.
4. Inspect one borderline bypass, missing signal or contrary case if present.
   Count how often detailed checks revealed evidence that changed an initial
   judgment. Compare owner feedback by match level when available. Coverage,
   small samples and the subset reviewed limit conclusions. A recommendation
   or a match score is not an interview.
5. Log one next test in the private search record. Keep the baseline,
   proposed single change, reason, comparable window, success measure
   and result. Retain productive routes. Reduce effort on repetitive routes
   only after comparable runs. Recheck an older route occasionally. New
   hard exclusions require explicit candidate direction.

A sample change would replace “architect” with “process improvement lead”
while keeping location, duty and review time fixed. Compare unique viable
openings, subsequent approvals and newly introduced mismatches. If the new
title only adds quota roles, revert it and record why.

## Private handoff template

Use one line per pass in the candidate's established log.

| Pass and query | Active controls | Minutes | Fully read | Unique recommendations | Additional overlap | Saves verified | Approve / decline / pending | Next test |
|---|---|---:|---:|---:|---:|---:|---|---|
| Process design | National remote | 12 | 5 | 2 | 1 | 2 | 1 / 0 / 1 | Keep the duties and test one title change |

End with a short account of which filters would have hidden useful jobs,
what caused bypasses, how often Premium details were actually opened,
any corrected false positives or false negatives, and which question needs
a candidate decision. Read that entry before choosing the next queries.
Save only to authorized private destinations. Never update this package
or a persistent personal preference automatically.

## Optional local counter

For a consistent comparison use Python 3.9+ and the standard library.
Run `python scripts/search_review.py` from the package and supply a single
JSON object on standard input. It makes no requests or writes. Use
de-identified data only. No full text, links, account data or names.
Manual counts using the same rules are equally valid.

```json
{
  "passes": {"metro": 6, "remote": 8, "alternate": 3},
  "rows": [
    {"key":"a","sources":["metro","remote"],"decision":"recommend","saved":true,"depth":"details","level":"medium","effect":"promote","feedback":"approve"},
    {"key":"b","sources":["remote"],"decision":"hold","depth":"unavailable","effect":"unavailable"},
    {"key":"c","sources":["remote"],"decision":"bypass","depth":"skipped","effect":"unavailable"},
    {"key":"d","sources":["metro"],"decision":"recommend","depth":"summary","level":"high","effect":"unchanged"}
  ]
}
```

- Passes map neutral labels to minutes observed or `null` if unknown.
  Include passes that added no leads. Use one row per verified opening
  after merging aliases, with a unique opaque key. Count an existing
  repost once as `repost` if it has no other row in the comparison.
  For a possible duplicate keep its own provisional row on hold. Put
  first discovery first in the unique sources list.
- Decisions are `recommend`, `hold`, `bypass`, `existing`, `repost` and
  `closed`. Set `saved` true only after a verified new save. Record
  `feedback` as `approve`, `decline` or `pending` (default) for individual
  recommendations. This is retrospective feedback, never permission.
- Depth is `details`, `summary`, `unavailable` or `skipped`. Level is
  optional. Use a normalized short label for a visible job match level.
  Keep Top Applicant separate in the lead record. Effect is `promote`,
  `downgrade`, `unchanged` or `unavailable`. Reserve skipped for early
  stops. Only mark a change when the evidence check changed the decision.
- In the example, metro found both recommendations with one verified save,
  one approval and one pending. Remote assisted once. Alternate found zero.
  A single explicit decision cannot establish a winning search method.
