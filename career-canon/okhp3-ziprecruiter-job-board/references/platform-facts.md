# ZipRecruiter platform facts

Each fact carries one evidence label. Re-read the source before relying on a
fact older than the session, and update this file when the platform changes.

| Label | Meaning |
|---|---|
| help center | ZipRecruiter job seeker help article, read on the date shown |
| connector | ZipRecruiter's own MCP connector tool descriptions, read 2026-12-12 |
| observed | Recorded in a test run; conditions noted |
| inferred | Follows from the facts above; not stated by ZipRecruiter |
| untested | Known to exist; behavior not checked |

Help articles live at `support.ziprecruiter.com/candidate/s/`. The site needs
JavaScript; a plain page fetch returns a loading shell, so read it in a browser.

## Résumé

| Fact | Label | Source and date |
|---|---|---|
| One active résumé per account, on the profile and in the résumé database; it is sent on apply. Upload the specific version before applying. | help center | "Can I Add Multiple Resumes to My Account?", dated 2026-12-07, read 2026-12-12 |
| Accepted formats: PDF, DOC, DOCX, ODT, TXT, WPS, DOCM, RTF. PDF recommended. Replace and delete from the profile's résumé section. | help center | "How to upload, replace, or delete the resume on my profile?", dated 2026-11-18, read 2026-12-12 |
| "Once you have applied, Employers will have access to your profile and the most recent resume you have uploaded." | help center | same article |
| "When you hit Apply, your current resume and profile go straight to the employer." Submitted applications can't be updated. | help center | "Can I replace the resume on an application I submitted?", dated 2026-11-13, read 2026-12-12 |
| Uploading replaces the profile résumé. | connector | upload_resume |
| A résumé sent at submit becomes the profile résumé. | connector | submit_application |
| Résumé text is extracted from the first three pages only. | connector | get_resume |
| Files are sent as files, never base64 text. | connector | submit_application |

**Disagreement.** The upload article says employers who received an
application can see the *most recent* résumé; the replace article says the
application cannot be updated. Both can be true if employers see the current
profile alongside the résumé captured at apply time. Until verified, assume an
employer may see whatever résumé is on file later, which is why the restore
step matters. Verification path: ask ZipRecruiter support which résumé an
employer sees on an application after the candidate replaces the profile
résumé.

## Profile

| Fact | Label | Source |
|---|---|---|
| Profile fields: name, email, phone, location, work history, education, skills, licenses, achievements, job preferences, headline, summary, objective, industry, experience level, highest degree, remote and relocation flags, website. | connector | get_profile, update_profile |
| List fields replace the whole list when sent. Read first and resend every entry to keep. | connector | update_profile |
| Writes are atomic: a rejected write returns violations and saves nothing. | connector | update_profile |
| Email cannot change through the connector; name, phone and professional profile link cannot be removed. | connector | update_profile |
| Limits: 15 roles (description 5,000 characters, dates year and month, current role has no end), 10 schools with one degree each, 30 skills of 100 characters, 30 licenses (type badge, certificate, certification or license), 30 achievements of 500, 60 preferred locations, headline 100, summary 15,000, objective 5,000, industry 50. | connector | update_profile |
| Experience level values: intern, entry, mid, senior, director, executive. Highest degree values: GED, associate, undergraduate, graduate. | connector | update_profile |
| The profile may report incomplete preferred locations. | connector | get_profile |
| Profile updates sent with an application are saved to the profile. | connector | submit_application |

## Search and alerts

| Fact | Label | Source |
|---|---|---|
| United States and Canada only; no location searches nationwide with a warning; radius approximates boundaries. | connector | search_jobs |
| Pay filter matches ranges that overlap the one given; maximum 300,000 and above the minimum. | connector | search_jobs |
| Recency filter minimum is one day. | connector | search_jobs |
| Filters: employment type, location type (physical, remote, hybrid), seniority (none, junior, mid, senior), skills. Unsupported filters are listed back. | connector | search_jobs |
| One page per call; larger pages when signed in. | connector | search_jobs |
| A job's link differs between searches; internal listing keys are not for display. | connector | search_jobs |
| No saved-search or alert-setting action exists in the connector. | connector | tool list, 2026-12-12 |
| Precise-title searches returned about 180 to 970 results with zero to two fits in the top five; tighter title, state and seniority filters returned 21 with no fits. | observed | Signed out, five results per page, 2026-12-10 |
| Daily job alert emails are built from a profile of searches, clicks, résumés and applications; improve them by clicking relevant jobs and completing the profile; toggle under profile, Notification Settings, Daily Job Alerts. | help center | "What are Job Alerts?", dated 2025-08-20, read 2026-12-12 |
| Clicking off-target listings while signed in pulls alerts off target. | inferred | from the alerts article |
| Employers search the résumé database by keywords, skills and titles (with related-title expansion), location, experience, education, certifications, licenses and recent activity, and can be alerted to new matching résumés. No candidate visibility control is described there. | help center | ZipRecruiter résumé database product page and its 2024-09-30 blog post, read 2026-12-12 |
| ZipRecruiter shows a compensation estimate on some listings. | untested | article title "What is the ZipRecruiter Compensation Estimate?" seen 2026-12-12, not read |

## Applying

| Fact | Label | Source |
|---|---|---|
| 1-Click Apply means the application is hosted on ZipRecruiter; clicking it while signed in sends the profile and primary résumé. Confirm an Applied mark appears. | help center | "How to Apply for Jobs Using '1 Click Apply'", dated 2026-12-07, read 2026-12-12 |
| 1-Click Apply opens a screen where Continue submits; Apply opens the employer's link in a new window; View Job Details leads to an external Apply. | help center | "What is the Difference Between Apply and 1 Click Apply?", dated 2026-12-07, read 2026-12-12 |
| Starting an application returns required fields, screening questions, the profile sections accepted in place of a résumé, and sometimes a link to continue elsewhere; it does not submit. A returned job token goes on every later call. | connector | create_application |
| Ask every screening question including optional ones; never invent answers. Send work history or education only when the form lists them, or they can be erased. Location needs a ZIP or postal code. | connector | submit_application |
| On submit, the résumé and screening answers go to the employer immediately; ZipRecruiter is a delivery network and does not decide outcomes. | help center | "What happens after I submit my application?", dated 2026-10-29, read 2026-12-12 |
| Applied Jobs lists only applications made through ZipRecruiter; redirects to other sites are not tracked. | help center | "Why is my application not listed in the Applied Jobs tab?", dated 2026-11-05, read 2026-12-12 |
| Some applications include questions under Begin Interview that must be answered to complete them. | help center | topic list, "Application & Resume Help", read 2026-12-12 |
| ZipRecruiter has limited status information and is not a staffing agency. | help center | same topic list |
| Articles exist on deleting a completed application, job availability and an "Am I Qualified?" button. | untested | titles seen 2026-12-12, not read |

**Disagreement.** One 1-Click article says the click sends the application;
the other describes a Continue screen first. Treat the 1-Click button as the
submission either way.
