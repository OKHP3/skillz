# Profile and résumé rules

Neutral owners: `okhp3-career-profile-alignment` for the profile,
`okhp3-role-master-resumes`, `okhp3-resume-quality-gate` and
`okhp3-resume-screen-simulation` for the file. Source IDs refer to
[sources](sources.md).

## Documented

| Fact | Consequence for the agent | Source |
|---|---|---|
| Only one résumé file can be uploaded at a time. A new file replaces the old one and is used for future applications. Applications already sent keep the earlier file. | A swap for one opening changes every later Indeed Apply submission until it is swapped back. Record which file was live for each application. | S4 |
| An uploaded file cannot be edited on Indeed, only replaced. The profile résumé built on Indeed is editable but has one fixed layout. | Keep the master file outside Indeed as the source of truth; edit there and re-upload. | S3, S4 |
| Uploaded files are converted to PDF. Not all formats are accepted. Do not upload scans, photos or graphics. | Use a text-based single-column file and preview the converted PDF before approving. | S3 |
| Profile visibility defaults to "Employers can't find you." When searchable, employers can message the candidate and see city and state, résumé details, qualifications, and when the profile was last edited and visited. The name appears only after the candidate replies. | Visibility is the candidate's decision. Flag that searchable mode exposes recent activity, which can matter to someone searching quietly. | S5, S6 |
| Employers cannot see search history, job alerts or saved jobs. | Saved searches and alerts are private working tools. | S6 |
| On application, employers receive the résumé used, its city and state, the phone number on the résumé (which can differ from the account phone), and an Indeed email alias that forwards to the candidate. | Check contact details inside the résumé file, not only the account settings. | S6 |
| Preferences include up to 10 job titles, minimum base pay, job types, schedule, work setting, relocation, maximum commute time and up to three work areas. A "Not interested" list filters out titles, skills, certifications and languages, and employers do not see it. | Use preferences and "Not interested" to steer matching. Keep them consistent with the search rules in Lane C. | S7 |
| Preferences drive homepage matches and a match overview on results. | Stale or wrong preferences degrade recommendations quietly. | S7 |

## Observed

- A profile kept preferred titles unrelated to the candidate's target, an old
  current title, and a commute limit far tighter than the candidate's location
  rules. None of it showed up in search results directly; it surfaced only when
  the profile was read. Audit preferences, not just the résumé.
- A profile education entry disagreed with the candidate's own records. Treat
  every profile claim as a candidate to verify against the approved record, and
  ask before correcting a credential.
- The minimum pay preference sat above the bottom of several strong-fit pay
  bands. Present the trade-off (fewer, cleaner matches versus wider coverage the
  candidate judges by hand) and let the candidate choose.

## Unverified

- Whether employers see the minimum pay, schedule or relocation preferences.
  Indeed's page does not say. Assume they might and keep them accurate.
- Whether Indeed parses an uploaded file into profile fields. The upload page
  does not say. Read the profile after any upload.
