---
name: okhp3-linkedin-job-search
description: >
  Search LinkedIn for new jobs, check Premium match details and screen openings
  for a candidate's review. Use for alert intake, search tuning, empty Saved
  queues, duplicate checks, authorized saves and learning from decisions.
  Hand off ranking, preparation and applications separately.
license: MIT
metadata:
  author: Jamie Hill (OverKill Hill P³)
  version: 0.2.0
  maturity: draftable
  category: career-operations
  origin: okhp3/askjamie-foundry
  homepage: https://overkillhill.com
  author-github: https://github.com/OKHP3
  in_scope: "Search and alert design, supervised discovery, match evidence, identity checks, candidate-authorized saves, tracker readback and search feedback."
  out_of_scope: "Bulk or unattended LinkedIn browsing, unapproved account changes, ranking, résumé drafting, applying and outreach."
---

# okhp3-linkedin-job-search

**OverKill Hill P³** · [overkillhill.com](https://overkillhill.com) · [github.com/OKHP3](https://github.com/OKHP3)

## Scope

Find **new openings worth a decision**. Give the candidate a reason to pursue,
a reason to hesitate and a specific next check. Keep search preferences,
account data, history and feedback in the candidate's private workspace.

## Choose the mode

- **Alerts or search design.** Use [search and alert guidance](references/search-and-alerts.md)
  to return exact searches and proposed alert settings. Changing notifications
  needs approval for the named alert and a readback.
- **Scheduled or offline.** Use authorized email, exports and tracker evidence
  only. Extract IDs and draft a shortlist. No live LinkedIn browsing, account
  changes, applications or messages.
- **Supervised discovery.** Use an authorized access path in the requested
  signed-in browser. Follow [the review procedure](references/review.md) one
  opening at a time. Default to recommendations. Save, annotate or update each
  tracker only within the user's stated scope.
- **Existing queue.** If discovery depends on Saved being empty, confirm the
  selected stage, loaded list, count and any active filters. A blank, failed
  or filtered view cannot prove zero. Test emptiness at the start of a discovery
  batch. Its own verified saves do not end that batch. On resumption reconcile
  pending writes first and check for intervening user changes. For a new run
  with existing jobs, follow the requested order and route to
  `okhp3-saved-opportunity-triage`. Never treat yesterday's
  approval queue as today's permission to apply.

## Run a search

1. **Recover constraints.** Read current instructions, approved evidence,
   previous decisions, the latest private search profile and tracker updates.
   Separate hard limits, preferences, unknowns and single-opening exceptions.
   Keep candidate facts distinct from platform inferences. Resolve material
   conflicts before acting. Use the [criteria map](references/search-and-alerts.md).
2. **Build exclusions once.** Index all available stages, prior receipts, drafts,
   held and archived rows, including records without LinkedIn IDs. Record gaps
   in coverage. Include explicitly excluded recruiters and employers. Keep
   recruiter, employer and client separate. Check fresh changes before a write.
   Never reopen old decisions on the strength of a repost.
3. **Find candidates.** Start with authorized alerts or exports and visible
   preferences. Run only eligible location passes, separating local and remote.
   Verify the interpreted location, work arrangement and filters. Log the exact
   pass that exposed each lead and retain overlaps without double counting.
4. **Review each new possibility.** Check identity, full requirements, employer
   evidence and the candidate's limits. Use available Premium match details for
   every plausible survivor and every proposed fit-based bypass. Record what
   the evidence changed, including disagreement and missing signals. A confirmed
   duplicate, closure or hard conflict can end review early. See
   [review and decision rules](references/review.md).
5. **Save only within scope.** Distinguish a recommendation, a verified save,
   a hold and a bypass. Verify the exact ID, current state and any requested
   notes or tracker updates. Preserve previous history. Never click Apply to
   check availability, spend a Top Choice credit or contact a recruiter as
   part of discovery.
6. **Return a decision list.** Follow [the lead record](references/lead-record.md).
   Give one row per distinct proposed opening, grouped or ordered as requested.
   Include observed coverage, material exclusions, pending writes and the next
   checkpoint. Ask for approval or decline by row when requested. End there.
7. **Learn from evidence.** Use [the feedback procedure](references/feedback.md)
   to compare passes and inspect missed opportunities. Carry an actionable test
   to the next search. Never silently change a constraint or use silence as
   feedback. The optional [local summary](scripts/search_review.py) needs only
   Python 3.9+ and a de-identified input stream. Manual review works without it.

## Handoff

Route ranking to `okhp3-saved-opportunity-triage`, a chosen posting to
`okhp3-job-description-decoder`, and a separately authorized application to
`okhp3-linkedin-application-route`. Use `okhp3-recruiter-legitimacy-check`
for unsolicited or agency leads before investing further effort. Keep
LinkedIn-only, conflicting and closed leads out of preparation. Keep search
criteria, alert records and comparison logs in their existing private home.
Route later preparation through `okhp3-career-file-routing` to the direct
`supporting-details` child of the verified role-specific résumé folder.
Leave unresolved routes unsaved.

[Synthetic cases](evals/evals.json) exercise these decisions. The package
claims no live benchmark, external holdout or platform authorization.

## About

Built by [Jamie Hill](https://overkillhill.com) · [OverKill Hill P³](https://overkillhill.com)
Published at [github.com/OKHP3](https://github.com/OKHP3)
Part of [AskJamie FoundRy](https://github.com/OKHP3/askjamie-foundry).
[MIT License](LICENSE.md). Free to use, fork, and adapt.
