---
family: dispatch-desk
display_name: Dispatch Desk
skill_count: 5
generated_by: okhp3-skill-cataloger v1.9.0
---

# dispatch-desk

**Status: draftable.** All five packages are early drafts. Their cases are synthetic
and have not been run as a benchmark. On December 30, 2026, one supervised pilot
carried a made-up task through Capture, Route, Claim and Handoff on a live Notion
hub, from Claude to ChatGPT. The handoff worked, and its findings are in 0.1.3.
On January 1, 2027, the five skills answered 10 new requests in a small
[release test](../docs/skill-release-tests/dispatch-desk-2027-01-01/README.md).

## How the skills fit together

The hub owns the task list. No assistant does. Each skill acts for one role, and
an executor never closes a task. Outside acts (send, publish, pay, submit, sign
or delete) wait for the owner's yes.

| Skill | Step | Run by | Leaves the row at |
|---|---|---|---|
| `dispatch-capture` | Write it down once | Owner or coordinator | Inbox |
| `dispatch-route` | Choose who does the next action | Coordinator | Next, or Now on the owner's yes |
| `dispatch-claim` | Do it and report | Any executor | Now, Waiting or Ready to verify |
| `dispatch-handoff` | Move live work to another executor | Releasing executor, receiver, coordinator | Handoff pending, then Now |
| `dispatch-review` | Find what's unfinished and what to change | Coordinator | Unchanged |

Two pages hold the shared rules: [the hub contract](docs/hub-contract.md) (fields,
statuses, roles and gates) and [the Dispatch card](docs/dispatch-card.md) (text
formats for an assistant that can't write to the hub). Each skill carries an
identical copy, so it works when it's installed alone. After editing either page,
run this from the repository root:

```bash
node scripts/sync-dispatch-contract.mjs --write
```

## Quickstart

1. Install the skills. In Claude Code:

   ```text
   /plugin marketplace add OKHP3/skillz
   /plugin install dispatch-desk@okhp3-skillz
   ```

   In Codex:

   ```bash
   codex plugin marketplace add OKHP3/skillz
   codex plugin add dispatch-desk@okhp3-skillz
   ```

   In the Claude app, add `OKHP3/skillz` as a plugin marketplace and install
   dispatch-desk. For a host that reads skill folders, copy the five
   `dispatch-*` folders into its skills directory.
2. Create one database with the fields marked "Must exist" in the hub contract,
   and a routing rules page with your roster and one row per category. In the
   roster, give each assistant the name you call it and where you open it.
3. Connect the assistant to the hub, for example with a Notion connector. An
   assistant that can't connect works from a pasted Dispatch card.
4. Try one small task end to end: capture it, route it, claim it, hand it to a
   second assistant, read it back, mark it Ready to verify and close it.

## Host support

| Host | Install | State |
|---|---|---|
| Claude Code | Plugin | Installs from a local copy, five skills found |
| Codex CLI | Plugin | Installs from a local copy, five skills listed in its prompt |
| Hosts that the `skills` installer supports | `npx skills add OKHP3/skillz --skill dispatch-claim` | Lists all five from a local copy. Not installed |
| Claude app | Plugin marketplace | Not tested |
| ChatGPT | Skill upload, or paste a skill's text into a project | Not tested |
| Local agents | Skill folders on disk | Not tested |
| Assistants with no skill support | None | Dispatch card. One pilot in ChatGPT, which also read and edited the hub through its Notion connection |

There's no portable Agent Plugins manifest (a plugin.json at the plugin's root).
That format finds skills only inside a folder named skills, and this library keeps
each skill directly under its family.

## Neighbors

- `universal/okhp3-token-aware-routing` plans which tool does which stage of a
  build. `dispatch-route` picks the executor for one row's next action.
- `universal/okhp3-task-resumption` finds and restarts an interrupted task inside
  its own host. `dispatch-handoff` moves a task between hosts.
- `context-extraction/okhp3-session-handoff` carries a conversation's context
  forward. `dispatch-handoff` also transfers who holds the work.
- `notion/okhp3-notion-row-write` covers the mechanics of writing Notion rows.

<!-- FAMILY_SUMMARY_START -->
Five skills that let several AI assistants, local agents and people share one personal task
hub: capture a task, route it, claim it, hand it off and review what's left unfinished.
<!-- FAMILY_SUMMARY_END -->

## Skills (5)

<!-- FAMILY_INVENTORY_START -->
*5 skills*

| Skill | Description | Version |
|---|---|---|
| [dispatch-capture](dispatch-capture/SKILL.md) | Capture a task, idea or unfinished thread into a personal task hub as one row with a goal, done-w... | 0.1.2 |
| [dispatch-claim](dispatch-claim/SKILL.md) | Claim and work an assigned task from a personal task hub, then report progress, blockers and evid... | 0.1.3 |
| [dispatch-handoff](dispatch-handoff/SKILL.md) | Hand a task off between AI platforms, local agents or people through a personal task hub: checkpo... | 0.1.3 |
| [dispatch-review](dispatch-review/SKILL.md) | Review a personal task hub for unfinished, stale, waiting and ready-to-close work, check routing ... | 0.1.2 |
| [dispatch-route](dispatch-route/SKILL.md) | Route a captured task to an executor by category, capability tier and access, local or free first... | 0.1.3 |
<!-- FAMILY_INVENTORY_END -->
