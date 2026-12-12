# Snagajob board facts

Dated observations for the Snagajob layer. Each fact names its evidence:

| Label | Meaning |
|---|---|
| public page | Read on a public snagajob.com page on the date shown |
| partner docs | Read in Snagajob's public partner documentation on the date shown |
| connector | Observed through a read-only Snagajob search integration on the dates shown |
| unknown | Not verified; confirm on the live screen before relying on it |

Re-check any fact that drives an action. Add corrections as new dated lines;
do not delete the old line until the correction is confirmed.

## Accounts and profile

- **public page, 2026-12-12:** An account is required to apply. The service is
  free to job seekers. Applicants must be US residents.
- **public page, 2026-12-12:** Profile edits are made after sign-in under
  My Account, then My Profile, then Edit or Add, then Save. On mobile web the
  path starts from the menu icon.
- **public page, 2026-12-12:** The FAQ advises completing the profile with
  skills, education and experience to improve matches.
- **public page, 2026-12-12:** The worker page says employers search for
  candidates and can invite them to interview, and that the board's matching
  recommends jobs from the profile. Treat profile content as visible to
  employers.
- **public page, 2026-12-12:** Job types offered in the profile include
  full-time, part-time and shifts.
- **public page, 2026-12-12:** Email notification frequency can be daily,
  weekly, monthly or off. Account deletion is permanent and is requested
  through a support case.
- **unknown:** Accepted résumé file types and size limits, whether more than
  one résumé can be stored, profile visibility controls, and how the profile
  parses an uploaded file.

## Applying

- **public page, 2026-12-12:** The board-native flow is Apply Now, answer any
  additional questions, then Submit Application.
- **public page, 2026-12-12:** Some employers require the applicant to finish
  on the employer's own site after the board submission. The FAQ states an
  unfinished employer step means the applicant will not be considered.
  Unfinished applications can be resumed from My Applications.
- **public page, 2026-12-12:** A submitted application cannot be edited.
- **public page, 2026-12-12:** Snagajob does not share employer contact
  details.
- **partner docs, 2026-12-12:** Easy Apply sends the employer the applicant's
  name, email, phone, postal code (street address only partially), structured
  work history (employer, title, start and end dates), the résumé file itself,
  an optional work-authorization answer, and screening questions with answers.
  Screening question types include select, multiselect, free text, date and
  information blocks, with required and conditional questions.
- **connector, 2026-12-09 to 2026-12-12:** Each result carries an
  `easy_apply_eligible` flag. Few professional or architect-level postings
  were eligible; most route to the employer.

## Search integration

- **connector, 2026-12-09 to 2026-12-12:** The integration exposed two
  read-only tools: a job search and a job detail read. It had no profile,
  résumé, saved-job or apply operations.
- **connector:** Search requires a location. Radius accepts 1 to 50 miles.
  Results are capped at 25 per call. Date filters are today, last 3 days, last
  week and last 30 days. Optional filters include employment type, shift,
  industries and a minimum hourly pay.
- **connector, 2026-12-12:** A five-digit ZIP was resolved to a different city
  than intended, and the response suggested the "City, ST" form. The
  "City, ST" form worked. Check the resolved-location field on every first
  call.
- **connector, 2026-12-12:** Facet breakdowns came back empty for professional
  queries.

## Query behavior

- **connector, 2026-12-09 to 2026-12-12:** Inventory is hourly-first.
  Professional and architect roles are a small share of results.
- **connector:** Short queries of one to three words found the relevant roles.
  Long multi-term queries returned mostly unrelated hourly postings.
- **connector, 2026-12-12:** Keywords also match employer names: a query
  containing "solutions" returned postings from employers with "Solutions" in
  their names. The total count reflected the radius, not relevance.
- **connector:** Remote US roles appeared tagged to a city inside the radius.
  Read the description for the real work arrangement.

## Data quality traps

- **connector, 2026-12-09 to 2026-12-11:** One headline pay band
  ($37.17 to $57.94 per hour) repeated across unrelated employers and titles. Treat
  a band that repeats across three or more unrelated employers as a
  placeholder.
- **connector, 2026-12-12:** A salaried architect posting showed an hourly band
  far below the role's level, with no pay-verified flag. Take pay from the
  description text; use the headline only when the pay-verified flag is set
  and the text agrees.
- **connector, 2026-12-10:** A posting listed in a nearby suburb described a
  job based in another state. Location truth comes from the text.
- **connector, 2026-12-10 and 2026-12-12:** The same requisition reappeared
  under a new board job ID. Dedupe on employer plus the requisition number in
  the description, not on the board ID alone.
- **connector, 2026-12-12:** An expiry field held a far-future placeholder
  date. It does not mean the posting is open; confirm on the live page before
  preparing an application.
- **connector, 2026-12-12:** Contact email addresses inside descriptions came
  through blank.
- **connector:** Apply links carried tracking parameters. Record the canonical
  posting address (the board's jobs path plus the ID) in trackers.
- **connector:** Recurring noise in professional scans: staffing-firm posts
  that hide the client, gig listings for AI-training recordings, roles that
  require a security clearance, licensed building-architect roles that match
  the word "architect", and hands-on engineering roles with architect titles.

## Sources

- https://www.snagajob.com/faq
- https://www.snagajob.com/workers
- https://docs.snagajob.com/easy-apply/adding-support-for-snagajobs-easy-apply
