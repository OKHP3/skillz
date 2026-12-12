# Connector Boundary: Container Creation vs Content Mutation

This reference records a connector capability boundary observed in a ChatGPT session and the routing rule that follows from it. Load it before assigning an AI tool work that needs a new top-level object (a repository, database, page or project), not just edits inside one.

Source: private Notion capture record (title only): "Connector Boundary: GitHub Repo vs Notion Page Creation". ChatGPT thread, 2026-06-14. Status in the record: Extracted. Its three extracts were "Connector Scope Test", "Container Creation vs Content Mutation" and "Notion First, GitHub Second".

These are observations of the connector surfaces exposed in that one session on that date. Connector capabilities change; rerun the Connector Scope Test below before relying on them.

## What was observed

| Connector | Scope | Could do | Could not do |
|---|---|---|---|
| GitHub (as exposed in ChatGPT) | Repository-scoped, around existing repos under the OKHP3 owner | Check whether a repo is initialized; read repo metadata; fetch, create, update and delete UTF-8 text files in an existing repo; inspect pull request metadata; list recent pull requests; check collaborator permission | Create a repository. No account-level or org-level create action was exposed. |
| Notion | Workspace-capable for pages | Create a standalone top-level private page when the create call omits a parent | Set rich properties on a standalone page. Only `title` is allowed; database-style properties need a database or data-source parent. |

The rule the thread stated plainly: ChatGPT can manufacture the contents; it cannot mint the GitHub container through this connector surface.

## Workaround for GitHub

Create the repository outside the connector, then let the assistant populate it once the connector can see it.

```bash
gh repo create OKHP3/new-repo-name --public --description "Description here" --clone
```

Or create it in the GitHub web UI. After that, the assistant can write the README, AGENTS.md, SKILL.md, `.gitignore`, license, docs structure, scaffold, governance files and static-site assets.

## Definitions

**Container creation** means provisioning the durable top-level object: a repository, database, page, workspace, project or app. **Content mutation** means editing objects that already exist inside that container. Make the distinction explicit before assigning work to ChatGPT, Claude, Replit, Codex or any other AI tool. Edit access inside a system doesn't imply authority to provision top-level objects in it.

## Connector Scope Test

Run this checklist for every connector:

1. Can it create top-level containers?
2. Can it mutate existing containers?
3. Can it read metadata?
4. Can it create files, pages or records?
5. Can it update existing artifacts?
6. Can it delete artifacts?
7. Can it create cross-links?
8. Does it require a pre-existing parent object?

## Notion First, GitHub Second

Notion captures and routes intent. GitHub versions execution. Replit or local tooling may generate or run the implementation. The usual order is Notion, then GitHub, then build and deploy, unless the repo already exists.

| Layer | Role |
|---|---|
| Notion | Knowledge-container and routing plane. The first landing zone for capture, dedupe, status and routing. |
| GitHub | Durable, versioned execution plane. Used once there's a specific artifact, repo, scaffold or product node to version. |

Division of labor from the record:

1. Capture and classify the idea in Notion.
2. Decide whether it deserves execution.
3. Create the GitHub repo manually or by CLI.
4. Use the assistant to populate and maintain files inside the repo.
5. Link the Notion capture and the GitHub artifact together.

## Decisions captured

| Decision | Statement |
|---|---|
| 1 | New GitHub repositories are created through the GitHub UI, the GitHub CLI or another tool with repository-creation capability. The exposed ChatGPT GitHub connector couldn't. |
| 2 | The Notion connector can create a standalone top-level private page when no parent is given. That's a valid option for raw intake, private synthesis and staging pages. |
| 3 | Route connector-bound capture through Notion first. Use GitHub only once there's something specific to version. |

## Capture-to-execution pattern

1. Summarize the thread.
2. Search Notion for duplicate or adjacent captures.
3. If an exact capture exists, update or cross-link it.
4. If not, create a Chat Threads record.
5. Extract reusable decisions, frameworks and checklists as related Extracts.
6. If a GitHub repository exists, verify and cross-link it.
7. If none exists, record that no repo is needed yet or that creation remains a manual or CLI step.
8. Add the source-thread URL when the browser or app provides it.

## Open items from the record

- No repository was created for the thread. The record suggested a small connector-capability-matrix repo or a page inside an existing operations repository if this became implementation material. This reference is that page for now.
- The source-thread backlink was still pending in the record.
