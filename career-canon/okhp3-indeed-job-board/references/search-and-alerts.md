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
6. **Save and read back.** Save in the candidate's session and confirm each
   alert appears in the board's alert management page.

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
  one-title-per-search fallback.
- **Observed:** searching the connector with location "remote" returned on-site
  jobs in other cities. Use the work setting filter for remote alerts.
- **Observed:** broad technology keywords (for example a vendor platform name)
  mostly returned low-level contract or unrelated roles. Prefer `title:` scoping
  for senior roles, and use the decoder to confirm before keeping a family.
- **Observed:** a title family for architect roles still surfaced
  hands-on engineering roles. Expect leakage and rely on triage, not keywords,
  for the final cut.

## Example (synthetic)

A candidate targets platform architecture roles, remote or within 50 miles of a
metro area, and excludes contract work and heavy on-call duty.

| Family | Keyword string | Filters |
|---|---|---|
| Platform architect | `title:"platform architect" -contract -intern` | Work setting remote; job type full-time; date posted last 7 days |
| Platform architect, metro | same | Location ZIP code with radius; job type full-time |

Two exclusions only. On-call is handled in triage because it is rarely in titles.
