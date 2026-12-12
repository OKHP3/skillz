# Search criteria file

Keep one private criteria file per candidate. ZipRecruiter does not store it,
and the triage package reads it. Every value below is a placeholder.

```yaml
criteria_version: YYYY-MM-DD
target_titles:            # exact titles first, then common variants
  - <Title A>
  - <Title A variant>
  - <Title B>
skill_phrases:            # one search each
  - <core skill phrase>
locations:
  - place: <city, state or ZIP>
    radius_miles: <n>
work_arrangements: [remote, hybrid, physical]   # only what the candidate accepts
employment_types: [FULL_TIME]
seniority: [SENIOR]       # widest value the platform offers for the level
pay_floor: <private>      # compare with the posted range, not the filter
travel_limit: <private>
relocation: <candidate's rule>
recency_days: 1           # one day is the platform minimum
fit_bar: <points out of 100, from triage>
exclusions:               # employers, industries or terms the candidate rules out
  - <placeholder>
```

## Running it

1. One search per title and skill phrase, per location, with the arrangement,
   type and recency set. Leave the pay filter wide or unset; it only checks
   overlap.
2. Collect results with employer, title as posted, location, posted pay or
   "not posted", estimated pay labeled as an estimate, link as captured and
   capture date.
3. Flag possible duplicates on employer, title, location and pay, and merge
   only when a listing identifier or verified requisition matches. Keep
   unmatched look-alikes as separate, unresolved observations.
4. Hand the list to Saved Opportunity Triage with this file. Only results at or
   above the fit bar go to the candidate, each with its decode.
5. Note the date the file last changed. When the candidate changes a rule,
   change the file first.

## Profile preferences that mirror the file

The profile's preferred locations, remote and relocation flags, experience
level and headline should agree with this file. They shape alerts and the
résumé database, not search results. Change them only with the candidate's yes.
