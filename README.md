# Skillz Forge

[![Deploy Skillz Forge to GitHub Pages](https://github.com/OKHP3/skillz/actions/workflows/deploy-pages.yml/badge.svg)](https://github.com/OKHP3/skillz/actions/workflows/deploy-pages.yml)
[![Publish health check](https://github.com/OKHP3/skillz/actions/workflows/publish-health-check.yml/badge.svg)](https://github.com/OKHP3/skillz/actions/workflows/publish-health-check.yml)

> 🚧 **Under construction. On purpose.**
> Skillz is built in public. Custom GPTs, mega-prompts and meta-prompts are being
> converted into portable Agent Skills, plugins and connectors, one commit at a time.
> Families mature at different speeds. Check each skill's maturity before relying on it.

Skillz Forge is a catalog and review platform for the Skillz ecosystem. It
verifies that skill catalog data, accessibility affordances, and release
gates stay trustworthy as the root distribution families and the wider Skillz
project evolve.

[Skillz Shield](https://github.com/OKHP3/skillz-shield) is the Forge's security
companion. It screens committed skill packages with Cisco Skill Scanner and
NVIDIA SkillSpector while application-only changes skip scanner setup and execution.
See [the security integration](docs/SKILL-SECURITY-INFRASTRUCTURE.md) for scope,
automatic vendor updates, and report limitations.

## Install the Mermaid skills

BPMN-style process diagrams as Mermaid text, so they read and diff in Markdown.
`okhp3-mermaid-core`, `okhp3-mermaid-bpmn` and `okhp3-mermaid-publish` are marked
**usable**. They are not yet validated.

```bash
npx skills add OKHP3/skillz --skill okhp3-mermaid-core --skill okhp3-mermaid-bpmn --skill okhp3-mermaid-publish
```

In Claude Code, the whole Mermaid family installs as one plugin:

```text
/plugin marketplace add OKHP3/skillz
/plugin install okhp3-mermaid@okhp3-skillz
```

An invented process from the [BPMN process examples](mermaid/okhp3-mermaid-bpmn/references/process-examples/README.md):

```mermaid
---
title: Employee onboarding
---
flowchart LR
  subgraph hr ["Human resources"]
    s1(("Offer accepted")) --> t1("Create the employee file")
    t1 -.-> ds1[("Employee records")]
    t1 --> g1{"+"}
    c1[["Calls: Check references (HR-007)"]]
    c1 --> g2{"+"}
    g2 --> t5("Hold the first-day meeting")
    t5 --> e1(("Employee started")):::endEvent
  end
  subgraph it ["IT"]
    t2("Service: create accounts") --> t3("Prepare the laptop")
  end
  subgraph lead ["Team lead"]
    t4("Plan the first week")
  end
  g1 --> c1
  g1 --> t2
  g1 --> t4
  t3 --> g2
  t4 --> g2
  classDef endEvent stroke-width:4px
```

## Artifacts in this monorepo

| Artifact | Directory | Purpose |
|---|---|---|
| Skillz Forge | `artifacts/forge` | Public-facing catalog browser and review surface for skills. |
| Skillz Forge Review Desk | `artifacts/forge-review-desk` | Standalone review workspace for auditing skill submissions. |
| API Server | `artifacts/api-server` | Shared backend API used by the Forge artifacts. |
| Canvas / Mockup Sandbox | `artifacts/mockup-sandbox` | Component preview sandbox for design iteration. |

## Validation & release gates

Reusable validators live under `.agents/skills/` and are wired into
`.github/workflows/release-validation.yml` on pushes and pull requests:

- `catalog-integrity` — rebuilds and checks catalog truth/provenance without credentials.
- `production-build-verification` — builds the standalone Forge artifact and confirms its static output exists.
- `publishing-trigger-check` — verifies GitHub Pages publishing stays family-agnostic and fails closed.
- `static-route-validation` — checks Forge route declarations and hash-anchor targets.
- `validation-smoke` — exercises validator failure boundaries with dependency-free fixtures, including CI report-contract checks.
- `publish-health-check` — confirms the live GitHub Pages site matches the last successful deploy, on a schedule and after every deploy.

See `.agents/skills/README.md` for the project-local support catalog and
`.agents/skills/VALIDATION.md` for how to run each validator locally.

## Publishing status

`.github/workflows/deploy-pages.yml` builds and publishes Skillz Forge to
GitHub Pages on pushes to `main` that touch its watched paths.
`.github/workflows/publish-health-check.yml` independently re-checks, every
30 minutes and right after each deploy run, that the live site is actually
reachable and matches the commit the last successful deploy run built -- a
failure opens a tracking issue labeled `publish-health` (auto-closed once
healthy again) so a silent publish failure doesn't go unnoticed between
pushes. If the `PUBLISH_HEALTH_WEBHOOK_URL` repository secret is configured,
the workflow also sends one Slack/Discord-compatible notification when an
incident opens and one when it recovers; repeated checks do not spam the
webhook. Scheduled failures must persist across three consecutive checks
before opening an incident, while a failed deploy run alerts immediately.
Without the secret, issue tracking continues normally.

## Development

This is a pnpm workspace. Each artifact runs as its own workflow/service; see
`.replit`/`artifact.toml` for the managed dev commands, or run an artifact
directly, e.g.:

```bash
pnpm --filter @workspace/forge run dev
```

## Distribution families

<!-- FAMILIES_TABLE_START -->
<!-- Generated | Families: 28 (24 active) -->

*28 families &nbsp;·&nbsp; 24 active*

| Family | Skills | What it covers |
|---|---|---|
| [`abrahamic/`](abrahamic/FAMILY.md) | 4 | A family of 4 skills. Find thematically parallel passages across Judaism, Christianity,... |
| [`agent-foundry/`](agent-foundry/FAMILY.md) | 5 | The agent-foundry family covers the creation, readiness assessment, and portability pla... |
| [`artifacts/`](artifacts/) | — placeholder | A family of 0 skills. No skills cataloged yet. |
| [`askjamie/`](askjamie/FAMILY.md) | 4 | One of the three OKHP3 sub-brands. AskJamie is the calm, architected AI helpdesk and in... |
| [`brand-styles/`](brand-styles/) | — placeholder | A family of 0 skills. No skills cataloged yet. |
| [`career-canon/`](career-canon/FAMILY.md) | 56 | Evidence-grounded career work: canon, résumés, quality gates, applications and interviews. |
| [`community/`](community/FAMILY.md) | 97 | A family of 97 community-originated skills spanning codebase discovery, architecture, m... |
| [`context-extraction/`](context-extraction/FAMILY.md) | 12 | The context-extraction family is the mining, extraction, and refinement layer for sourc... |
| [`copilot/`](copilot/FAMILY.md) | 42 | Host-oriented Agent Skills for GitHub Copilot, Copilot Cowork, SharePoint Copilot, Copi... |
| [`dispatch-desk/`](dispatch-desk/FAMILY.md) | 5 | Five skills that let several AI assistants, local agents and people share one personal ... |
| [`glee-fully/`](glee-fully/FAMILY.md) | 7 | Conversion target for the Glee-fully custom GPT catalog (~42 GPTs from the `Glee-fullyT... |
| [`knowledge-operations/`](knowledge-operations/FAMILY.md) | 14 | Portable lifecycle skills for capturing, classifying, researching, reconciling, validat... |
| [`language-mediation/`](language-mediation/FAMILY.md) | 5 | Language Mediation governs controlled transformations across human languages, regional ... |
| [`lib/`](lib/) | — placeholder | A family of 0 skills. No skills cataloged yet. |
| [`lifetrkr/`](lifetrkr/FAMILY.md) | 2 | A family of 2 skills. Calculate moon phase, astrological season, and Mercury retrograde... |
| [`mermaid/`](mermaid/FAMILY.md) | 10 | Ten skills. One foundation, four domain skills, one publish layer, one update skill, on... |
| [`murderbird/`](murderbird/FAMILY.md) | 3 | Editorial red-team and thesis-building skills for the MurderBird agent: find what doesn... |
| [`notion/`](notion/FAMILY.md) | 12 | This family covers Notion-centered knowledge operations for OKHP3. |
| [`openclaw/`](openclaw/FAMILY.md) | 8 | Host-oriented Agent Skills for OpenClaw-branded runtimes (Larry on Mac Studio, Glee-ful... |
| [`outcome-modeling/`](outcome-modeling/FAMILY.md) | 5 | A family of 5 skills. OverKill Hill P³ NFL fantasy picks. Use when selecting NFL fantas... |
| [`process-capture/`](process-capture/FAMILY.md) | 21 | The family includes `okhp3-recurring-task-capture` as its meta-layer. |
| [`red-teaming/`](red-teaming/FAMILY.md) | 24 | A family of 24 skills. Forecast adoption of emerging agentic attack patterns from dated... |
| [`refolddec/`](refolddec/FAMILY.md) | 1 | Agent Skills for ReFolDec operations — recursive folding, unfolding, and refolding acro... |
| [`replit/`](replit/FAMILY.md) | 9 | Agent Skills for building, presenting, deploying, and maintaining projects on the Repli... |
| [`scripts/`](scripts/) | — placeholder | A family of 0 skills. No skills cataloged yet. |
| [`social-posting/`](social-posting/FAMILY.md) | 42 | Platform-specific drafts for LinkedIn, Facebook, X/Twitter, Discord, YouTube, Ko-fi, In... |
| [`software-reclamation/`](software-reclamation/FAMILY.md) | 15 | Family crest: The Reclamation Crest, Remastered |
| [`universal/`](universal/FAMILY.md) | 31 | Cross-project skills for repository maintenance, evidence-led review, integrations, and... |
<!-- FAMILIES_TABLE_END -->

<!-- SKILLS_CATALOG_START -->
<!-- ⚠️ DO NOT EDIT THIS SECTION MANUALLY — regenerated by scripts/gen-skills-readme.py -->
<!-- Generated | Skills: 434 | Categories: 24 | Mode: library | Surface: distribution -->

***434** skills across **24** categories*

### abrahamic (4 skills)

| Skill | Description | Version |
|---|---|---|
| [okhp3-cross-tradition-compare](abrahamic/okhp3-cross-tradition-compare/SKILL.md) | Compare shared themes across Judaism, Christianity, and Islam using 20 seeded passage sets, neutr... | 1.2.0 |
| [okhp3-tradition-observance-calendar](abrahamic/okhp3-tradition-observance-calendar/SKILL.md) | Fetch, compute, and format religious observance calendars for the three in-scope Abrahamic tradit... | 1.2.1 |
| [okhp3-tradition-reference](abrahamic/okhp3-tradition-reference/SKILL.md) | Reference ARE scope, canon, denominations, translations, Pew US shares, and free API providers fo... | 1.2.0 |
| [okhp3-verse-lookup](abrahamic/okhp3-verse-lookup/SKILL.md) | Fetch or integrate scripture passages from Judaism, Christianity, or Islam through the ARE free a... | 1.2.0 |

### agent-foundry (5 skills)

| Skill | Description | Version |
|---|---|---|
| [okhp3-custom-gpt-builder](agent-foundry/okhp3-custom-gpt-builder/SKILL.md) | Build, audit, and improve OpenAI Custom GPTs with production-grade methodology. Use this skill wh... | 1.3.0 |
| [okhp3-custom-gpt-readiness](agent-foundry/okhp3-custom-gpt-readiness/SKILL.md) | Assess an incomplete or newly proposed Custom GPT concept for build readiness. Use when a user ha... | 1.2.0 |
| [okhp3-gpt-behavior-baseline](agent-foundry/okhp3-gpt-behavior-baseline/SKILL.md) | Capture a Custom GPT's live configuration and run a scored behavior baseline (on-topic, off-topic... | 1.0.0 |
| [okhp3-gpt-skill-conversion-plan](agent-foundry/okhp3-gpt-skill-conversion-plan/SKILL.md) | Plan conversion of an existing Custom GPT into a portable Agent Skill. Use when a GPT already has... | 1.3.0 |
| [prompt-capture-spec](agent-foundry/prompt-capture-spec/SKILL.md) | Save an AI prompt or prompt chain as an exact copy plus a spec, rebuild the original from that sp... | 1.0.0 |

### askjamie (4 skills)

| Skill | Description | Version |
|---|---|---|
| [okhp3-askjamie-brand](askjamie/okhp3-askjamie-brand/SKILL.md) | OverKill Hill P³ AskJamie SPA styling. Use when a user wants an AskJamie application, documentati... | 1.1.0 |
| [okhp3-askjamie-email-draft](askjamie/okhp3-askjamie-email-draft/SKILL.md) | Draft an email or direct message the owner will send as themselves, using the AskJamie lens metho... | 0.1.0 |
| [okhp3-askjamie-gpt-builder](askjamie/okhp3-askjamie-gpt-builder/SKILL.md) | Build, audit, and improve AskJamie Custom GPTs as calm, architected AI helpdesk experiences. Use ... | 1.0.0 |
| [okhp3-askjamie-gpt-readiness](askjamie/okhp3-askjamie-gpt-readiness/SKILL.md) | Assess an incomplete or newly proposed AskJamie lens or Custom GPT for build readiness. Use when ... | 1.0.0 |

### career-canon (56 skills)

| Skill | Description | Version |
|---|---|---|
| [concept-first-outreach](career-canon/concept-first-outreach/SKILL.md) | Plan and draft a concept-first approach to a decision maker at a target organization, leading wit... | 1.0.2 |
| [okhp3-agency-representation-gate](career-canon/okhp3-agency-representation-gate/SKILL.md) | Decide whether a staffing agency, contract firm or third-party recruiter may represent a candidat... | 0.1.1 |
| [okhp3-application-action-gates](career-canon/okhp3-application-action-gates/SKILL.md) | Check and apply role-specific approvals on live job application forms. Use when asked to fill, up... | 1.1.1 |
| [okhp3-application-answer-bank](career-canon/okhp3-application-answer-bank/SKILL.md) | Keep a private bank of the candidate's own answers to recurring application and profile questions... | 0.2.1 |
| [okhp3-application-capacity](career-canon/okhp3-application-capacity/SKILL.md) | Decide which saved job application can advance when an employer limits concurrent applications. U... | 0.1.0 |
| [okhp3-application-inventory-audit](career-canon/okhp3-application-inventory-audit/SKILL.md) | Audit a candidate's submitted applications across an employer or defined group. Use for “anything... | 1.0.0 |
| [okhp3-application-status-reconcile](career-canon/okhp3-application-status-reconcile/SKILL.md) | Reconcile job application status across candidate portals, recruiter email, job trackers, and app... | 1.8.0 |
| [okhp3-application-submission-proof](career-canon/okhp3-application-submission-proof/SKILL.md) | Verify the final selected résumé and exact requisition for a specific job application attempt. Ch... | 1.2.0 |
| [okhp3-career-addendum](career-canon/okhp3-career-addendum/SKILL.md) | Write a role-specific career addendum: a one-page, cover-letter-style document that expands what ... | 1.0.1 |
| [okhp3-career-ai-resilience](career-canon/okhp3-career-ai-resilience/SKILL.md) | Evaluate career resilience and earning-capacity scenarios under AI-driven task change. Use when c... | 0.2.0 |
| [okhp3-career-artifact-audit](career-canon/okhp3-career-artifact-audit/SKILL.md) | Audit career files, role folders and tracker links across local and cloud storage. Use for legacy... | 1.0.0 |
| [okhp3-career-evidence-canon](career-canon/okhp3-career-evidence-canon/SKILL.md) | Build or update a private career claim ledger across employment, education, and credential record... | 1.1.0 |
| [okhp3-career-file-routing](career-canon/okhp3-career-file-routing/SKILL.md) | Verify where to file career documents and reuse the correct opening folder. Use for career filing... | 1.1.0 |
| [okhp3-career-portfolio-curation](career-canon/okhp3-career-portfolio-curation/SKILL.md) | Draft an individual career portfolio case study from authorized project evidence and review a sep... | 1.0.1 |
| [okhp3-career-profile-alignment](career-canon/okhp3-career-profile-alignment/SKILL.md) | Audit career claims across professional profiles, bios, portfolio pages and credential listings a... | 1.0.0 |
| [okhp3-career-source-intake](career-canon/okhp3-career-source-intake/SKILL.md) | Plan a private career workspace and inventory LinkedIn archives, old résumés, employment, educati... | 1.0.1 |
| [okhp3-caricature-brief](career-canon/okhp3-caricature-brief/SKILL.md) | Write a privacy-safe image brief for a friendly professional caricature, such as a LinkedIn profi... | 0.1.0 |
| [okhp3-coaching-engagement](career-canon/okhp3-coaching-engagement/SKILL.md) | Set up or refresh a private career-coaching engagement brief from provider correspondence, intake... | 0.2.0 |
| [okhp3-credential-opportunity-scout](career-canon/okhp3-credential-opportunity-scout/SKILL.md) | Find and evaluate learning, badges, certification exams, and free or discounted exam offers again... | 0.6.0 |
| [okhp3-indeed-job-board](career-canon/okhp3-indeed-job-board/SKILL.md) | Run a candidate's job search on Indeed (profile and preferences, résumé file, saved searches and ... | 0.2.0 |
| [okhp3-interview-cue-cards](career-canon/okhp3-interview-cue-cards/SKILL.md) | Coach interview answers and turn a candidate's real experience, assessment responses, and role re... | 0.1.1 |
| [okhp3-interview-evidence-map](career-canon/okhp3-interview-evidence-map/SKILL.md) | Map a specific interview role to a person's supplied career evidence and choose defensible storie... | 1.0.1 |
| [okhp3-interview-follow-up-draft](career-canon/okhp3-interview-follow-up-draft/SKILL.md) | Draft an interview thank-you connecting a takeaway, evidence of past work and value to the team. ... | 1.2.0 |
| [okhp3-interview-intelligence](career-canon/okhp3-interview-intelligence/SKILL.md) | Prepare an evidence-grounded interview briefing from recruiter guidance, a job posting, candidate... | 0.1.1 |
| [okhp3-interview-questions](career-canon/okhp3-interview-questions/SKILL.md) | Draft candid interview questions that test role fit without loading the premise. Use to reframe a... | 1.0.1 |
| [okhp3-job-application-completion](career-canon/okhp3-job-application-completion/SKILL.md) | Complete or resume job applications from approved career evidence, tailored materials and saved p... | 0.4.1 |
| [okhp3-job-description-decoder](career-canon/okhp3-job-description-decoder/SKILL.md) | Reverse-engineer one job posting into a reusable decode file: exact title and level, must-have ve... | 0.2.0 |
| [okhp3-job-screening-handoff](career-canon/okhp3-job-screening-handoff/SKILL.md) | Triage job screening invitations and reminders into a candidate-owned handoff. Use for recruiter ... | 1.1.1 |
| [okhp3-job-search-workspace-intake](career-canon/okhp3-job-search-workspace-intake/SKILL.md) | Map an existing job search workspace during setup, recovery, or handoff. Identify the application... | 1.0.1 |
| [okhp3-lifetime-career-reference](career-canon/okhp3-lifetime-career-reference/SKILL.md) | Compile a private lifetime career reference or super master from an existing career claim ledger.... | 0.2.0 |
| [okhp3-linkedin-application-route](career-canon/okhp3-linkedin-application-route/SKILL.md) | Classify a LinkedIn job's apply route and run the LinkedIn-specific part of an approved applicati... | 0.1.1 |
| [okhp3-linkedin-candidate-profile](career-canon/okhp3-linkedin-candidate-profile/SKILL.md) | Line up a job seeker's LinkedIn profile, master résumés and search criteria so that the titles re... | 0.1.0 |
| [okhp3-linkedin-job-search](career-canon/okhp3-linkedin-job-search/SKILL.md) | Search LinkedIn for new jobs, check Premium match details and screen openings for a candidate's r... | 0.2.0 |
| [okhp3-monster-job-board](career-canon/okhp3-monster-job-board/SKILL.md) | Run a candidate's job search on Monster (monster.com) with the platform's own rules in view: prof... | 0.1.1 |
| [okhp3-network-referral-tracker](career-canon/okhp3-network-referral-tracker/SKILL.md) | Track people who offered a referral, reference, introduction, comment, or call during a job searc... | 1.0.1 |
| [okhp3-offer-decision](career-canon/okhp3-offer-decision/SKILL.md) | Compare job offers and prepare negotiation priorities using salary, benefits, flexibility, role f... | 1.0.1 |
| [okhp3-posting-verification](career-canon/okhp3-posting-verification/SKILL.md) | Verify one job opening at the employer's own source before tailoring a résumé, asking for a refer... | 0.1.1 |
| [okhp3-professional-headshot](career-canon/okhp3-professional-headshot/SKILL.md) | Create or refine a realistic professional headshot from supplied or explicitly authorized recent ... | 0.1.0 |
| [okhp3-qualifying-experience-audit](career-canon/okhp3-qualifying-experience-audit/SKILL.md) | Audit whether documented experience meets a job's minimum years or a requirement that combines a ... | 1.0.1 |
| [okhp3-recruiter-legitimacy-check](career-canon/okhp3-recruiter-legitimacy-check/SKILL.md) | Vet unsolicited recruiter or job-offer outreach for scam, mail-merge, and bait-and-switch signals... | 1.1.1 |
| [okhp3-resume-corpus-perfection](career-canon/okhp3-resume-corpus-perfection/SKILL.md) | Upgrade every role-specific résumé in a folder to its best honest version by writing a -PFCT sibl... | 0.2.3 |
| [okhp3-resume-generator](career-canon/okhp3-resume-generator/SKILL.md) | Write or revise one interview-focused résumé for one opening from a job posting and the candidate... | 0.1.4 |
| [okhp3-resume-quality-gate](career-canon/okhp3-resume-quality-gate/SKILL.md) | Grade one résumé or a whole folder of role-specific résumés against the candidate's fact ledger, ... | 0.3.0 |
| [okhp3-resume-screen-simulation](career-canon/okhp3-resume-screen-simulation/SKILL.md) | Simulate how an employer's AI ranking layer might read one tailored résumé against one posting: p... | 0.1.1 |
| [okhp3-role-master-resumes](career-canon/okhp3-role-master-resumes/SKILL.md) | Create reusable role-family master resumes from an existing career evidence library. Use for seve... | 0.3.2 |
| [okhp3-role-success-discovery](career-canon/okhp3-role-success-discovery/SKILL.md) | Prepare hiring-manager questions about role expectations, authority, AI tools, compute, budgets, ... | 1.0.1 |
| [okhp3-role-to-practice](career-canon/okhp3-role-to-practice/SKILL.md) | Turn job requirements and a candidate's actual experience into a role-fit, credential-gap, and ha... | 1.0.1 |
| [okhp3-saved-opportunity-triage](career-canon/okhp3-saved-opportunity-triage/SKILL.md) | Review and rank saved job openings, update authorized private tracker notes, and group opportunit... | 1.2.1 |
| [okhp3-shared-application-files](career-canon/okhp3-shared-application-files/SKILL.md) | Assess how a shared résumé, profile default, copied cover letter or full attachment library affec... | 0.1.0 |
| [okhp3-snagajob-job-board](career-canon/okhp3-snagajob-job-board/SKILL.md) | Run a candidate's job search on Snagajob, an hourly-first US job board: profile setup, résumé fit... | 0.1.1 |
| [okhp3-targeted-resume](career-canon/okhp3-targeted-resume/SKILL.md) | Tailor a resume to a specific role using traceable candidate evidence. Use when mapping job requi... | 1.3.0 |
| [okhp3-work-search-evidence](career-canon/okhp3-work-search-evidence/SKILL.md) | Build an evidence-backed work-search activity log from actual dated actions. Use for unemployment... | 1.0.0 |
| [okhp3-ziprecruiter-job-board](career-canon/okhp3-ziprecruiter-job-board/SKILL.md) | Work a candidate's ZipRecruiter account in four lanes: profile, résumé, search and apply. Encodes... | 0.1.1 |
| [referral-follow-up](career-canon/referral-follow-up/SKILL.md) | Prepare and track a job-referral or introduction follow-up across one or more exact roles. Use wh... | 0.1.1 |
| [resume-evidence-reconciliation](career-canon/resume-evidence-reconciliation/SKILL.md) | Audit a specific resume against career masters and historical or role-specific versions. Use to r... | 1.1.0 |
| [resume-representative](career-canon/resume-representative/SKILL.md) | Draft and review evidence-grounded resumes, cover letters, and career narratives. Use for role-sp... | 0.1.1-candidate.5 |

### community (97 skills)

| Skill | Description | Version |
|---|---|---|
| [acquire-codebase-knowledge](community/acquire-codebase-knowledge/SKILL.md) | Use this skill when the user explicitly asks to map, document, or onboard into an existing codeba... | 1.3 |
| [agent-governance](community/agent-governance/SKILL.md) | Patterns and techniques for adding governance, safety, and trust controls to AI agent systems. Us... | — |
| [agent-owasp-compliance](community/agent-owasp-compliance/SKILL.md) | Check any AI agent codebase against the OWASP Agentic Security Initiative (ASI) Top 10 risks. Use... | — |
| [agent-supply-chain](community/agent-supply-chain/SKILL.md) | Verify supply chain integrity for AI agent plugins, tools, and dependencies. Use this skill when:... | — |
| [ai-social-media-content](community/ai-social-media-content/SKILL.md) | Create AI-powered social media content for TikTok, Instagram, YouTube, Twitter/X. Generate: image... | — |
| [api-design](community/api-design/SKILL.md) | Designs an interface other people will depend on — REST endpoints, RPC methods, library functions... | — |
| [api-documentation](community/api-documentation/SKILL.md) | Documents an interface others will call — endpoints, SDK methods, CLI commands, and their paramet... | — |
| [appinsights-instrumentation](community/appinsights-instrumentation/SKILL.md) | Instrument a webapp to send useful telemetry data to Azure App Insights | — |
| [architecture-blueprint-generator](community/architecture-blueprint-generator/SKILL.md) | Comprehensive project architecture blueprint generator that analyzes codebases to create detailed... | — |
| [architecture-decision-records](community/architecture-decision-records/SKILL.md) | Write and maintain Architecture Decision Records (ADRs) following best practices for technical de... | — |
| [audit-integrity](community/audit-integrity/SKILL.md) | Shared audit integrity framework for all AppSec agents — enforces output quality, intellectual ho... | 1.0 |
| [auth-design](community/auth-design/SKILL.md) | Designs how a system knows who someone is and what they may do — login, sessions, tokens, roles, ... | — |
| [brand-guidelines](community/brand-guidelines/SKILL.md) | Applies Anthropic's official brand colors and typography to any sort of artifact that may benefit... | — |
| [breakdown-test](community/breakdown-test/SKILL.md) | Test Planning and Quality Assurance prompt that generates comprehensive test strategies, task bre... | — |
| [browser-testing](community/browser-testing/SKILL.md) | Explores and tests web applications, prepares forms for review, and writes or debugs end-to-end b... | 1.0.0 |
| [build-evidence-map](community/build-evidence-map/SKILL.md) | Build an auditable evidence map for a contested technical choice, research synthesis, proposal re... | — |
| [c4-codebase-architecture](community/c4-codebase-architecture/SKILL.md) | Helps an agent inspect a repository and produce C4 architecture documentation. Use this when reve... | — |
| [code-analysis](community/code-analysis/SKILL.md) | Builds an understanding of a whole codebase or subsystem — what it does, how it is structured, wh... | — |
| [code-exemplars-blueprint-generator](community/code-exemplars-blueprint-generator/SKILL.md) | Technology-agnostic prompt generator that creates customizable AI prompts for scanning codebases ... | — |
| [code-linting](community/code-linting/SKILL.md) | Sets up, fixes, or tunes linting and formatting for a project in any language — Python, JavaScrip... | — |
| [code-review](community/code-review/SKILL.md) | Reviews a change — a diff, a PR, a branch, or uncommitted work — for correctness, risk, and maint... | — |
| [code-tour](community/code-tour/SKILL.md) | Use this skill to create CodeTour .tour files — persona-targeted, step-by-step walkthroughs that ... | — |
| [codebase-architecture](community/codebase-architecture/SKILL.md) | Designs, deepens, and hardens TypeScript codebase architecture in three modes: folder structures,... | — |
| [codebase-discovery](community/codebase-discovery/SKILL.md) | Extract domain, architecture, business rules, workflows and a business glossary from an existing ... | — |
| [codebase-memory-mcp](community/codebase-memory-mcp/SKILL.md) | Use when exploring unfamiliar code, mapping architecture, finding symbols or relationships, traci... | — |
| [containerize-aspnet-framework](community/containerize-aspnet-framework/SKILL.md) | Containerize an ASP.NET .NET Framework project by creating Dockerfile and .dockerfile files custo... | — |
| [containerize-aspnetcore](community/containerize-aspnetcore/SKILL.md) | Containerize an ASP.NET Core project by creating Dockerfile and .dockerfile files customized for ... | — |
| [context-map](community/context-map/SKILL.md) | Generate a map of all files relevant to a task before making changes | — |
| [copilot-instructions-blueprint](community/copilot-instructions-blueprint/SKILL.md) | Technology-agnostic blueprint generator for creating comprehensive copilot-instructions.md files ... | — |
| [create-tldr-page](community/create-tldr-page/SKILL.md) | Create a tldr page from documentation URLs and command examples, requiring both URL and command n... | — |
| [csharp-docs](community/csharp-docs/SKILL.md) | Ensure that C# types are documented with XML comments and follow best practices for documentation. | — |
| [csharp-mstest](community/csharp-mstest/SKILL.md) | Get best practices for MSTest 3.x/4.x unit testing, including modern assertion APIs and data-driv... | — |
| [csharp-nunit](community/csharp-nunit/SKILL.md) | Get best practices for NUnit unit testing, including data-driven tests | — |
| [csharp-xunit](community/csharp-xunit/SKILL.md) | Get best practices for XUnit unit testing, including data-driven tests | — |
| [custom-instructions-from-codebase](community/custom-instructions-from-codebase/SKILL.md) | Migration and code evolution instructions generator for GitHub Copilot. Analyzes differences betw... | — |
| [data-breach-blast-radius](community/data-breach-blast-radius/SKILL.md) | Pre-breach impact analysis: inventories sensitive data (PII, PHI, PCI-DSS, credentials), traces d... | — |
| [data-migration-best-practices](community/data-migration-best-practices/SKILL.md) | Operational data migration guidance. Use when moving or transforming persisted data between schem... | — |
| [ddd-best-practices](community/ddd-best-practices/SKILL.md) | Domain-Driven Design guidance for modeling complex domains. Use when designing Bounded Contexts o... | 1.0.0 |
| [dependency-audit](community/dependency-audit/SKILL.md) | Assesses what a project depends on — known vulnerabilities, licence obligations, abandoned packag... | — |
| [deployment-strategies](community/deployment-strategies/SKILL.md) | Gets a change into production safely — blue-green, canary, rolling, feature flags, and the rollba... | — |
| [devops-rollout-plan](community/devops-rollout-plan/SKILL.md) | Generate comprehensive rollout plans with preflight checks, step-by-step deployment, verification... | — |
| [diagramming](community/diagramming/SKILL.md) | Draws architecture and flow diagrams as code — Mermaid, C4, sequence, ER, and state diagrams that... | — |
| [doc-and-modernize](community/doc-and-modernize/SKILL.md) | Two related workflows for a locally-cloned codebase, in one skill. Documentation mode produces a ... | — |
| [documentation-writer](community/documentation-writer/SKILL.md) | Diátaxis Documentation Expert. An expert technical writer specializing in creating high-quality s... | — |
| [dotnet-best-practices](community/dotnet-best-practices/SKILL.md) | Ensure .NET/C# code meets best practices for the solution/project. | — |
| [dotnet-design-pattern-review](community/dotnet-design-pattern-review/SKILL.md) | Review the C#/.NET code for design pattern implementation and suggest improvements. | — |
| [dotnet-upgrade](community/dotnet-upgrade/SKILL.md) | Ready-to-use prompts for comprehensive .NET framework upgrade analysis and execution | — |
| [ef-core](community/ef-core/SKILL.md) | Get best practices for Entity Framework Core | — |
| [efcore-d2-db-diagram](community/efcore-d2-db-diagram/SKILL.md) | Generate D2 database diagrams from Entity Framework Core models. USE FOR: EF Core database diagra... | — |
| [find-skills](community/find-skills/SKILL.md) | Helps agents discover, evaluate, and recommend installable agent skills when a task may be better... | — |
| [folder-structure-blueprint-generator](community/folder-structure-blueprint-generator/SKILL.md) | Comprehensive technology-agnostic prompt for analyzing and documenting project folder structures.... | — |
| [frontend-design](community/frontend-design/SKILL.md) | Create distinctive, production-grade frontend interfaces with high design quality. Use this skill... | — |
| [incident-postmortem](community/incident-postmortem/SKILL.md) | Use when an outage, production incident, or significant service degradation has occurred and the ... | — |
| [integration-testing](community/integration-testing/SKILL.md) | Tests that components work together — service against real database, API against real dependencie... | — |
| [load-testing](community/load-testing/SKILL.md) | Measures how a system behaves under load and finds where it breaks — throughput ceilings, latency... | — |
| [log-analysis](community/log-analysis/SKILL.md) | Extracts an answer from logs, traces, or metrics — finding the relevant lines in volume, correlat... | — |
| [lsp-architecture](community/lsp-architecture/SKILL.md) | Generate a structural architecture overview of a codebase: languages, package map, entry points, ... | — |
| [lsp-dead-code](community/lsp-dead-code/SKILL.md) | Enumerate exported symbols in a file and surface those with zero references across the workspace.... | — |
| [lsp-docs](community/lsp-docs/SKILL.md) | Three-tier documentation lookup for any symbol — hover → offline toolchain doc → source definitio... | — |
| [lsp-refactor](community/lsp-refactor/SKILL.md) | End-to-end safe refactor workflow — blast-radius analysis, speculative preview, apply to disk, ve... | — |
| [lsp-test-correlation](community/lsp-test-correlation/SKILL.md) | Find and run the tests that cover a source file. Use after editing a file to discover exactly whi... | — |
| [markdown-docs](community/markdown-docs/SKILL.md) | Writes or restructures project documentation in Markdown — READMEs, guides, references, runbooks,... | — |
| [mcp-builder](community/mcp-builder/SKILL.md) | Guide for creating high-quality MCP (Model Context Protocol) servers that enable LLMs to interact... | — |
| [mermaid-diagrams](community/mermaid-diagrams/SKILL.md) | Comprehensive guide for creating software diagrams using Mermaid syntax. Use when users need to c... | — |
| [multi-stage-dockerfile](community/multi-stage-dockerfile/SKILL.md) | Create optimized multi-stage Dockerfiles for any language or framework | — |
| [nuget-manager](community/nuget-manager/SKILL.md) | Manage NuGet packages in .NET projects/solutions. Use this skill when adding, removing, or updati... | — |
| [oo-component-documentation](community/oo-component-documentation/SKILL.md) | Create or update standardized object-oriented component documentation using a shared template plu... | — |
| [openapi-to-application-code](community/openapi-to-application-code/SKILL.md) | Generate a complete, production-ready application from an OpenAPI specification | — |
| [premium-frontend-ui](community/premium-frontend-ui/SKILL.md) | A comprehensive guide for GitHub Copilot to craft immersive, high-performance web experiences wit... | — |
| [refactor-plan](community/refactor-plan/SKILL.md) | Create a concrete plan before starting a multi-file refactor. Use when the user asks to plan, seq... | — |
| [refactoring-best-practices](community/refactoring-best-practices/SKILL.md) | Safe refactoring guidance for legacy and existing codebases. Use when improving design without ch... | 1.1.0 |
| [rest-api-best-practices](community/rest-api-best-practices/SKILL.md) | REST API design guidance. Use when designing or reviewing REST endpoints, choosing HTTP methods a... | 1.0.0 |
| [scoutqa-test](community/scoutqa-test/SKILL.md) | This skill should be used when the user asks to "test this website", "run exploratory testing", "... | — |
| [secret-scanning](community/secret-scanning/SKILL.md) | Guide for configuring and managing GitHub secret scanning, push protection, custom patterns, and ... | — |
| [secrets-management](community/secrets-management/SKILL.md) | Handles credentials safely through their whole life — where they live, how code gets them, how th... | — |
| [security-analysis](community/security-analysis/SKILL.md) | Reviews code or a change for exploitable vulnerabilities — injection, auth and access-control gap... | — |
| [security-review](community/security-review/SKILL.md) | AI-powered codebase security scanner that reasons about code like a security researcher — tracing... | — |
| [skill-creator](community/skill-creator/SKILL.md) | Create new skills, modify and improve existing skills, and measure skill performance. Use when us... | — |
| [software-architecture-analysis](community/software-architecture-analysis/SKILL.md) | Use this skill to reverse-engineer an existing software system, map its | — |
| [specification-authoring](community/specification-authoring/SKILL.md) | Create or update a structured solution specification with explicit requirements, interfaces, acce... | 1.0.0 |
| [sql-code-review](community/sql-code-review/SKILL.md) | Universal SQL code review assistant that performs comprehensive security, maintainability, and co... | — |
| [sql-optimization](community/sql-optimization/SKILL.md) | Universal SQL performance optimization assistant for comprehensive query tuning, indexing strateg... | — |
| [sql-server-table-reconciliation](community/sql-server-table-reconciliation/SKILL.md) | Use when: comparing SQL Server tables across instances, data migration validation, ETL verificati... | — |
| [tdd-best-practices](community/tdd-best-practices/SKILL.md) | Test-Driven Development guidance. Use when writing tests before implementation, applying Red-Gree... | 1.0.0 |
| [technology-stack-blueprint-generator](community/technology-stack-blueprint-generator/SKILL.md) | Comprehensive technology stack blueprint generator that analyzes codebases to create detailed arc... | — |
| [theme-factory](community/theme-factory/SKILL.md) | Toolkit for styling artifacts with a theme. These artifacts can be slides, docs, reportings, HTML... | — |
| [threat-model-analyst](community/threat-model-analyst/SKILL.md) | Full STRIDE-A threat model analysis and incremental update skill for repositories and systems. Su... | — |
| [threat-modeling](community/threat-modeling/SKILL.md) | Works out what could go wrong in a system's design before it is built — who would attack it, how,... | — |
| [tm7-threat-model](community/tm7-threat-model/SKILL.md) | Creates valid Microsoft Threat Modeling Tool (.tm7) files compatible with the Microsoft Threat Mo... | — |
| [unit-testing](community/unit-testing/SKILL.md) | Writes unit tests for code that already exists — choosing what deserves a test, what the cases ar... | — |
| [vercel-react-best-practices](community/vercel-react-best-practices/SKILL.md) | React and Next.js performance optimization guidelines from Vercel Engineering. This skill should ... | 1.0.0 |
| [vercel-react-native-skills](community/vercel-react-native-skills/SKILL.md) | React Native and Expo best practices for building performant mobile apps. Use when building React... | 1.0.0 |
| [web-artifacts-builder](community/web-artifacts-builder/SKILL.md) | Suite of tools for creating elaborate, multi-component claude.ai HTML artifacts using modern fron... | — |
| [web-design-guidelines](community/web-design-guidelines/SKILL.md) | Review UI code for Web Interface Guidelines compliance. Use when asked to "review my UI", "check ... | 1.0.0 |
| [web-design-reviewer](community/web-design-reviewer/SKILL.md) | This skill enables visual inspection of websites running locally or remotely to identify and fix ... | — |
| [workflow-analysis-blueprint](community/workflow-analysis-blueprint/SKILL.md) | Comprehensive technology-agnostic prompt generator for documenting end-to-end application workflo... | — |
| [write-coding-standards-from-file](community/write-coding-standards-from-file/SKILL.md) | Write a coding standards document for a project using the coding styles from the file(s) and/or f... | — |

### context-extraction (12 skills)

| Skill | Description | Version |
|---|---|---|
| [okhp3-chatgpt-project-migration](context-extraction/okhp3-chatgpt-project-migration/SKILL.md) | OverKill Hill P³ ChatGPT project migration. Use when migrating, preserving, extracting, inventory... | 1.1.0 |
| [okhp3-context-transfer](context-extraction/okhp3-context-transfer/SKILL.md) | Receive or prepare a staged conversation-context transfer and verify the destination read-back. U... | 0.1.0 |
| [okhp3-human-ideation-distillation](context-extraction/okhp3-human-ideation-distillation/SKILL.md) | Run an ideation session where only the human's turns count as source, with a truth gate on every ... | 0.1.0 |
| [okhp3-session-handoff](context-extraction/okhp3-session-handoff/SKILL.md) | Create a durable session handoff or exact-thread closeout receipt. Use when work pauses, crosses ... | 0.3.0 |
| [okhp3-thread-context-extraction](context-extraction/okhp3-thread-context-extraction/SKILL.md) | Extract pasted or uploaded AI chat threads into standalone, actionable Markdown. Use when the use... | 2.1.0 |
| [okhp3-thread-extract-chatgpt](context-extraction/okhp3-thread-extract-chatgpt/SKILL.md) | Extract manually supplied ChatGPT conversations into standalone, actionable Markdown. Use when th... | 2.1.0 |
| [okhp3-thread-extract-claude](context-extraction/okhp3-thread-extract-claude/SKILL.md) | Extract manually supplied Claude conversations into standalone, actionable Markdown. Use when the... | 2.1.0 |
| [okhp3-thread-extract-copilot-m365](context-extraction/okhp3-thread-extract-copilot-m365/SKILL.md) | Extract manually supplied Microsoft Copilot and Microsoft 365 Copilot chats into standalone, acti... | 2.0.0 |
| [okhp3-thread-extract-gemini](context-extraction/okhp3-thread-extract-gemini/SKILL.md) | Extract manually supplied Google Gemini conversations into standalone, actionable Markdown. Use w... | 2.0.0 |
| [okhp3-thread-extract-grok](context-extraction/okhp3-thread-extract-grok/SKILL.md) | Extract manually supplied xAI Grok conversations into standalone, actionable Markdown. Use when t... | 2.0.0 |
| [okhp3-thread-extract-mistral-vibe](context-extraction/okhp3-thread-extract-mistral-vibe/SKILL.md) | Extract manually supplied Mistral Vibe or former Le Chat conversations into standalone, actionabl... | 2.0.0 |
| [okhp3-thread-extract-perplexity](context-extraction/okhp3-thread-extract-perplexity/SKILL.md) | Extract manually supplied Perplexity conversations into standalone, actionable Markdown. Use when... | 2.0.0 |

### copilot (42 skills)

| Skill | Description | Version |
|---|---|---|
| [okhp3-copilot-studio-skill-foundry](copilot/okhp3-copilot-studio-skill-foundry/SKILL.md) | Design, author, evaluate, and package a reusable Microsoft Copilot Studio agent skill. Use when a... | 1.2.0 |
| [okhp3-cowork-commitment-tracker](copilot/okhp3-cowork-commitment-tracker/SKILL.md) | Find and reconcile the user's commitments across an agreed set of email and meeting sources. Use ... | 1.1.0 |
| [okhp3-cowork-daily-execution-brief](copilot/okhp3-cowork-daily-execution-brief/SKILL.md) | Build a realistic personal execution brief from an agreed day's priorities, calendar, and commitm... | 1.1.0 |
| [okhp3-cowork-decision-record](copilot/okhp3-cowork-decision-record/SKILL.md) | Draft a durable decision record from an agreed discussion or source set. Use when capturing a dec... | 1.1.0 |
| [okhp3-cowork-document-critique](copilot/okhp3-cowork-document-critique/SKILL.md) | Critique a draft against an explicit audience, purpose, quality bar, and risk checklist. Use when... | 1.1.0 |
| [okhp3-cowork-file-triage-planner](copilot/okhp3-cowork-file-triage-planner/SKILL.md) | Propose a safe folder, naming, and retention cleanup plan for selected files. Use when reviewing ... | 1.1.0 |
| [okhp3-cowork-inbox-triage](copilot/okhp3-cowork-inbox-triage/SKILL.md) | Triage a Microsoft 365 inbox into a prioritized, reviewable work queue. Use when organizing email... | 1.1.0 |
| [okhp3-cowork-meeting-closeout](copilot/okhp3-cowork-meeting-closeout/SKILL.md) | Turn an agreed meeting record into a reviewable decision and action closeout. Use when capturing ... | 1.1.0 |
| [okhp3-cowork-meeting-prep](copilot/okhp3-cowork-meeting-prep/SKILL.md) | Prepare a concise meeting brief from an agreed calendar event and relevant Microsoft 365 context.... | 1.1.0 |
| [okhp3-cowork-project-context-pack](copilot/okhp3-cowork-project-context-pack/SKILL.md) | Create a current, source-linked project context pack from selected Microsoft 365 material. Use wh... | 1.1.0 |
| [okhp3-cowork-research-evidence-log](copilot/okhp3-cowork-research-evidence-log/SKILL.md) | Build a source-linked research evidence log with confirmed, inferred, and unknown claims. Use whe... | 1.1.0 |
| [okhp3-cowork-skill-foundry](copilot/okhp3-cowork-skill-foundry/SKILL.md) | Design, author, evaluate, and package a task-focused Microsoft Copilot Cowork skill. Use when con... | 1.2.0 |
| [okhp3-cowork-stakeholder-update](copilot/okhp3-cowork-stakeholder-update/SKILL.md) | Draft a source-grounded stakeholder update for review from an agreed project, time window, and au... | 1.1.0 |
| [okhp3-cowork-weekly-review](copilot/okhp3-cowork-weekly-review/SKILL.md) | Create a personal weekly review from an agreed Microsoft 365 work window. Use when summarizing co... | 1.1.0 |
| [okhp3-github-skill-foundry](copilot/okhp3-github-skill-foundry/SKILL.md) | Design, author, evaluate, and install-plan a task-focused GitHub Copilot Agent Skill. Use when cr... | 1.2.0 |
| [okhp3-sharepoint-content-auditor](copilot/okhp3-sharepoint-content-auditor/SKILL.md) | OverKill Hill P³ SharePoint List build screenshot auditor. Use when reviewing screenshots of Shar... | 1.1.0 |
| [okhp3-sharepoint-library-accessibility-review](copilot/okhp3-sharepoint-library-accessibility-review/SKILL.md) | Review selected SharePoint library documents for supplied accessibility and structure checks, the... | 1.1.0 |
| [okhp3-sharepoint-library-article-curator](copilot/okhp3-sharepoint-library-article-curator/SKILL.md) | Curate selected SharePoint document-library articles into a reviewable collection with titles, su... | 1.1.0 |
| [okhp3-sharepoint-library-canonical-source-finder](copilot/okhp3-sharepoint-library-canonical-source-finder/SKILL.md) | Find likely canonical SharePoint library documents among selected related files and report stale ... | 1.1.0 |
| [okhp3-sharepoint-library-contract-extractor](copilot/okhp3-sharepoint-library-contract-extractor/SKILL.md) | Extract specified obligation, renewal, notice, owner, counterparty, and risk fields from selected... | 1.1.0 |
| [okhp3-sharepoint-library-document-quality-gate](copilot/okhp3-sharepoint-library-document-quality-gate/SKILL.md) | Check selected SharePoint library documents against supplied minimum quality rules for naming, se... | 1.1.0 |
| [okhp3-sharepoint-library-handover-packager](copilot/okhp3-sharepoint-library-handover-packager/SKILL.md) | Prepare a reviewable handover inventory from selected SharePoint library files, with coverage gap... | 1.1.0 |
| [okhp3-sharepoint-library-intake-classifier](copilot/okhp3-sharepoint-library-intake-classifier/SKILL.md) | Classify selected SharePoint library files against an approved taxonomy and return confidence, ex... | 1.1.0 |
| [okhp3-sharepoint-library-metadata-review](copilot/okhp3-sharepoint-library-metadata-review/SKILL.md) | Review SharePoint document-library metadata for completeness, controlled-value conformance, and i... | 1.1.0 |
| [okhp3-sharepoint-library-policy-citations](copilot/okhp3-sharepoint-library-policy-citations/SKILL.md) | Answer a policy question from accessible SharePoint library documents with traceable citations, c... | 1.1.0 |
| [okhp3-sharepoint-library-publish-checkout-hygiene](copilot/okhp3-sharepoint-library-publish-checkout-hygiene/SKILL.md) | Review a SharePoint library for unpublished, stale, or checked-out files and return a remediation... | 1.1.0 |
| [okhp3-sharepoint-library-records-readiness-review](copilot/okhp3-sharepoint-library-records-readiness-review/SKILL.md) | Review selected SharePoint library files against supplied records-readiness criteria and return a... | 1.1.0 |
| [okhp3-sharepoint-library-taxonomy-drift-report](copilot/okhp3-sharepoint-library-taxonomy-drift-report/SKILL.md) | Compare a SharePoint library's accessible tags, folders, and views with a supplied information ar... | 1.1.0 |
| [okhp3-sharepoint-list-data-quality-review](copilot/okhp3-sharepoint-list-data-quality-review/SKILL.md) | Review a SharePoint List for missing required values, duplicate candidates, invalid controlled va... | 1.1.0 |
| [okhp3-sharepoint-list-decision-log-curator](copilot/okhp3-sharepoint-list-decision-log-curator/SKILL.md) | Turn supplied decisions, approvals, and notes into reviewable SharePoint List decision records wi... | 1.1.0 |
| [okhp3-sharepoint-list-duplicate-record-review](copilot/okhp3-sharepoint-list-duplicate-record-review/SKILL.md) | Identify and explain likely duplicate SharePoint List records using supplied matching rules. Use ... | 1.1.0 |
| [okhp3-sharepoint-list-intake-normalizer](copilot/okhp3-sharepoint-list-intake-normalizer/SKILL.md) | Normalize SharePoint List intake items into a reviewable, schema-aligned draft. Use when new list... | 1.1.0 |
| [okhp3-sharepoint-list-knowledge-gap-log](copilot/okhp3-sharepoint-list-knowledge-gap-log/SKILL.md) | Turn unresolved questions and missing-content signals into a reviewable SharePoint List knowledge... | 1.1.0 |
| [okhp3-sharepoint-list-meeting-actions](copilot/okhp3-sharepoint-list-meeting-actions/SKILL.md) | Turn supplied meeting notes into a reviewable SharePoint List action draft. Use when decisions, o... | 1.1.0 |
| [okhp3-sharepoint-list-portfolio-health-brief](copilot/okhp3-sharepoint-list-portfolio-health-brief/SKILL.md) | Create a cited portfolio-health brief from supplied SharePoint List fields and owner-approved hea... | 1.1.0 |
| [okhp3-sharepoint-list-request-triage](copilot/okhp3-sharepoint-list-request-triage/SKILL.md) | Triage SharePoint List requests into a transparent review queue using supplied routing rules. Use... | 1.1.0 |
| [okhp3-sharepoint-list-risk-issue-review](copilot/okhp3-sharepoint-list-risk-issue-review/SKILL.md) | Review a SharePoint List of risks or issues into a ranked, evidence-led exception view. Use when ... | 1.1.0 |
| [okhp3-sharepoint-list-schema-design](copilot/okhp3-sharepoint-list-schema-design/SKILL.md) | OverKill Hill P³ SharePoint List database architecture reviewer. Use when designing, reviewing, o... | 1.1.0 |
| [okhp3-sharepoint-list-schema-view-review](copilot/okhp3-sharepoint-list-schema-view-review/SKILL.md) | Review a SharePoint List schema, views, indexes, and visible configuration against supplied desig... | 1.1.0 |
| [okhp3-sharepoint-list-sla-breach-watchlist](copilot/okhp3-sharepoint-list-sla-breach-watchlist/SKILL.md) | Produce a SharePoint List SLA exception watchlist from supplied status, due-date, and service-tar... | 1.1.0 |
| [okhp3-sharepoint-list-vendor-obligation-review](copilot/okhp3-sharepoint-list-vendor-obligation-review/SKILL.md) | Review a SharePoint List of vendors or obligations for supplied expiry, ownership, and compliance... | 1.1.0 |
| [okhp3-sharepoint-skill-foundry](copilot/okhp3-sharepoint-skill-foundry/SKILL.md) | Design, author, evaluate, and deploy-plan a personal or site Copilot in SharePoint skill. Use whe... | 1.2.0 |

### dispatch-desk (5 skills)

| Skill | Description | Version |
|---|---|---|
| [dispatch-capture](dispatch-desk/dispatch-capture/SKILL.md) | Capture a task, idea or unfinished thread into a personal task hub as one row with a goal, done-w... | 0.1.2 |
| [dispatch-claim](dispatch-desk/dispatch-claim/SKILL.md) | Claim and work an assigned task from a personal task hub, then report progress, blockers and evid... | 0.1.3 |
| [dispatch-handoff](dispatch-desk/dispatch-handoff/SKILL.md) | Hand a task off between AI platforms, local agents or people through a personal task hub: checkpo... | 0.1.3 |
| [dispatch-review](dispatch-desk/dispatch-review/SKILL.md) | Review a personal task hub for unfinished, stale, waiting and ready-to-close work, check routing ... | 0.1.2 |
| [dispatch-route](dispatch-desk/dispatch-route/SKILL.md) | Route a captured task to an executor by category, capability tier and access, local or free first... | 0.1.3 |

### glee-fully (7 skills)

| Skill | Description | Version |
|---|---|---|
| [glee-fully-repo-standardizer](glee-fully/glee-fully-repo-standardizer/SKILL.md) | Scaffold and standardize any Glee-fully child repository (Toolbox, Tool, or Tool-ette tier). When... | 1.1.0 |
| [okhp3-glee-fully-brand](glee-fully/okhp3-glee-fully-brand/SKILL.md) | OverKill Hill P³ Glee-fully SPA styling. Use when a user wants a Glee-fully application, document... | 1.1.0 |
| [okhp3-glee-fully-foundry](glee-fully/okhp3-glee-fully-foundry/SKILL.md) | Design, author, audit, and canon-seal portable Glee-fully Agent Skills across the Trunk, Branch, ... | 1.1.0 |
| [okhp3-glee-fully-gpt-builder](glee-fully/okhp3-glee-fully-gpt-builder/SKILL.md) | Build, audit, and improve Glee-fully Custom GPT Tools and Tool-ettes with production-grade method... | 1.0.0 |
| [okhp3-glee-fully-gpt-readiness](glee-fully/okhp3-glee-fully-gpt-readiness/SKILL.md) | Assess an incomplete or newly proposed Glee-fully Tool or Tool-ette for build readiness. Use when... | 1.0.0 |
| [okhp3-glee-fully-wwgd-review](glee-fully/okhp3-glee-fully-wwgd-review/SKILL.md) | Run a WWGD (What Would Glee Do, Say, Think, Feel) reception check on a draft email, post, article... | 0.1.0 |
| [propertytax-find-records-texas](glee-fully/propertytax-find-records-texas/SKILL.md) | Guide a Texas homeowner to find and read the official county and state records behind a property ... | 0.1.0 |

### knowledge-operations (14 skills)

| Skill | Description | Version |
|---|---|---|
| [okhp3-activity-reconciliation](knowledge-operations/okhp3-activity-reconciliation/SKILL.md) | Reconcile open follow-ups or refresh an activity log from Sent Items, inbox, calendar, and suppli... | 0.1.0 |
| [okhp3-artifact-validation](knowledge-operations/okhp3-artifact-validation/SKILL.md) | Validate a project change, draft, research packet, skill, promotion package, or handoff before it... | 0.2.0 |
| [okhp3-capture-intake](knowledge-operations/okhp3-capture-intake/SKILL.md) | Preserve one raw idea, file, link, transcript, or request in a project inbox with provenance and ... | 0.2.1 |
| [okhp3-client-firewall](knowledge-operations/okhp3-client-firewall/SKILL.md) | Keep one party's material (an employer, a client, a partner) out of a personal knowledge canon, a... | 0.1.1 |
| [okhp3-critical-review-mode](knowledge-operations/okhp3-critical-review-mode/SKILL.md) | Stress-test one artifact as a skeptical reviewer before it is promoted, published, or reused. Use... | 0.1.0 |
| [okhp3-evidence-standard](knowledge-operations/okhp3-evidence-standard/SKILL.md) | Classify consequential claims as confirmed, inferred, proposal, or unknown and keep those tiers v... | 0.2.0 |
| [okhp3-graduation-gate](knowledge-operations/okhp3-graduation-gate/SKILL.md) | Decide whether an active exploratory effort is ready to become formal, should remain active, shou... | 0.2.1 |
| [okhp3-idea-label](knowledge-operations/okhp3-idea-label/SKILL.md) | Turn one raw idea into a short recoverable label without developing it. Use for "park this idea",... | 0.1.0 |
| [okhp3-project-promotion](knowledge-operations/okhp3-project-promotion/SKILL.md) | Prepare an exploratory effort that cleared the graduation gate for owner-approved formalization. ... | 0.2.1 |
| [okhp3-record-location-reconciliation](knowledge-operations/okhp3-record-location-reconciliation/SKILL.md) | Reconcile misplaced record folders, file versions, and references across a local library, synced ... | 0.1.0 |
| [okhp3-research-file-renewal](knowledge-operations/okhp3-research-file-renewal/SKILL.md) | Revise or renew a sourced long-form research and retrieval knowledge file while preserving its or... | 1.0.0 |
| [okhp3-source-backed-research](knowledge-operations/okhp3-source-backed-research/SKILL.md) | Produce research notes, comparisons, or recommendations with traceable sources, retrieval dates, ... | 0.2.0 |
| [okhp3-triage-and-file](knowledge-operations/okhp3-triage-and-file/SKILL.md) | Review one or more project inbox items and assign a recorded lifecycle disposition. Use for inbox... | 0.2.0 |
| [okhp3-voice-profile-renewal](knowledge-operations/okhp3-voice-profile-renewal/SKILL.md) | Create or renew an evidence-grounded voice, tone, and glossary knowledge file from an authorized ... | 1.0.0 |

### language-mediation (5 skills)

| Skill | Description | Version |
|---|---|---|
| [locale-translate-de-de](language-mediation/locale-translate-de-de/SKILL.md) | Translate owned plainspoken text artifacts one way from United States English (en-US) to Germany ... | 1.2.3 |
| [locale-translate-en-gb](language-mediation/locale-translate-en-gb/SKILL.md) | Adapt owned plainspoken text artifacts one way from United States English (en-US) to British Engl... | 1.2.3 |
| [locale-translate-es-es](language-mediation/locale-translate-es-es/SKILL.md) | Translate owned plainspoken text artifacts one way from United States English (en-US) to Spain Sp... | 1.2.3 |
| [locale-translate-es-mx](language-mediation/locale-translate-es-mx/SKILL.md) | Translate owned plainspoken text artifacts one way from United States English (en-US) to Mexican ... | 1.2.3 |
| [locale-translate-fr-fr](language-mediation/locale-translate-fr-fr/SKILL.md) | Translate owned plainspoken text artifacts one way from United States English (en-US) to France F... | 1.3.4 |

### lifetrkr (2 skills)

| Skill | Description | Version |
|---|---|---|
| [okhp3-celestial-data](lifetrkr/okhp3-celestial-data/SKILL.md) | OverKill Hill P³ offline celestial data engine. Use when implementing or reviewing moon-phase, zo... | 1.3.1 |
| [okhp3-daily-oracle](lifetrkr/okhp3-daily-oracle/SKILL.md) | OverKill Hill P³ daily oracle workflow. Use when building or reviewing a stable reading that comb... | 1.3.0 |

### mermaid (10 skills)

| Skill | Description | Version |
|---|---|---|
| [okhp3-mermaid-architecture](mermaid/okhp3-mermaid-architecture/SKILL.md) | System and solution architecture diagrams in Mermaid for technical audiences - C4 model (Context/... | 0.4.1 |
| [okhp3-mermaid-bpmn](mermaid/okhp3-mermaid-bpmn/SKILL.md) | BPMN-informed business process modeling in Mermaid. Use whenever the user wants to diagram a busi... | 0.5.1 |
| [okhp3-mermaid-core](mermaid/okhp3-mermaid-core/SKILL.md) | Foundation skill for ALL Mermaid diagram work. Load this first for any task involving Mermaid syn... | 0.5.0 |
| [okhp3-mermaid-data](mermaid/okhp3-mermaid-data/SKILL.md) | Data model and relationship diagrams in Mermaid - entity-relationship (ER) diagrams, class diagra... | 0.4.1 |
| [okhp3-mermaid-governance](mermaid/okhp3-mermaid-governance/SKILL.md) | OverKill Hill P³ Mermaid governance profile manager. Use when establishing a visual and behaviora... | 1.3.1 |
| [okhp3-mermaid-publish](mermaid/okhp3-mermaid-publish/SKILL.md) | Rendering, exporting, and publishing finished Mermaid diagrams. Use after a diagram has passed ok... | 0.5.0 |
| [okhp3-mermaid-repair](mermaid/okhp3-mermaid-repair/SKILL.md) | Syntax repair for broken Mermaid diagrams. Use when a .mmd file or fenced Mermaid block fails to ... | 0.7.0 |
| [okhp3-mermaid-theme-builder](mermaid/okhp3-mermaid-theme-builder/SKILL.md) | Apply reusable color palettes and visual governance to Mermaid diagram code. Use this skill when ... | 0.7.9 |
| [okhp3-mermaid-update](mermaid/okhp3-mermaid-update/SKILL.md) | Style-preserving update of an existing Mermaid diagram. Use when the user provides an existing .m... | 0.5.1 |
| [okhp3-universe-map](mermaid/okhp3-universe-map/SKILL.md) | Generate and refresh Mermaid visual sitemaps from search indexes. Use when a site's universe map ... | 0.1.4 |

### murderbird (3 skills)

| Skill | Description | Version |
|---|---|---|
| [okhp3-murderbird-argument-audit](murderbird/okhp3-murderbird-argument-audit/SKILL.md) | Stress-test a draft article, post, essay, or position piece before publication and return a verdi... | 0.1.0 |
| [okhp3-murderbird-hook-and-close](murderbird/okhp3-murderbird-hook-and-close/SKILL.md) | Forge and stress-test the opening line and closing line of a short post (LinkedIn, X, Threads, Bl... | 0.1.1 |
| [okhp3-murderbird-thesis-forge](murderbird/okhp3-murderbird-thesis-forge/SKILL.md) | Turn a research packet, rough idea, or brain-dump into a defensible one-sentence thesis, load-bea... | 0.1.1 |

### notion (12 skills)

| Skill | Description | Version |
|---|---|---|
| [okhp3-notion-agent-boundary](notion/okhp3-notion-agent-boundary/SKILL.md) | Decide where a repeatable Notion-related workflow should live: the in-app Notion Agent, a Notion ... | 1.1.0 |
| [okhp3-notion-capture-router](notion/okhp3-notion-capture-router/SKILL.md) | Use this skill whenever an agent needs to export, capture, ingest, summarize, route, deduplicate,... | 0.4.0 |
| [okhp3-notion-core](notion/okhp3-notion-core/SKILL.md) | Load first for any Notion task. Negotiates which Notion surface and tools are actually available ... | 1.1.0 |
| [okhp3-notion-destructive-ops](notion/okhp3-notion-destructive-ops/SKILL.md) | The only okhp3-notion-* skill authorized to remove Notion content. Archive, trash, restore, or pe... | 1.1.0 |
| [okhp3-notion-domain-filing](notion/okhp3-notion-domain-filing/SKILL.md) | File existing Notion pages into verified domain hubs and reconcile their index records without re... | 1.1.0 |
| [okhp3-notion-identity-resolution](notion/okhp3-notion-identity-resolution/SKILL.md) | Dependency-loaded by other okhp3-notion-* skills. Resolves any Notion reference format (full URL,... | 1.1.0 |
| [okhp3-notion-limits-and-retry](notion/okhp3-notion-limits-and-retry/SKILL.md) | Dependency-loaded by other okhp3-notion-* skills. Applies Notion's rate limits, payload size limi... | 1.1.0 |
| [okhp3-notion-page-read](notion/okhp3-notion-page-read/SKILL.md) | Read Notion page and document content: fetch a page, traverse block children, paginate long pages... | 1.1.0 |
| [okhp3-notion-page-write](notion/okhp3-notion-page-write/SKILL.md) | Create or update Notion pages and document content: page creation, content append, targeted searc... | 1.1.0 |
| [okhp3-notion-query](notion/okhp3-notion-query/SKILL.md) | Query Notion database rows and filtered lists from a known data source: SQL mode, rows mode, save... | 1.1.0 |
| [okhp3-notion-row-write](notion/okhp3-notion-row-write/SKILL.md) | Create or update Notion database rows: schema-first property mapping, select and status option ha... | 1.2.1 |
| [okhp3-notion-search-strategy](notion/okhp3-notion-search-strategy/SKILL.md) | Find content across a Notion workspace and its connected apps by keyword. Chooses between workspa... | 1.1.0 |

### openclaw (8 skills)

| Skill | Description | Version |
|---|---|---|
| [okhp3-openclaw-capture-note](openclaw/okhp3-openclaw-capture-note/SKILL.md) | Append a quick capture note to a dated local inbox file, for later triage into Notion. Use when J... | 0.1.1 |
| [okhp3-openclaw-linkedin-drop](openclaw/okhp3-openclaw-linkedin-drop/SKILL.md) | Turn a rough brain-dump into a reviewable LinkedIn draft file in a drop folder, using the OKHP3 b... | 0.1.1 |
| [okhp3-openclaw-mermaid-lint](openclaw/okhp3-openclaw-mermaid-lint/SKILL.md) | Check a Mermaid file against documented renderer gotchas before it goes into a repo or gets publi... | 0.1.0 |
| [okhp3-openclaw-persona-route](openclaw/okhp3-openclaw-persona-route/SKILL.md) | Decide which OpenClaw agent persona should own a request (Larry, AskJamie, MurderBird, or Glee-fu... | 0.1.0 |
| [okhp3-openclaw-repo-pulse](openclaw/okhp3-openclaw-repo-pulse/SKILL.md) | Sweep the OKHP3 GitHub mirrors for uncommitted changes, unpushed commits, and stale .git locks; s... | 0.1.0 |
| [okhp3-openclaw-research-packet](openclaw/okhp3-openclaw-research-packet/SKILL.md) | Run local-first web research on an OpenClaw agent and return a sourced research packet (findings,... | 0.1.1 |
| [okhp3-openclaw-skillz-sync](openclaw/okhp3-openclaw-skillz-sync/SKILL.md) | Run the skillz repo's own cataloger/integrity scripts on demand and summarize what changed. Use w... | 0.1.1 |
| [okhp3-openclaw-stack-status](openclaw/okhp3-openclaw-stack-status/SKILL.md) | One-shot health report on the local AI stack -- Ollama, LM Studio, and the Docker-hosted Open Web... | 0.1.1 |

### outcome-modeling (5 skills)

| Skill | Description | Version |
|---|---|---|
| [okhp3-nfl-fantasy-picks](outcome-modeling/okhp3-nfl-fantasy-picks/SKILL.md) | Select NFL fantasy players, DFS lineups, salary-cap rosters, waiver priorities, or trade targets ... | 1.1.0 |
| [okhp3-outcome-modeling-core](outcome-modeling/okhp3-outcome-modeling-core/SKILL.md) | Design and operationalize outcome models that compress noisy event histories into calibrated fore... | 1.1.0 |
| [okhp3-outcome-modeling-markets](outcome-modeling/okhp3-outcome-modeling-markets/SKILL.md) | Compare independent probabilities with prediction-market prices and evaluate expected value, cali... | 1.1.0 |
| [okhp3-outcome-modeling-sales](outcome-modeling/okhp3-outcome-modeling-sales/SKILL.md) | Forecast pipeline and compare salespeople, territories, accounts, and commercial allocations usin... | 1.1.0 |
| [okhp3-outcome-modeling-sports](outcome-modeling/okhp3-outcome-modeling-sports/SKILL.md) | Model team, game, and player outcomes from repeated sports events, matchup history, schedules, in... | 1.1.0 |

### process-capture (21 skills)

| Skill | Description | Version |
|---|---|---|
| [okhp3-ai-workforce-bench-gate](process-capture/okhp3-ai-workforce-bench-gate/SKILL.md) | Review an AI automation or headcount-reduction proposal for hidden apprenticeship, succession and... | 0.2.0 |
| [okhp3-as-is-process-capture](process-capture/okhp3-as-is-process-capture/SKILL.md) | Capture and normalise a current-state process description into a structured as-is process YAML wi... | 0.3.2 |
| [okhp3-bpmn-recoverability-audit](process-capture/okhp3-bpmn-recoverability-audit/SKILL.md) | Audit a diagram-derived pns.yaml — lacking a companion pir.yaml, typically from okhp3-bpmn-to-pro... | 0.3.4 |
| [okhp3-bpmn-to-process-narrative](process-capture/okhp3-bpmn-to-process-narrative/SKILL.md) | Reconstruct a traceable draft Process Narrative Specification from a textual process-map diagram.... | 0.2.12 |
| [okhp3-decision-model-authoring](process-capture/okhp3-decision-model-authoring/SKILL.md) | Author and validate decision models from PNS decision points using DMN-aligned rule tables. Use t... | 0.3.4 |
| [okhp3-elicitation-interviews](process-capture/okhp3-elicitation-interviews/SKILL.md) | Use an existing Process Intake Record (PIR) to plan interviews and workshops. Check one case with... | 0.8.1 |
| [okhp3-future-state-change-strategy](process-capture/okhp3-future-state-change-strategy/SKILL.md) | Design a target-state process and a structured change strategy from a gap analysis. Use this skil... | 0.4.1 |
| [okhp3-process-gap-exception-analysis](process-capture/okhp3-process-gap-exception-analysis/SKILL.md) | Identify deviations, gaps, and exception paths between an as-is process capture and its intended ... | 0.3.2 |
| [okhp3-process-intake-and-scope](process-capture/okhp3-process-intake-and-scope/SKILL.md) | Document a new business process from a conversation, notes, a photo or a sketch. Establish scope,... | 0.5.3 |
| [okhp3-process-measures-controls](process-capture/okhp3-process-measures-controls/SKILL.md) | Define process performance measures, KPIs, and compliance controls for a validated PNS. Use this ... | 0.4.1 |
| [okhp3-process-narrative-authoring](process-capture/okhp3-process-narrative-authoring/SKILL.md) | Author and validate a Process Narrative Specification (PNS) from a PIR and stakeholder register. ... | 0.6.1 |
| [okhp3-process-validation-scoring](process-capture/okhp3-process-validation-scoring/SKILL.md) | Orchestrate the full V1–V9 validation suite across all BP-SKILL process artifacts and produce a 0... | 0.8.2 |
| [okhp3-process-version-comparison](process-capture/okhp3-process-version-comparison/SKILL.md) | Compare two or more process records side by side across sites, teams or revisions. Use for differ... | 0.1.5 |
| [okhp3-publication-handoff-packaging](process-capture/okhp3-publication-handoff-packaging/SKILL.md) | Assemble all validated BP-SKILL process artifacts into a publication-ready bundle with a manifest... | 0.3.2 |
| [okhp3-raci-governance-matrix](process-capture/okhp3-raci-governance-matrix/SKILL.md) | Generate and validate a RACI matrix and governance responsibility document from a validated PNS. ... | 0.4.2 |
| [okhp3-recurring-task-capture](process-capture/okhp3-recurring-task-capture/SKILL.md) | Capture a recurring task as either a backlog entry or a new skill skeleton. Use when the user say... | 1.1.1 |
| [okhp3-sipoc-generation](process-capture/okhp3-sipoc-generation/SKILL.md) | Generate a SIPOC table from a validated PNS. Use this skill when the user needs a high-level proc... | 0.5.1 |
| [okhp3-sop-work-instructions](process-capture/okhp3-sop-work-instructions/SKILL.md) | Generate Standard Operating Procedures (SOPs) and work instructions from a validated PNS. Use thi... | 0.8.1 |
| [okhp3-stakeholder-and-role-mapping](process-capture/okhp3-stakeholder-and-role-mapping/SKILL.md) | Derive and validate a structured stakeholder register from a completed Process Intake Record. Use... | 0.5.2 |
| [okhp3-success-reconstruction](process-capture/okhp3-success-reconstruction/SKILL.md) | Reconstruct a successful one-off and design tests for a repeatable success class. Use for "bottle... | 0.1.0 |
| [okhp3-visual-process-modeling](process-capture/okhp3-visual-process-modeling/SKILL.md) | Check readiness and choose a diagram type. Use a validated PNS to draw a BPMN process or skill wo... | 0.7.12 |

### red-teaming (24 skills)

| Skill | Description | Version |
|---|---|---|
| [okhp3-adversary-forecasting](red-teaming/okhp3-adversary-forecasting/SKILL.md) | Forecast adoption of emerging agentic attack patterns from dated, source-backed signals. Use when... | 2.0.0 |
| [okhp3-agent-capability-inventory](red-teaming/okhp3-agent-capability-inventory/SKILL.md) | Inventory deployed agents, models, tools, identities, permissions, data access, and trust boundar... | 2.0.0 |
| [okhp3-agentic-attack-patterns](red-teaming/okhp3-agentic-attack-patterns/SKILL.md) | Define a defensive taxonomy of agentic attack behaviors and observable indicators. Use when norma... | 2.0.0 |
| [okhp3-agentic-credential-assessment](red-teaming/okhp3-agentic-credential-assessment/SKILL.md) | Assess authentication and credential-abuse controls with synthetic identities and approved harnes... | 2.0.0 |
| [okhp3-agentic-data-exposure](red-teaming/okhp3-agentic-data-exposure/SKILL.md) | Assess data-loss prevention and access boundaries with synthetic canary data. Use when validating... | 2.0.0 |
| [okhp3-agentic-exploitation-testing](red-teaming/okhp3-agentic-exploitation-testing/SKILL.md) | Assess whether an agent, tool, or configuration change can cross a defined control boundary in a ... | 2.0.0 |
| [okhp3-agentic-lateral-assessment](red-teaming/okhp3-agentic-lateral-assessment/SKILL.md) | Assess agent-to-agent and service-to-service authorization boundaries using a synthetic capabilit... | 2.0.0 |
| [okhp3-agentic-pattern-observatory](red-teaming/okhp3-agentic-pattern-observatory/SKILL.md) | Collect and triage dated public or approved threat signals about agentic abuse patterns. Use for ... | 2.0.0 |
| [okhp3-agentic-persistence-assessment](red-teaming/okhp3-agentic-persistence-assessment/SKILL.md) | Assess whether agent and host controls detect unauthorized state retention in an isolated disposa... | 2.0.0 |
| [okhp3-attack-economics](red-teaming/okhp3-attack-economics/SKILL.md) | Measure the economic sustainability of defensive controls against distributed agentic threats. Us... | 2.0.0 |
| [okhp3-authorization-governance](red-teaming/okhp3-authorization-governance/SKILL.md) | Define and enforce authorization checkpoints for defensive assessment and response workflows. Use... | 2.0.0 |
| [okhp3-behavioral-baselining](red-teaming/okhp3-behavioral-baselining/SKILL.md) | Establish privacy-aware baselines for agent behavior, tool use, requests, resource consumption, a... | 2.0.0 |
| [okhp3-decision-chain-audit-trail](red-teaming/okhp3-decision-chain-audit-trail/SKILL.md) | Record decision-relevant evidence for detection, approval, response, and review decisions. Use wh... | 2.0.0 |
| [okhp3-emerging-threat-lab](red-teaming/okhp3-emerging-threat-lab/SKILL.md) | Validate emerging agentic threat hypotheses and defensive controls in a disposable synthetic labo... | 2.0.0 |
| [okhp3-lateral-movement-tracking](red-teaming/okhp3-lateral-movement-tracking/SKILL.md) | Detect abnormal agent-to-agent, service-to-service, and tool-call paths. Use when monitoring auth... | 2.0.0 |
| [okhp3-model-anomaly-detection](red-teaming/okhp3-model-anomaly-detection/SKILL.md) | Detect meaningful changes in approved model behavior, tool use, refusal patterns, or output risk.... | 2.0.0 |
| [okhp3-post-breach-forensics](red-teaming/okhp3-post-breach-forensics/SKILL.md) | Investigate a suspected agentic security incident and convert evidence into validated defensive l... | 2.0.0 |
| [okhp3-precursor-detection](red-teaming/okhp3-precursor-detection/SKILL.md) | Detect early indicators of distributed or agentic abuse before a confirmed incident. Use when cor... | 2.0.0 |
| [okhp3-proportional-response](red-teaming/okhp3-proportional-response/SKILL.md) | Select or execute preapproved, reversible, cost-proportional defensive responses to validated sig... | 2.0.0 |
| [okhp3-response-cost-benefit](red-teaming/okhp3-response-cost-benefit/SKILL.md) | Compare defensive responses using expected loss, effectiveness, uncertainty, reversibility, and r... | 2.0.0 |
| [okhp3-safe-intelligence-amplifier](red-teaming/okhp3-safe-intelligence-amplifier/SKILL.md) | Prepare privacy-preserving, source-traceable threat intelligence for approved peer sharing. Use w... | 2.0.0 |
| [okhp3-supply-chain-agent-provenance](red-teaming/okhp3-supply-chain-agent-provenance/SKILL.md) | Verify provenance and integrity of agent packages, models, tools, configurations, and deployments... | 2.0.0 |
| [okhp3-threat-intelligence-synthesis](red-teaming/okhp3-threat-intelligence-synthesis/SKILL.md) | Synthesize dated threat signals into coherent defensive narratives and validation priorities. Use... | 2.0.0 |
| [okhp3-threat-pattern-validator](red-teaming/okhp3-threat-pattern-validator/SKILL.md) | Validate whether a proposed agentic threat pattern affects a representative synthetic architectur... | 2.0.0 |

### refolddec (1 skill)

| Skill | Description | Version |
|---|---|---|
| [okhp3-refolddec-core](refolddec/okhp3-refolddec-core/SKILL.md) | Core ReFolDec transformation skill. Use when the task is explicitly about transforming an artifac... | 1.1.0 |

### replit (9 skills)

| Skill | Description | Version |
|---|---|---|
| [okhp3-replit-build-in-public](replit/okhp3-replit-build-in-public/SKILL.md) | Full playbook for a Replit Designathon competition submission — canvas organisation for judges, a... | 1.0.1 |
| [okhp3-replit-canvas-board](replit/okhp3-replit-canvas-board/SKILL.md) | Plan and build a structured multi-frame Replit canvas presentation board — hero rows, labeled zon... | 1.0.0 |
| [okhp3-replit-contest-score-keeper](replit/okhp3-replit-contest-score-keeper/SKILL.md) | Review and score fresh Replit BuildHub contest submissions with live rubric checks, safe public-a... | 1.0.0 |
| [okhp3-replit-design-pipeline](replit/okhp3-replit-design-pipeline/SKILL.md) | The complete Replit design iteration loop as a single coherent workflow — extract → sandbox → var... | 1.0.0 |
| [okhp3-replit-free-mode-autonomy](replit/okhp3-replit-free-mode-autonomy/SKILL.md) | Keep Replit project work autonomous and Free Mode-first with bounded execution, checkpointed quot... | 1.1.0 |
| [okhp3-replit-github-sync](replit/okhp3-replit-github-sync/SKILL.md) | Recover and maintain safe GitHub synchronization for a Replit project. Use when Replit reports PU... | 1.1.0 |
| [okhp3-replit-multi-artifact](replit/okhp3-replit-multi-artifact/SKILL.md) | Navigate and build in a Replit pnpm multi-artifact monorepo without silent failures. Covers the n... | 1.0.0 |
| [okhp3-replit-repository-janitor](replit/okhp3-replit-repository-janitor/SKILL.md) | OverKill Hill P³ one-Repl repository cleanup workflow for safely auditing and tidying a single Re... | 1.0.3 |
| [okhp3-replit-task-executor](replit/okhp3-replit-task-executor/SKILL.md) | Execute Replit-planned tasks with an external coding agent while Replit remains project manager a... | 1.2.0 |

### social-posting (42 skills)

| Skill | Description | Version |
|---|---|---|
| [okhp3-build-in-public-proof-brief](social-posting/okhp3-build-in-public-proof-brief/SKILL.md) | Prepare a Build in Public proof brief from supplied build, test, and release receipts before draf... | 1.0.0 |
| [okhp3-discord-comment](social-posting/okhp3-discord-comment/SKILL.md) | Draft a Discord reply to a supplied message, thread, or forum conversation. Use when the user wan... | 1.2.0 |
| [okhp3-discord-post](social-posting/okhp3-discord-post/SKILL.md) | Draft a new Discord message, forum post, or thread opener for a named server destination. Use whe... | 1.2.0 |
| [okhp3-facebook-comment](social-posting/okhp3-facebook-comment/SKILL.md) | Draft a Facebook comment or reply to a supplied post and conversation. Use when the user wants to... | 1.2.0 |
| [okhp3-facebook-post](social-posting/okhp3-facebook-post/SKILL.md) | Draft a Facebook post for a named profile, Page, group, or event surface. Use when the user asks ... | 1.2.0 |
| [okhp3-instagram-comment](social-posting/okhp3-instagram-comment/SKILL.md) | Draft an Instagram comment or reply from supplied post and conversation context. Use when the use... | 1.0.0 |
| [okhp3-instagram-post](social-posting/okhp3-instagram-post/SKILL.md) | Draft an Instagram feed, carousel, Reel, or Story publishing brief from supplied material. Use wh... | 1.0.0 |
| [okhp3-kofi-post](social-posting/okhp3-kofi-post/SKILL.md) | Draft a Ko-fi post for a supplied audience and post form. Use when the user needs a public or sup... | 1.1.0 |
| [okhp3-kofi-supporter-reply](social-posting/okhp3-kofi-supporter-reply/SKILL.md) | Draft a private, privacy-preserving Ko-fi reply to a supplied supporter message. Use when the use... | 1.1.0 |
| [okhp3-linkedin-angles](social-posting/okhp3-linkedin-angles/SKILL.md) | Mine finished work, repository history, or a current conversation for 3 to 5 evidence-linked Link... | 2.3.0 |
| [okhp3-linkedin-browser-ops](social-posting/okhp3-linkedin-browser-ops/SKILL.md) | Carry out already-approved LinkedIn actions through a browser pane: send a direct message, post a... | 1.1.5 |
| [okhp3-linkedin-carousel](social-posting/okhp3-linkedin-carousel/SKILL.md) | Plan and build a LinkedIn document carousel (a multi-page PDF shown as swipeable pages) that acco... | 1.1.0 |
| [okhp3-linkedin-comment](social-posting/okhp3-linkedin-comment/SKILL.md) | Draft a thoughtful LinkedIn comment or reply to an existing post. Use when the user wants to resp... | 1.4.0 |
| [okhp3-linkedin-connection-note](social-posting/okhp3-linkedin-connection-note/SKILL.md) | Draft one personalized LinkedIn connection request note per recipient, within the sender's charac... | 1.1.1 |
| [okhp3-linkedin-dm-reconcile](social-posting/okhp3-linkedin-dm-reconcile/SKILL.md) | Reconcile LinkedIn email notifications with sent and received direct messages. Use when the user ... | 1.0.1 |
| [okhp3-linkedin-group-sweep](social-posting/okhp3-linkedin-group-sweep/SKILL.md) | Find the few posts in a LinkedIn group worth the user's comment: recent posts by authors above a ... | 0.2.0 |
| [okhp3-linkedin-inbox-triage](social-posting/okhp3-linkedin-inbox-triage/SKILL.md) | Check a LinkedIn inbox for new replies from a supplied outreach list, classify each sender, and p... | 1.0.0 |
| [okhp3-linkedin-message](social-posting/okhp3-linkedin-message/SKILL.md) | Draft a LinkedIn direct message or a counter reply to an inbound message from raw dictation, note... | 1.1.0 |
| [okhp3-linkedin-network-plan](social-posting/okhp3-linkedin-network-plan/SKILL.md) | Plan a LinkedIn network expansion: audit followed-but-unconnected accounts, research new prospect... | 1.1.1 |
| [okhp3-linkedin-post](social-posting/okhp3-linkedin-post/SKILL.md) | Draft a source-backed LinkedIn post from a chosen angle or named topic. Use for standalone posts,... | 2.7.0 |
| [okhp3-linkedin-publish-ops](social-posting/okhp3-linkedin-publish-ops/SKILL.md) | Get an approved LinkedIn post live: package it with its document and first comment, then schedule... | 1.3.0 |
| [okhp3-linkedin-series-continuity](social-posting/okhp3-linkedin-series-continuity/SKILL.md) | Plan a source-backed continuation of a LinkedIn post series. Use when a follow-up must connect pr... | 0.10.0 |
| [okhp3-linkedin-voice](social-posting/okhp3-linkedin-voice/SKILL.md) | Apply the platform-specific voice contract to any LinkedIn-bound text. Use as the final pass on a... | 2.4.0 |
| [okhp3-patreon-comment](social-posting/okhp3-patreon-comment/SKILL.md) | Draft a Patreon comment or reply from supplied post and access context. Use when the user needs a... | 1.0.0 |
| [okhp3-patreon-post](social-posting/okhp3-patreon-post/SKILL.md) | Draft a Patreon post with a supplied access boundary and post form. Use when the user needs publi... | 1.0.0 |
| [okhp3-pinterest-comment](social-posting/okhp3-pinterest-comment/SKILL.md) | Draft a Pinterest comment or reply from supplied Pin and conversation context. Use when the user ... | 1.0.0 |
| [okhp3-pinterest-pin](social-posting/okhp3-pinterest-pin/SKILL.md) | Draft a Pinterest Pin title, description, destination-link handoff, and board-context checklist f... | 1.0.0 |
| [okhp3-reddit-comment](social-posting/okhp3-reddit-comment/SKILL.md) | Draft a Reddit comment or nested reply from supplied submission, thread, and community-rule conte... | 1.0.0 |
| [okhp3-reddit-post](social-posting/okhp3-reddit-post/SKILL.md) | Draft a Reddit text, link, image, or media submission for a supplied community. Use when the user... | 1.0.0 |
| [okhp3-slack-channel-message](social-posting/okhp3-slack-channel-message/SKILL.md) | Draft a new Slack channel message for a supplied workspace destination. Use when the user needs a... | 1.0.0 |
| [okhp3-slack-thread-reply](social-posting/okhp3-slack-thread-reply/SKILL.md) | Draft a Slack thread reply from a supplied channel, parent message, and conversation context. Use... | 1.0.0 |
| [okhp3-teams-channel-post](social-posting/okhp3-teams-channel-post/SKILL.md) | Draft a Microsoft Teams channel post for a supplied team and channel. Use when the user needs a c... | 1.0.0 |
| [okhp3-teams-thread-reply](social-posting/okhp3-teams-thread-reply/SKILL.md) | Draft a Microsoft Teams channel-thread reply from supplied parent-post and channel context. Use w... | 1.0.0 |
| [okhp3-telegram-channel-post](social-posting/okhp3-telegram-channel-post/SKILL.md) | Draft a Telegram channel post from supplied broadcast-channel context. Use when the user needs a ... | 1.0.0 |
| [okhp3-telegram-group-reply](social-posting/okhp3-telegram-group-reply/SKILL.md) | Draft a Telegram group reply from supplied group, parent-message, and thread context. Use when th... | 1.0.0 |
| [okhp3-tiktok-comment](social-posting/okhp3-tiktok-comment/SKILL.md) | Draft a TikTok comment or reply from supplied post and conversation context. Use when the user wa... | 1.0.0 |
| [okhp3-tiktok-post](social-posting/okhp3-tiktok-post/SKILL.md) | Draft a TikTok video or photo post caption and publishing handoff from supplied material. Use whe... | 1.0.0 |
| [okhp3-twitter-comment](social-posting/okhp3-twitter-comment/SKILL.md) | Draft an X reply, called a Twitter comment in this family, to a supplied post and conversation. U... | 1.2.0 |
| [okhp3-twitter-post](social-posting/okhp3-twitter-post/SKILL.md) | Draft an X post using the portable name Twitter. Use when the user asks for a tweet, X post, conc... | 1.2.0 |
| [okhp3-youtube-comment](social-posting/okhp3-youtube-comment/SKILL.md) | Draft a YouTube comment or reply from supplied video and conversation context. Use when the user ... | 1.1.0 |
| [okhp3-youtube-community-post](social-posting/okhp3-youtube-community-post/SKILL.md) | Draft a YouTube channel post or participant Community post from supplied destination context. Use... | 1.1.0 |
| [okhp3-youtube-video](social-posting/okhp3-youtube-video/SKILL.md) | Draft a YouTube video publishing brief and metadata bundle from supplied video facts. Use when th... | 1.1.0 |

### software-reclamation (15 skills)

| Skill | Description | Version |
|---|---|---|
| [okhp3-reclamation-char-tests](software-reclamation/okhp3-reclamation-char-tests/SKILL.md) | Generate safe characterization tests for an undocumented web application, preserving observed beh... | 0.1.0 |
| [okhp3-reclamation-code-archaeology](software-reclamation/okhp3-reclamation-code-archaeology/SKILL.md) | Reconstruct an undocumented web application's code structure, dependency maps, control flow, and ... | 0.1.0 |
| [okhp3-reclamation-intake](software-reclamation/okhp3-reclamation-intake/SKILL.md) | Preserve and inventory source, deployment, runtime, configuration, and business artifacts before ... | 0.1.0 |
| [okhp3-reclamation-migration-cutover](software-reclamation/okhp3-reclamation-migration-cutover/SKILL.md) | Plan a reversible migration and cutover for a reclaimed application, including data, integrations... | 0.1.0 |
| [okhp3-reclamation-platform](software-reclamation/okhp3-reclamation-platform/SKILL.md) | Fingerprint the technology, runtime, dependency, hosting, database, and deployment platform of an... | 0.1.0 |
| [okhp3-reclamation-rbac-tracing](software-reclamation/okhp3-reclamation-rbac-tracing/SKILL.md) | Trace authentication, authorization, roles, permissions, tenant boundaries, and protected actions... | 0.1.0 |
| [okhp3-reclamation-replacement-build](software-reclamation/okhp3-reclamation-replacement-build/SKILL.md) | Guide implementation of an approved replacement web application in small, testable increments wit... | 0.1.0 |
| [okhp3-reclamation-replacement-spec](software-reclamation/okhp3-reclamation-replacement-spec/SKILL.md) | Turn reclaimed application evidence into a replacement specification. Make requirements, acceptan... | 0.1.0 |
| [okhp3-reclamation-runtime-reconcile](software-reclamation/okhp3-reclamation-runtime-reconcile/SKILL.md) | Reconcile source, configuration, deployment, observability, and runtime evidence to determine wha... | 0.1.0 |
| [okhp3-reclamation-scope](software-reclamation/okhp3-reclamation-scope/SKILL.md) | Establish authority, target identity, data boundaries, technique modes, approvals, and stop condi... | 0.1.0 |
| [okhp3-reclamation-security-review](software-reclamation/okhp3-reclamation-security-review/SKILL.md) | Conduct an authorized, evidence-led security review of an undocumented web application for an ass... | 0.1.0 |
| [okhp3-reclamation-target-design](software-reclamation/okhp3-reclamation-target-design/SKILL.md) | Design a secure modernization target for a reclaimed web application, including architecture, dat... | 0.1.0 |
| [okhp3-reclamation-technical-docs](software-reclamation/okhp3-reclamation-technical-docs/SKILL.md) | Produce evidence-led technical documentation for an undocumented application, including architect... | 0.1.0 |
| [okhp3-reclamation-transaction-flow](software-reclamation/okhp3-reclamation-transaction-flow/SKILL.md) | Model vendor, customer, purchase-order, invoice, quotation, document, status, notification, and p... | 0.1.0 |
| [okhp3-reclamation-validation-handoff](software-reclamation/okhp3-reclamation-validation-handoff/SKILL.md) | Validate and hand off the reclaimed understanding, documentation, tests, risks, and next actions ... | 0.1.0 |

### universal (31 skills)

| Skill | Description | Version |
|---|---|---|
| [diagram-review-claims](universal/diagram-review-claims/SKILL.md) | Check whether a process diagram, flowchart or workflow tells the truth before people rely on it. ... | 0.1.0 |
| [localai-compare-answers](universal/localai-compare-answers/SKILL.md) | Score two or more AI model answers to the same prompt on a fixed rubric and recommend which model... | 0.1.0 |
| [okhp3-brand-style-registry](universal/okhp3-brand-style-registry/SKILL.md) | OverKill Hill P³ visual style registry and application workflow. Use when a user wants to extract... | 1.3.0 |
| [okhp3-cloudflare-worker-api-proxy](universal/okhp3-cloudflare-worker-api-proxy/SKILL.md) | Create a Cloudflare Worker that proxies API calls from a static frontend to a keyed API, keeping ... | 1.2.1 |
| [okhp3-database-cartographer](universal/okhp3-database-cartographer/SKILL.md) | OverKill Hill P³ database cartographer. Reverse-engineers and documents the live structure of Pos... | 1.2.0 |
| [okhp3-equilibrium-review](universal/okhp3-equilibrium-review/SKILL.md) | Review a document, report, spreadsheet, hypothesis, decision memo, or Agent Skill with independen... | 1.0.2 |
| [okhp3-github-mirror-janitor](universal/okhp3-github-mirror-janitor/SKILL.md) | Audit and safely maintain local GitHub clones, compare files and branches with origin/main, revie... | 0.1.2 |
| [okhp3-github-notification-maintainer](universal/okhp3-github-notification-maintainer/SKILL.md) | Triage and maintain GitHub notifications by finding the underlying issue, pull request, review, c... | 1.2.0 |
| [okhp3-google-gis-client-auth](universal/okhp3-google-gis-client-auth/SKILL.md) | OverKill Hill P³ client-only Google Identity Services (GIS) auth workflow. Use when designing, im... | 1.2.1 |
| [okhp3-guided-photo-session](universal/okhp3-guided-photo-session/SKILL.md) | Guide a consented still-photo session through verified camera or desktop tools with readiness cue... | 0.1.0 |
| [okhp3-hermes-agent-upkeep](universal/okhp3-hermes-agent-upkeep/SKILL.md) | Check, update, verify, repair or roll back a self-hosted Nous Hermes Agent on macOS that runs on ... | 0.1.1 |
| [okhp3-i18n-page-release](universal/okhp3-i18n-page-release/SKILL.md) | Validate and prepare a localized static-web page set for release after its exact-pair translation... | 1.1.2 |
| [okhp3-i18n-page-sync](universal/okhp3-i18n-page-sync/SKILL.md) | Detect which pages on a static site are missing a translation, or have a translation that has fal... | 1.2.2 |
| [okhp3-local-ai-stack-upgrade](universal/okhp3-local-ai-stack-upgrade/SKILL.md) | Check, upgrade, verify and document a self-hosted local AI stack on one macOS host: Open WebUI an... | 0.1.1 |
| [okhp3-overkill-hill-brand](universal/okhp3-overkill-hill-brand/SKILL.md) | OverKill Hill P³ OverKill Hill SPA styling. Use when a user wants an OverKill Hill application, d... | 1.1.0 |
| [okhp3-project-compass](universal/okhp3-project-compass/SKILL.md) | Discover what a project folder is for, set up its charter and backlog, or reassess progress again... | 1.3.1 |
| [okhp3-project-doc-audit](universal/okhp3-project-doc-audit/SKILL.md) | Audit a code repository for a clear stated purpose, then seed or patch root AGENTS.md and CLAUDE.... | 0.2.0 |
| [okhp3-repository-creator](universal/okhp3-repository-creator/SKILL.md) | Create governed FoundRy child repositories from Custom GPTs, Gemini Gems, Copilot agents, prompt ... | 1.2.1 |
| [okhp3-repository-janitor](universal/okhp3-repository-janitor/SKILL.md) | Reconcile a collection of local Git repositories with their GitHub origins, inspect all local var... | 0.5.1 |
| [okhp3-repository-organizer](universal/okhp3-repository-organizer/SKILL.md) | OverKill Hill P³ repository organizer for content-first Git repositories. Use when a local Git re... | 1.2.2 |
| [okhp3-repository-settings](universal/okhp3-repository-settings/SKILL.md) | Audit and configure GitHub repository settings for one owner working with AI agents. Use for bran... | 2.0.0 |
| [okhp3-skill-cataloger](universal/okhp3-skill-cataloger/SKILL.md) | OverKill Hill P³ skill cataloger. Inventory and validate repository-local Agent Skills, then safe... | 1.9.0 |
| [okhp3-skill-discovery](universal/okhp3-skill-discovery/SKILL.md) | Find, verify, compare, and route to project-local, installed, runtime, or plugin-provided agent s... | 0.2.2 |
| [okhp3-skill-foundry](universal/okhp3-skill-foundry/SKILL.md) | Create, audit, test, and improve portable Agent Skills with evidence-backed instructions, progres... | 3.2.0 |
| [okhp3-skill-promotion](universal/okhp3-skill-promotion/SKILL.md) | Promote and synchronize a project-local Agent Skill into a portable, reviewable distribution pack... | 0.1.0 |
| [okhp3-skillz-library](universal/okhp3-skillz-library/SKILL.md) | Find, read and contribute to the shared OKHP3/skillz library from any local agent. Use before sta... | 0.2.0 |
| [okhp3-task-resumption](universal/okhp3-task-resumption/SKILL.md) | Find and resume an interrupted task in its original conversation. Use when restarting an archived... | 0.2.0 |
| [okhp3-token-aware-routing](universal/okhp3-token-aware-routing/SKILL.md) | Plan which AI tool does which step of a build so that lower-cost token capacity reduces ambiguity... | 0.2.0 |
| [okhp3-vite-github-pages](universal/okhp3-vite-github-pages/SKILL.md) | OverKill Hill P³ Vite-to-GitHub-Pages deployment runbook. Use when deploying or troubleshooting t... | 1.1.0 |
| [record-author-decision](universal/record-author-decision/SKILL.md) | Turn a question, option set, or discussion into a decision memo with options, trade-offs, one cle... | 0.1.0 |
| [repo-route-idea](universal/repo-route-idea/SKILL.md) | Decide whether an idea belongs in a folder of an existing repository or in a repository of its ow... | 0.1.0 |

<!-- SKILLS_CATALOG_END -->
