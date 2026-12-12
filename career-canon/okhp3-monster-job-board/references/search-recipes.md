# Search recipes for Monster

Labels and sources are in [platform facts](platform-facts.md).

## Building a query

1. Start from the decoder's target criteria: exact titles that fit, titles that
   look close but don't, must-have domains, location and pay floor.
2. Quote each title phrase. Join close titles with OR between quoted phrases:
   `"enterprise architect" OR "solutions architect"`. Unquoted broad terms
   return large, noisy result sets.
3. Add one quoted domain phrase only when titles alone drift into the wrong
   field. Test whether it narrows or empties the results before keeping it.
4. Set location to a city or to `remote`, then a distance (5, 10, 30, 50 or 100
   miles). Check the location box first; it can be prefilled from the browser's
   network location.
5. Set Date Posted to match how often the user will review results. A daily
   review fits Last 2 days; a weekly review fits Last week.

A logged-out search URL for testing has this form:

```
https://www.monster.com/jobs/search?q=%22enterprise+architect%22&where=remote&rd=30
```

## What the search can't do

Monster's search has no salary, seniority or employment-type filter (observed),
and contract, temporary and permanent roles appear together. Apply those rules
after the search in `okhp3-saved-opportunity-triage`, and say so in the search
design so the user isn't surprised by a contract role in an alert.

The Quick Apply toggle narrows to postings that apply inside Monster. Use it only
when the user wants low-effort applications; it hides postings that redirect to
employer sites, which are often the better fits.

## Testing a saved-search set before proposing it

Run each query logged out and record, for each: the result count as shown, how
many of the first 20 fit the criteria, the most common wrong-fit pattern, and how
many are staffing-firm reposts of one client role. Drop or tighten any query
where fewer than about a quarter of the first 20 fit. These are working
estimates, not platform facts.

## Proposing the set

Show one table: query, location, distance, date window, expected fit rate and
reason. Ask once for the user's yes to the whole set or to named rows. Create
only the approved rows, signed in to the confirmed account, then read each saved
search back on the site and record what Monster stored, including any field it
changed or dropped. Alert frequency and caps are unverified; record what the site
offers rather than assuming.
