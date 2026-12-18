---
name: okhp3-linkedin-job-search
description: >
  Turn a candidate's target criteria into LinkedIn job searches and alert
  specs, then turn alert emails and search results into a verified,
  deduplicated lead list keyed by LinkedIn job ID. Use for building or
  auditing saved searches and job alerts, daily LinkedIn match sweeps, and
  checking a LinkedIn listing against the employer's own posting. Ranking,
  decoding and applying go to their own packages.
license: MIT
metadata:
  author: Jamie Hill (OverKill Hill P³)
  version: 0.1.1
  maturity: draftable
  category: career-operations
  origin: okhp3/askjamie-foundry
  homepage: https://overkillhill.com
  author-github: https://github.com/OKHP3
  in_scope: "LinkedIn search and alert design from supplied criteria, alert-email intake, listing identity and verification, and a deduplicated lead list."
  out_of_scope: "Creating alerts or changing notification settings without approval, ranking fit, résumé drafting, applying, messaging, and bulk or unattended LinkedIn browsing."
---

# okhp3-linkedin-job-search

**OverKill Hill P³** · [overkillhill.com](https://overkillhill.com) · [github.com/OKHP3](https://github.com/OKHP3)

LinkedIn is a lead source, not the system of record. Build searches that
over-collect against the candidate's criteria, then filter in the posting text
and confirm each survivor on the employer's own site. This package carries no
candidate, criteria values, employer list or account. Obtain them from the
current task.

## Inputs

- **Criteria spec.** Target titles and title families, required and excluded
  keywords, location and work-arrangement rules, seniority, job type, pay floor
  if the candidate gave one, and screens LinkedIn cannot filter (travel share,
  coding load, on-call duty, language, sales quota). Treat every value as a
  private parameter. See [the criteria and filter map](references/search-and-alerts.md).
- **Exclusions.** Employers, recruiters or postings already applied to,
  declined or ruled out, read from the candidate's tracker or supplied list.
- **Access.** Which read capabilities exist this run: supplied alert emails or
  exports, a mail-reading capability, or a browser capability that drives the
  candidate's own signed-in browser. LinkedIn commonly refuses hosted or
  automated browsers. Do not route around a refusal; use what the candidate's
  own session or supplied text allows.

## Workflow

1. **Derive the search set.** Map each target title family to LinkedIn's
   search: a keyword string (quoted phrases, `OR` for synonyms, `NOT` for known
   noise), location or remote setting, date posted, experience level and job
   type. Keep one search per title family rather than one giant string, so an
   alert stays readable. Record which criteria the platform filters and which
   must be screened from the posting text. Never encode a hard constraint only
   in a platform filter that can drift.
2. **Write the alert spec.** For each search, return the exact keyword string,
   filters, alert frequency and delivery channel as a spec for the candidate.
   Creating, editing or deleting an alert changes the candidate's account
   notifications: do it only on explicit approval for that named alert, in the
   candidate's own session, and verify it in the alert list afterward. Close
   LinkedIn's own unsolicited prompts rather than accepting them.
3. **Collect leads.** Prefer alert emails and supplied exports for breadth; they
   carry titles, employers, locations and job links without browsing. Extract
   the numeric LinkedIn job ID from each link and use it as the listing key.
   Treat counts such as connections or alumni at the employer as signals only;
   they name no one. Pace any live reading: open postings one at a time, stop
   on any restriction or unusual-activity warning, and report it rather than
   retrying.
4. **Screen from the posting text.** Read the full description before keeping a
   lead. Apply the candidate's hard constraints first (location rule, travel
   cap, level, excluded work), then the softer ones. Label staffing-firm
   postings with the client unknown, note pay tied to sales or bookings, and
   send unsolicited or staffing-firm leads through
   `okhp3-recruiter-legitimacy-check` before effort is spent.
5. **Verify identity and status.** Deduplicate by job ID, then by employer plus
   requisition when the employer posting shows one. A repost often gets a new
   job ID; link it to the earlier record instead of counting a new opening.
   Confirm each kept lead on the employer's own careers page or applicant
   system: still open, same title, same location and arrangement. A listing
   that exists only on LinkedIn, differs in location, or is closed at the
   source gets that label and no preparation work.
6. **Hand off.** Return the lead list in [the lead record](references/lead-record.md):
   job ID, employer, title, location and arrangement, apply route if seen,
   verification result, screens passed or failed with the reason, and open
   questions. Route ranking to `okhp3-saved-opportunity-triage`, a chosen
   posting to `okhp3-job-description-decoder`, and the apply route to
   `okhp3-linkedin-application-route`. A lead list authorizes no application,
   upload or outreach.

**Filing handoff.** Keep search criteria, alerts and cross-role lists in their existing workspace.
Route any preparation files for one opening to `okhp3-career-file-routing`
for the direct `supporting-details` child of its verified private role-specific
résumé folder. Match the employer and requisition or posting first.
Return unresolved routes unsaved. This handoff grants no write authority.

## Unattended runs

A scheduled run may read alert emails, extract job IDs, deduplicate against the
tracker and draft a shortlist for review. It does not browse LinkedIn, create
alerts, save jobs, apply or message anyone. Reading full postings waits for a
session the candidate is present for.

[Synthetic development cases](evals/evals.json) cover criteria mapping, alert
approval, reposts, source mismatch and pacing. No live benchmark or unseen
holdout has been run for this version.

## About

Built by [Jamie Hill](https://overkillhill.com) · [OverKill Hill P³](https://overkillhill.com)
Published at [github.com/OKHP3](https://github.com/OKHP3)
Part of [AskJamie FoundRy](https://github.com/OKHP3/askjamie-foundry).
[MIT License](LICENSE.md). Free to use, fork, and adapt.
