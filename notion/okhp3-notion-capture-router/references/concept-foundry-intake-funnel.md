# Concept Foundry: Idea Intake Funnel

This reference preserves the Concept Foundry design: a missing middle layer between captured Extracts and committed Projects, so ideas can mature before they claim a repository. Load it when a capture is an idea rather than a decision, or when deciding whether something earns a GitHub repo yet.

Source: private Notion capture record (title only): "Concept Foundry: Notion-GitHub Idea Intake Funnel". ChatGPT thread, 2026-06-14, verified 2026-06-15, with a transition note added 2026-09-29. Five extract pages were created from it: "Concept Foundry as the Missing Middle Layer", "Capture First, Judge Later", "Notion Owns Ambiguity; GitHub Owns Execution", "Portfolio Backlog Before Repo Boards" and "Use Notion Before Building a Custom Capture App".

## How the thread got here

The thread started as a map of a year of projects, grouped into portfolios such as the OverKill Hill P³ public platform, Mermaid projects, Glee-fully tools, FoundRy and prompt systems, ledger and hydration architecture, Replit, GitHub and DevOps, Notion knowledge operations, and LinkedIn distribution. (A work portfolio in the original map is omitted here.)

It then narrowed to execution. Roughly thirty GitHub repositories had untapped potential through GitHub Projects (requirements, status, issues, milestones, release discipline), but one board per repository would create needless overhead. The better model is a portfolio backlog above the repo layer, with dedicated GitHub Projects only for active products.

> Notion is the brain; GitHub is the factory.

Notion captures concepts, research, decisions, context and long-form reasoning. GitHub holds source, issues, milestones, pull requests, releases and public artifacts. Couple them loosely through links first, and automate later only where automation removes friction.

The core need turned out to be a funnel: capture ideas on the fly from phone or computer, expand good ones, identify bad ones, and park the ones that aren't right for now. That's pre-project idea maturation, not execution management, so Notion fits.

## The design decision

An inspection of the existing workspace found most of the architecture already present: an intake front door, Chat Threads, Extracts, Domains, Projects (Personal) and an artifacts intake queue. The recommendation was to retrofit that structure, not build a parallel one.

The gap: the system jumps too quickly from Extracts to Projects. The missing object is a concept, more substantial than an extracted nugget but not yet a project. The Concept Foundry holds it while it's captured, triaged, enriched, culled, banked, promoted, or eventually connected to a repository and a GitHub Project.

## Operating model

```text
Conversation or spontaneous thought
  -> Chat Thread or Quick Capture
  -> Extract
  -> Concept Foundry
  -> Project
  -> GitHub Repository
  -> GitHub Project
  -> Build / Test / Document / Release
  -> Public Artifact / Product / Shipped Value
```

The original thread also produced a Mermaid Chart flow diagram of the same progression: conversations and discovery, a Notion concept database, relevance and value evaluation, archive or someday parking, concept deepening, a Notion page or page cluster, a readiness gate, repository creation, GitHub Project execution, build, test, document and release, and shipped value.

## Themes

| Theme | What it says |
|---|---|
| Capture before judgment | Capture should be nearly frictionless. Don't decide whether an idea is good, timely or executable while capturing it. |
| Notion owns ambiguity | Raw thoughts, AI conversation captures, research notes, half-formed and "not now" ideas live in Notion. GitHub gets nothing until an idea survives some triage. |
| GitHub owns execution | GitHub matters once a concept graduates into artifacts: code, docs, templates, packaging, issues, milestones, releases, deployment or public proof of work. |
| The missing object is the concept | Chat Threads, Extracts, Domains and Projects exist. The gap is the middle object. |
| Avoid administrative surface explosion | Thirty repos and 100 to 150 concepts shouldn't produce thirty boards and 150 issues. Use a master intake and portfolio layer with selective promotion. |
| Start Notion-native; automate later | A custom app is premature. Build automation only after the real friction pattern is proven. |

## Concept Foundry fields

| Field | Field |
|---|---|
| Idea / Concept title | Related project |
| Raw note | Value |
| Status | Effort |
| Source | Timing |
| Source thread(s) | Confidence |
| Source extract(s) | Decision |
| Domain | Next action |
| GitHub repository URL | Notion hub page URL |

## Lifecycle

```text
Captured -> Triage -> Promising -> Developing
  -> Someday / Banked, or Rejected, or Promoted to Project
```

## Mobile capture

A mobile-friendly template or form asks as little as possible: Title, Raw note, Source and an optional link. Everything else waits for triage. The capture interface should ask one mandatory question: what is the idea?

## GitHub Projects

Don't create a GitHub Project for every repository by default. Use one portfolio-level backlog for concept and product incubation, and create repo-level GitHub Projects only for active products or projects that have crossed the execution threshold.

## Custom app: deferred

Build the first version with a Notion database, a mobile-friendly template, buttons, a form, a favorite link or home-screen shortcut, and optionally an iOS Shortcut. Consider a custom app only if the system later needs offline-first capture, auto-classification, deduplication, GitHub issue creation, automated page creation or multi-agent enrichment, and only after the Notion-native version proves the remaining friction.

## Candidate next actions (from the record)

1. Add a Concept Foundry data source, or a dedicated linked database under the intake page.
2. Create views: Inbox, Triage, Promising, Developing, Someday, Rejected, Promoted.
3. Add a mobile quick-capture template with minimal fields.
4. Add intake buttons: Quick Idea, Chat Thread, Research Nugget, Project Candidate, GitHub Candidate.
5. Create or expose a form for capture from phone and desktop.
6. Add an iOS Shortcut later if form capture is still too slow.
7. Cross-link the Concept Foundry to the Notion and GitHub routing hub.
8. Define promotion criteria for when a concept becomes a Project, a repository or a GitHub Project.

The capture doesn't record any of these as done.

## Durable nuggets

- The actual problem is not project management. It is idea maturation.
- GitHub Projects should not become the first capture surface.
- Notion should own ambiguity; GitHub should own execution.
- A repository should mean the idea survived enough scrutiny to deserve versioned artifacts.
- The missing middle object is a Concept, not a Thread and not yet a Project.
- The first implementation should be Notion-native, not a custom app.
- The capture interface should ask only one mandatory question: what is the idea?
- Classification belongs in review, not capture.
- Capture first. Judge later.
- Promote deliberately. Do not let every idea become a repo, board or issue.

## 2026-09-29 transition note

The record was updated when Custom GPTs were scheduled for retirement. Its note says the ideas carry forward: concepts and workflows are being reworked into modular agent skills and, after testing, plugin packages, and concepts can feed skills directly without first becoming GPTs. GPT links in older entries are legacy and don't prove a replacement exists. The note cites the vendor's FAQ for the retirement dates (December 11, 2026, and February 11, 2027 for qualified Enterprise workspaces with an approved deferral), and says the applicable account or workspace notice controls.

## Relation to the capture router

`okhp3-notion-capture-router` handles the Extract layer. The Foundry is the next stop for an Extract that could become a project. See `capture-and-route-protocol.md` for the two-layer model. The record also named a related, earlier extract, "Notion to GitHub Capture-to-Execution Pipeline"; the Foundry adds the idea-maturation layer that pipeline lacked. Suggested future artifact names from the record: "Concept Foundry Operating Model" or "Idea Intake-to-Project Foundry Blueprint".
