---
family: career-canon
display_name: Career Canon
skill_count: 56
generated_by: okhp3-skill-cataloger v1.7.2
generated_at: 2026-12-26T02:42:27Z
---

# career-canon

**Status: draftable career operations.** One installable home for evidence-grounded career work: building a candidate's career canon, decoding openings, producing and grading résumés, applying, interviewing and deciding. Every package is a draft with analytical review; no live benchmark, unseen holdout or native-host acceptance is claimed.

## Canonical source and mirrors

Most packages here are **exact distribution mirrors**. Their canonical, refined
source is [AskJamie FoundRy: Resume Representative](https://github.com/OKHP3/askjamie-foundry/tree/main/capabilities/resume-representative/skills).
Change those packages there first, then re-mirror and record hashes (see
[the 2026-12-08 sync record](../docs/career-canon-family-sync-2026-12-08.json); later
re-mirrors have their own records, most recently
[the LinkedIn job-search sync](../docs/career-canon-linkedin-sync-2026-12-12.json),
[the Monster job board sync](../docs/career-canon-monster-sync-2026-12-12.json),
[the ZipRecruiter job board sync](../docs/career-canon-ziprecruiter-sync-2026-12-12.json),
[the portal workflow sync](../docs/career-canon-portal-sync-2026-12-14.json),
[the interview follow-up sync](../docs/career-canon-interview-sync-2026-12-17.json),
[the capacity and evidence sync](../docs/career-canon-capacity-sync-2026-12-18.json),
[the preparation filing sync](../docs/career-canon-prep-sync-2026-12-18.json),
[the truth and pairing sync](../docs/career-canon-truth-sync-2026-12-18.json),
[the small-count sync](../docs/career-canon-count-boundaries-sync-2026-12-19.json),
and [the search feedback sync](../docs/career-canon-search-feedback-sync-2026-12-25.json)).
Five packages are canonical in Skillz: `okhp3-professional-headshot`,
`okhp3-caricature-brief`, `okhp3-career-addendum`,
`okhp3-recruiter-legitimacy-check` and `okhp3-network-referral-tracker`.

`okhp3-application-status-reconcile` and `okhp3-application-submission-proof`
were renamed at the source on 2026-12-08 (formerly
`okhp3-application-status-reconciliation` and
`okhp3-application-submission-evidence`) to fit the 36-character package-name
limit.
`okhp3-linkedin-dm-reconcile` stays canonical in `social-posting/`.
The three `okhp3-linkedin-*` career packages (candidate profile, job search,
application route) are LinkedIn adapters over the platform-neutral packages
here; profile editing mechanics stay in `social-posting/okhp3-linkedin-browser-ops`.

## Where preparation files belong

For each opening, use [career file routing](okhp3-career-file-routing/SKILL.md)
before saving. Resolve the candidate's private Role-Specific Résumés home
and the exact employer and requisition or verified posting. Keep final
tailored résumés at the role root. File **all role, application and interview
preparation** in its direct `supporting-details` child. This includes research,
working drafts, screening notes, call sheets, interactive guides, 30-60-90
day plans and compensation calculators in every format.

Reuse the folder. Create missing levels only for an authorized save with
material ready. If identity or access is uncertain, return the work unsaved.
Verify content and parentage before linking files. Preserve shared masters,
cross-role records, native drafts and submitted history in place. Read-only
workflows hand off the destination without writing.

## How the work flows

| Stage | Career Canon packages | Compose with (other families) |
|---|---|---|
| 1. Evidence | `okhp3-career-source-intake`, `okhp3-career-evidence-canon`, `resume-evidence-reconciliation`, `okhp3-lifetime-career-reference`, `okhp3-career-artifact-audit`, `okhp3-career-file-routing`, `okhp3-qualifying-experience-audit` | `context-extraction` to recover career facts from old AI threads; `knowledge-operations/okhp3-evidence-standard`, `okhp3-capture-intake`, `okhp3-record-location-reconciliation`; `notion/okhp3-notion-row-write` for tracker records |
| 2. Opportunity and decoding | `okhp3-posting-verification`, `okhp3-job-description-decoder`, `okhp3-linkedin-job-search`, `okhp3-saved-opportunity-triage`, `okhp3-credential-opportunity-scout`, `okhp3-role-success-discovery` | `process-capture/okhp3-process-intake-and-scope` and `okhp3-stakeholder-and-role-mapping` to treat a posting as a requirements spec and map the hiring team; `software-reclamation/okhp3-reclamation-replacement-spec` for requirement-to-evidence traceability; `knowledge-operations/okhp3-source-backed-research`, `openclaw/okhp3-openclaw-research-packet` and `copilot/okhp3-cowork-research-evidence-log` for company, people and role research |
| 3. Odds | (none yet) | `outcome-modeling/okhp3-outcome-modeling-core`, with `okhp3-outcome-modeling-sales` as the nearest funnel analog |
| 4. Materials | `okhp3-role-master-resumes`, `okhp3-targeted-resume`, `okhp3-resume-generator`, `okhp3-career-addendum`, `okhp3-career-profile-alignment`, `okhp3-linkedin-candidate-profile`, `okhp3-career-portfolio-curation`, `okhp3-professional-headshot`, `okhp3-caricature-brief`, `resume-representative` | `murderbird/okhp3-murderbird-argument-audit` to red-team the narrative; `social-posting/okhp3-linkedin-voice` for profile copy |
| 5. Quality | `okhp3-resume-quality-gate`, `okhp3-resume-corpus-perfection`, `okhp3-resume-screen-simulation` | `universal/okhp3-equilibrium-review` for an independent second read |
| 6. Apply and network | `okhp3-application-capacity`, `okhp3-application-action-gates`, `okhp3-shared-application-files`, `okhp3-linkedin-application-route`, `okhp3-job-application-completion`, `okhp3-application-submission-proof`, `okhp3-application-status-reconcile`, `okhp3-application-inventory-audit`, `okhp3-work-search-evidence`, `okhp3-job-search-workspace-intake`, `okhp3-recruiter-legitimacy-check`, `okhp3-agency-representation-gate`, `okhp3-application-answer-bank`, `okhp3-network-referral-tracker`, `referral-follow-up`, `concept-first-outreach`, `okhp3-indeed-job-board` | `social-posting/okhp3-linkedin-message` and `okhp3-linkedin-dm-reconcile`; `knowledge-operations/okhp3-activity-reconciliation` |
| 7. Interview | `okhp3-job-screening-handoff`, `okhp3-interview-intelligence`, `okhp3-interview-evidence-map`, `okhp3-interview-questions`, `okhp3-interview-cue-cards`, `okhp3-role-to-practice`, `okhp3-interview-follow-up-draft` | `copilot/okhp3-cowork-meeting-closeout` for debrief notes |
| 8. Decide and sustain | `okhp3-offer-decision`, `okhp3-career-ai-resilience`, `okhp3-coaching-engagement` | `copilot/okhp3-cowork-decision-record` |

Load the narrowest package. Cross-family packages are referenced, never copied.

After an interview, use [interview follow-up](okhp3-interview-follow-up-draft/SKILL.md)
for a short note, a next-step inquiry or a [detailed thank-you](okhp3-interview-follow-up-draft/references/detailed-thank-you.md).
Try “Draft my thank-you from these interview notes. Explain what stood out
to me, show one thing I built and how this team could use it. Keep it unsent.”

## Job-board adapters

A job-board adapter carries one board's quirks (search behavior, field
reliability, apply paths) and routes every method step to the stage packages
above. `okhp3-snagajob-job-board`, `okhp3-indeed-job-board`,
`okhp3-monster-job-board` and `okhp3-ziprecruiter-job-board` are exact mirrors
of their AskJamie FoundRy sources.
Snagajob's board calibration probes and Indeed's saved-search and alert method
are board-neutral; other boards follow the `okhp3-<board>-job-board` shape and keep their facts in their
own package.

## Proposed next packages (backlog, not built)

| Candidate | Purpose | Likely home |
|---|---|---|
| `okhp3-employer-research-dossier` | Source-backed company, team, people and role brief stored as reusable files | FoundRy Resume Representative, mirrored here |
| `okhp3-outcome-modeling-job-search` | Calibrated odds of interview and offer per opening, channel weighting (referral, early, cold) and effort allocation | `outcome-modeling/` adapter |

## Privacy

Public packages carry synthetic examples only. A candidate's ledger, canon,
application records, run reports and contact details stay private and outside
this repository.

<!-- FAMILY_SUMMARY_START -->
Evidence-grounded career work: canon, résumés, quality gates, applications and interviews.
<!-- FAMILY_SUMMARY_END -->

## Skills (56)

<!-- FAMILY_INVENTORY_START -->
*56 skills &nbsp;·&nbsp; inventory last updated: **December 26, 2026 at 02:42 UTC***

| Skill | Description | Version |
|---|---|---|
| [concept-first-outreach](concept-first-outreach/SKILL.md) | Plan and draft a concept-first approach to a decision maker at a target organization, leading wit... | 1.0.1 |
| [okhp3-agency-representation-gate](okhp3-agency-representation-gate/SKILL.md) | Decide whether a staffing agency, contract firm or third-party recruiter may represent a candidat... | 0.1.1 |
| [okhp3-application-action-gates](okhp3-application-action-gates/SKILL.md) | Check and apply role-specific approvals on live job application forms. Use when asked to fill, up... | 1.1.1 |
| [okhp3-application-answer-bank](okhp3-application-answer-bank/SKILL.md) | Keep a private bank of the candidate's own answers to recurring application and profile questions... | 0.2.1 |
| [okhp3-application-capacity](okhp3-application-capacity/SKILL.md) | Decide which saved job application can advance when an employer limits concurrent applications. U... | 0.1.0 |
| [okhp3-application-inventory-audit](okhp3-application-inventory-audit/SKILL.md) | Audit a candidate's submitted applications across an employer or defined group. Use for “anything... | 1.0.0 |
| [okhp3-application-status-reconcile](okhp3-application-status-reconcile/SKILL.md) | Reconcile job application status across candidate portals, recruiter email, job trackers, and app... | 1.8.0 |
| [okhp3-application-submission-proof](okhp3-application-submission-proof/SKILL.md) | Verify the final selected résumé and exact requisition for a specific job application attempt. Ch... | 1.2.0 |
| [okhp3-career-addendum](okhp3-career-addendum/SKILL.md) | Write a role-specific career addendum: a one-page, cover-letter-style document that expands what ... | 1.0.1 |
| [okhp3-career-ai-resilience](okhp3-career-ai-resilience/SKILL.md) | Evaluate career resilience and earning-capacity scenarios under AI-driven task change. Use when c... | 0.2.0 |
| [okhp3-career-artifact-audit](okhp3-career-artifact-audit/SKILL.md) | Audit career files, role folders and tracker links across local and cloud storage. Use for legacy... | 1.0.0 |
| [okhp3-career-evidence-canon](okhp3-career-evidence-canon/SKILL.md) | Build or update a private career claim ledger across employment, education, and credential record... | 1.1.0 |
| [okhp3-career-file-routing](okhp3-career-file-routing/SKILL.md) | Verify where to file career documents and reuse the correct opening folder. Use for career filing... | 1.1.0 |
| [okhp3-career-portfolio-curation](okhp3-career-portfolio-curation/SKILL.md) | Draft an individual career portfolio case study from authorized project evidence and review a sep... | 1.0.1 |
| [okhp3-career-profile-alignment](okhp3-career-profile-alignment/SKILL.md) | Audit career claims across professional profiles, bios, portfolio pages and credential listings a... | 1.0.0 |
| [okhp3-career-source-intake](okhp3-career-source-intake/SKILL.md) | Plan a private career workspace and inventory LinkedIn archives, old résumés, employment, educati... | 1.0.1 |
| [okhp3-caricature-brief](okhp3-caricature-brief/SKILL.md) | Write a privacy-safe image brief for a friendly professional caricature, such as a LinkedIn profi... | 0.1.0 |
| [okhp3-coaching-engagement](okhp3-coaching-engagement/SKILL.md) | Set up or refresh a private career-coaching engagement brief from provider correspondence, intake... | 0.2.0 |
| [okhp3-credential-opportunity-scout](okhp3-credential-opportunity-scout/SKILL.md) | Find and evaluate learning, badges, certification exams, and free or discounted exam offers again... | 0.6.0 |
| [okhp3-indeed-job-board](okhp3-indeed-job-board/SKILL.md) | Run a candidate's job search on Indeed (profile and preferences, résumé file, saved searches and ... | 0.1.1 |
| [okhp3-interview-cue-cards](okhp3-interview-cue-cards/SKILL.md) | Coach interview answers and turn a candidate's real experience, assessment responses, and role re... | 0.1.1 |
| [okhp3-interview-evidence-map](okhp3-interview-evidence-map/SKILL.md) | Map a specific interview role to a person's supplied career evidence and choose defensible storie... | 1.0.1 |
| [okhp3-interview-follow-up-draft](okhp3-interview-follow-up-draft/SKILL.md) | Draft an interview thank-you connecting a takeaway, evidence of past work and value to the team. ... | 1.2.0 |
| [okhp3-interview-intelligence](okhp3-interview-intelligence/SKILL.md) | Prepare an evidence-grounded interview briefing from recruiter guidance, a job posting, candidate... | 0.1.1 |
| [okhp3-interview-questions](okhp3-interview-questions/SKILL.md) | Draft candid interview questions that test role fit without loading the premise. Use to reframe a... | 1.0.1 |
| [okhp3-job-application-completion](okhp3-job-application-completion/SKILL.md) | Complete or resume job applications from approved career evidence, tailored materials and saved p... | 0.4.1 |
| [okhp3-job-description-decoder](okhp3-job-description-decoder/SKILL.md) | Reverse-engineer one job posting into a reusable decode file: exact title and level, must-have ve... | 0.2.0 |
| [okhp3-job-screening-handoff](okhp3-job-screening-handoff/SKILL.md) | Triage job screening invitations and reminders into a candidate-owned handoff. Use for recruiter ... | 1.1.1 |
| [okhp3-job-search-workspace-intake](okhp3-job-search-workspace-intake/SKILL.md) | Map an existing job search workspace during setup, recovery, or handoff. Identify the application... | 1.0.1 |
| [okhp3-lifetime-career-reference](okhp3-lifetime-career-reference/SKILL.md) | Compile a private lifetime career reference or super master from an existing career claim ledger.... | 0.2.0 |
| [okhp3-linkedin-application-route](okhp3-linkedin-application-route/SKILL.md) | Classify a LinkedIn job's apply route and run the LinkedIn-specific part of an approved applicati... | 0.1.1 |
| [okhp3-linkedin-candidate-profile](okhp3-linkedin-candidate-profile/SKILL.md) | Line up a job seeker's LinkedIn profile, master résumés and search criteria so that the titles re... | 0.1.0 |
| [okhp3-linkedin-job-search](okhp3-linkedin-job-search/SKILL.md) | Search LinkedIn for new jobs, check Premium match details and screen openings for a candidate's r... | 0.2.0 |
| [okhp3-monster-job-board](okhp3-monster-job-board/SKILL.md) | Run a candidate's job search on Monster (monster.com) with the platform's own rules in view: prof... | 0.1.1 |
| [okhp3-network-referral-tracker](okhp3-network-referral-tracker/SKILL.md) | Track people who offered a referral, reference, introduction, comment, or call during a job searc... | 1.0.1 |
| [okhp3-offer-decision](okhp3-offer-decision/SKILL.md) | Compare job offers and prepare negotiation priorities using salary, benefits, flexibility, role f... | 1.0.1 |
| [okhp3-posting-verification](okhp3-posting-verification/SKILL.md) | Verify one job opening at the employer's own source before tailoring a résumé, asking for a refer... | 0.1.1 |
| [okhp3-professional-headshot](okhp3-professional-headshot/SKILL.md) | Create or refine a realistic professional headshot from supplied or explicitly authorized recent ... | 0.1.0 |
| [okhp3-qualifying-experience-audit](okhp3-qualifying-experience-audit/SKILL.md) | Audit whether documented experience meets a job's minimum years or a requirement that combines a ... | 1.0.1 |
| [okhp3-recruiter-legitimacy-check](okhp3-recruiter-legitimacy-check/SKILL.md) | Vet unsolicited recruiter or job-offer outreach for scam, mail-merge, and bait-and-switch signals... | 1.1.1 |
| [okhp3-resume-corpus-perfection](okhp3-resume-corpus-perfection/SKILL.md) | Upgrade every role-specific résumé in a folder to its best honest version by writing a -PFCT sibl... | 0.2.3 |
| [okhp3-resume-generator](okhp3-resume-generator/SKILL.md) | Write or revise one interview-focused résumé for one opening from a job posting and the candidate... | 0.1.4 |
| [okhp3-resume-quality-gate](okhp3-resume-quality-gate/SKILL.md) | Grade one résumé or a whole folder of role-specific résumés against the candidate's fact ledger, ... | 0.3.0 |
| [okhp3-resume-screen-simulation](okhp3-resume-screen-simulation/SKILL.md) | Simulate how an employer's AI ranking layer might read one tailored résumé against one posting: p... | 0.1.1 |
| [okhp3-role-master-resumes](okhp3-role-master-resumes/SKILL.md) | Create reusable role-family master resumes from an existing career evidence library. Use for seve... | 0.3.2 |
| [okhp3-role-success-discovery](okhp3-role-success-discovery/SKILL.md) | Prepare hiring-manager questions about role expectations, authority, AI tools, compute, budgets, ... | 1.0.1 |
| [okhp3-role-to-practice](okhp3-role-to-practice/SKILL.md) | Turn job requirements and a candidate's actual experience into a role-fit, credential-gap, and ha... | 1.0.1 |
| [okhp3-saved-opportunity-triage](okhp3-saved-opportunity-triage/SKILL.md) | Review and rank saved job openings, update authorized private tracker notes, and group opportunit... | 1.2.1 |
| [okhp3-shared-application-files](okhp3-shared-application-files/SKILL.md) | Assess how a shared résumé, profile default, copied cover letter or full attachment library affec... | 0.1.0 |
| [okhp3-snagajob-job-board](okhp3-snagajob-job-board/SKILL.md) | Run a candidate's job search on Snagajob, an hourly-first US job board: profile setup, résumé fit... | 0.1.1 |
| [okhp3-targeted-resume](okhp3-targeted-resume/SKILL.md) | Tailor a resume to a specific role using traceable candidate evidence. Use when mapping job requi... | 1.3.0 |
| [okhp3-work-search-evidence](okhp3-work-search-evidence/SKILL.md) | Build an evidence-backed work-search activity log from actual dated actions. Use for unemployment... | 1.0.0 |
| [okhp3-ziprecruiter-job-board](okhp3-ziprecruiter-job-board/SKILL.md) | Work a candidate's ZipRecruiter account in four lanes: profile, résumé, search and apply. Encodes... | 0.1.1 |
| [referral-follow-up](referral-follow-up/SKILL.md) | Prepare and track a job-referral or introduction follow-up across one or more exact roles. Use wh... | 0.1.1 |
| [resume-evidence-reconciliation](resume-evidence-reconciliation/SKILL.md) | Audit a specific resume against career masters and historical or role-specific versions. Use to r... | 1.1.0 |
| [resume-representative](resume-representative/SKILL.md) | Draft and review evidence-grounded resumes, cover letters, and career narratives. Use for role-sp... | 0.1.1-candidate.4 |
<!-- FAMILY_INVENTORY_END -->
