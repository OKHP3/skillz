# Search and alerts

Source IDs refer to [sources](sources.md).

## Neutral method (any job board)

No Career Canon skill owns saved searches yet. This method is written to be
lifted into a shared package later.

1. **Constraints first.** Write the candidate's hard constraints before any
   keyword: location and radius, work setting, travel, pay floor (or a decision
   to use none), employment type, and role types to exclude.
2. **Role families.** Group target titles into a few families from the
   candidate's targets and recent applications. Each family gets one search per
   location setting.
3. **Board syntax.** Translate each family into the board's documented syntax
   and filters. Put location, work setting, pay and date in filters, not in the
   keyword string, when the board offers them.
4. **Test before saving.** Run each family, spot-check the top results with
   `okhp3-job-description-decoder`, and drop or narrow families that mostly
   return off-target roles. Record each drop and its reason.
5. **Present for approval.** Show each alert's query, filters, location and
   frequency, plus the pay decision as a choice with its trade-off. Nothing is
   saved until the candidate approves.
6. **Save and read back.** Save in the candidate's session, then read each
   alert back on the board's alert management page: keywords, location, radius,
   frequency and status as shown, including any filter the board did not keep.

## Indeed syntax and alerts

| Fact | Label | Source |
|---|---|---|
| Quotation marks match an exact phrase. | Documented | S1 |
| A dash before a word excludes it. Use no more than two dashes per search, and a dashed term cannot be searched alone. | Documented | S1 |
| `title:` targets job titles; `company:` targets an employer. | Documented | S1 |
| `OR` is not mentioned in the help center. | Documented absence; behavior unverified | S1 |
| Filters include date posted, work setting (remote, hybrid, in-person), pay and job type. A ZIP or postal code in the location field targets a radius. | Documented | S1 |
| Results adjust based on prior searches and job search preferences. | Documented | S1 |
| Alerts are created from a results page, sent by email daily or weekly, may skip a send when nothing new matches, can be paused with a toggle, edited (titles, locations, frequency) and must be deleted one at a time. No maximum count is stated. | Documented | S2 |
| Employers cannot see a candidate's alerts. | Documented | S6 |

## Indeed lessons

- **Observed:** a drafted alert used four excluded terms. Indeed documents a
  limit of two. Keep exclusions to the two that remove the most noise, and move
  the rest into the "Not interested" preference or into review rules.
- **Observed:** the connector cannot run boolean queries, so a family that
  depends on `OR` must be tested on Indeed itself before saving. Keep a
  fallback of plain keywords, one title per search.
- **Observed:** searching the connector with location "remote" returned on-site
  jobs in other cities. Use the work setting filter for remote alerts.
- **Observed:** broad technology keywords (for example a vendor platform name)
  mostly returned low-level contract or unrelated roles. Prefer `title:` scoping
  for senior roles where the live site honors it, and use the decoder to
  confirm before keeping a family.
- **Observed:** a title family for architect roles still surfaced
  hands-on engineering roles. Expect leakage and rely on triage, not keywords,
  for the final cut.
- **Observed, December 2026:** signed out, a `title:` group joined with `OR`
  returned on-target roles, but adding one dashed term returned only postings
  that contained that term. A week later, signed in, quoted phrases, `OR` and
  `title:` all returned no results, while the same words without operators
  returned on-target roles. Indeed documents quotes, dashes and `title:`, and
  `OR` is undocumented. Treat each operator as unverified until it works in
  the session that will save the alert.
- **Observed, December 2026:** plain multi-word keywords match loosely. A
  two-word family returned its real matches first, then unrelated postings
  that shared one word. Expect this noise in alert emails and handle it in
  triage.
- **Observed, December 2026:** the pay filter offered fixed steps (for example
  $130,000+, $145,000+ and $170,000+), not a typed amount. Propose the nearest
  step at or below the floor, or no pay filter, and let the candidate decide
  with the gap stated.
- **Observed, December 2026:** in one session, alerts saved from a filtered
  results page kept their keywords, location and radius but not the pay
  filter. The alert management page and the alert's edit panel showed no pay
  setting.
- **Observed, December 2026:** the results page offers an alert box with the
  account email filled in and a line saying that creating an alert accepts
  Indeed's terms. Each alert is one press. Ask before the first press, naming
  the terms.
- **Observed, December 2026:** an agent-operated cloud browser was held at an
  image check during sign-in and was not let through after answers were
  submitted. Signed-in browsers on one candidate's computers also differed:
  only one showed the account signed in. Confirm the signed-in session before
  planning the save.

## Example (synthetic)

A candidate targets platform architecture roles, remote or within 50 miles of a
metro area, and excludes contract work and heavy on-call duty.

| Family | Keyword string | Filters |
|---|---|---|
| Platform architect | `title:"platform architect" -contract -intern` | Work setting remote; job type full-time; date posted last 7 days |
| Platform architect, metro | same | Location ZIP code with radius; job type full-time |

Two exclusions only. On-call is handled in triage because it is rarely in titles.
If the live site returns nothing for this string, or returns postings that
contain an excluded word, propose `platform architect` with the same filters
and move the exclusions into triage.
