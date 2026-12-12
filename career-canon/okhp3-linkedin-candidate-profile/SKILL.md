---
name: okhp3-linkedin-candidate-profile
description: >
  Line up a job seeker's LinkedIn profile, master résumés and search criteria so
  that the titles recruiters search for, the profile shows and the résumés
  prove are the same. Use to prepare Open to Work titles and preferences,
  headline, About, skills and Featured changes for a search, or to check that
  master résumés cover every target in the criteria. Returns exact proposed
  changes; edits go to the browser package on approval.
license: MIT
metadata:
  author: Jamie Hill (OverKill Hill P³)
  version: 0.1.0
  maturity: draftable
  category: career-operations
  origin: okhp3/askjamie-foundry
  homepage: https://overkillhill.com
  author-github: https://github.com/OKHP3
  in_scope: "Criteria, profile and master-résumé alignment for a LinkedIn search, Open to Work mapping, and a field-level change list."
  out_of_scope: "Inventing claims, editing the profile without approval, privacy or account settings, résumé rewriting, posting, and outreach."
---

# okhp3-linkedin-candidate-profile

**OverKill Hill P³** · [overkillhill.com](https://overkillhill.com) · [github.com/OKHP3](https://github.com/OKHP3)

Three things have to agree before a LinkedIn search works: the criteria the
candidate searches with, the profile recruiters search against, and the
master résumés that back both. This package compares them and proposes the
smallest set of changes. It holds no candidate data. Obtain the criteria,
the approved career record, the master résumés and a current profile read
from the task.

## Workflow

1. **Load the three sources.** The criteria spec (target title families,
   arrangement, location rule, level), the current master résumé for each
   title family, and the live profile read from the candidate's own session
   or a dated export. LinkedIn sections lazy-load: open each section's own
   view before calling it empty. Record the read time and any section not
   reached.
2. **Check coverage.** For each target title family, confirm a master résumé
   exists and that its headline, summary and top evidence speak to that
   family. A target with no master résumé, or a master résumé for a family no
   longer targeted, is a finding. Route résumé rewrites to
   `okhp3-role-master-resumes` or `okhp3-resume-generator`; this package does
   not rewrite them.
3. **Map Open to Work.** Map target titles to LinkedIn's Open to Work list.
   The list takes only a small number of titles, each from LinkedIn's own
   catalog, so some current role names are missing. Record each target, the
   nearest listed title chosen, and why. Propose locations, arrangements,
   start timing and job types from the criteria. Propose the visibility
   choice (recruiters only or all members) and flag it for the candidate:
   it decides who sees the search, including a current employer's
   recruiters.
4. **Align the searchable fields.** Compare headline, About, current and
   recent Experience titles, Skills and Featured against the target families
   and the master résumés. Propose exact wording that uses the terms
   recruiters search for, drawn only from the approved career record. Keep
   held titles separate from target titles, study separate from degrees, and
   prototypes separate from production work. Note platform limits shown in
   the editor rather than assuming a number.
5. **Check consistency.** Employer names, titles and dates on the profile must
   match the master résumés, allowing intentional omissions the candidate has
   approved. Record each mismatch with its source; route claim disputes to
   `okhp3-career-profile-alignment`.
6. **Return the change list.** Use [the change list](references/change-list.md):
   one row per field with current value, proposed value, source, and the
   decision the candidate owns. Edits, uploads and settings changes go to
   `okhp3-linkedin-browser-ops` only after approval of each named field.
   Photo and banner uploads and privacy or notification settings stay with
   the candidate.

[Platform notes](references/profile-notes.md) record what was observed and
what is general platform behavior. [Synthetic development cases](evals/evals.json)
cover coverage gaps, title mapping, visibility and claim discipline. No live
benchmark or unseen holdout has been run for this version.

## About

Built by [Jamie Hill](https://overkillhill.com) · [OverKill Hill P³](https://overkillhill.com)
Published at [github.com/OKHP3](https://github.com/OKHP3)
Part of [AskJamie FoundRy](https://github.com/OKHP3/askjamie-foundry).
[MIT License](LICENSE.md). Free to use, fork, and adapt.
