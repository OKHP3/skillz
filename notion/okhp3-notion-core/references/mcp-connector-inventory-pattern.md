# MCP Connector Inventory and Registry Pattern

This reference preserves the pattern for keeping an inventory of the MCP servers available in an assistant session, and the capture loop that recorded it. Load it when auditing which connectors a session can reach, or when designing a private registry of connector endpoints.

Source: private Notion capture record (title only): "Claude MCP Tool Inventory + Endpoint URL Registry". Claude session on a personal account, 2026-06-15, status Inbox.

**Redaction.** The original record is mostly a table of endpoint URLs. Every endpoint URL, host and path has been removed here, along with any account, tenant or connector identifier. What remains is the inventory shape, the registry pattern and the capture loop. Endpoint values belong in a private registry, never in this public library.

## Inventory as recorded on 2026-06-15

Eleven MCP servers were connected in that session: office and mail suites, documentation, a notes workspace, source control, diagramming, a developer platform and a few consumer services. This is a point-in-time snapshot of one account, not a recommendation or a current list. Vendor names are left out on purpose, because a personal connector list says more about the account owner than the pattern needs.

Context notes from the record, generalized:

- The office-suite connector was on the personal account. Work tenants stay separate under a strict personal and work boundary.
- The notes-workspace connection was live and pointed at the personal workspace.
- Source control had no endpoint exposed in session context. Its tools came through the deferred tool registry.
- The deferred catalog held 16 Notion tools and 41 GitHub tools, all loadable on demand through tool search.

## Operational notes

- All recorded endpoints were SSE or streamable HTTP.
- The record notes these endpoints could be used in the `mcp_servers` parameter of Claude-powered artifacts.
- Use from outside the session (Claude Code, local model scripts, a local orchestration layer) is possible but needs auth handled on the caller side.
- Inferred: connector endpoints and tool counts change. Re-inventory from the live session rather than trusting a stored list.

## Registry pattern

Keep a private registry with one row per connector:

| Field | Purpose |
|---|---|
| Server | Vendor or service name |
| Purpose | What the session uses it for |
| Transport | SSE or streamable HTTP |
| Endpoint | Private value; never published |
| Exposure | Direct endpoint or deferred tool registry |
| Tool count | From the deferred catalog, if known |
| Account lane | Personal or work, so lanes never blend |
| Auth note | What a caller outside the session must supply |
| Observed on | Date of the inventory |

Pair it with the Connector Scope Test in `connector-container-boundary.md`: the registry says what's connected; the scope test says what each connector can actually create or change.

## Capture loop the session demonstrated

The thread was itself a run of the capture loop: Claude as the synthesis layer, Notion as documentarian and router.

1. Generate a full thread summary.
2. Open the Notion intake page and review existing content.
3. Decide whether the thread was already captured.
4. If new, create a page and register it in Chat Threads.
5. If it exists, check for a GitHub link and confirm the content is recorded there.
6. Add a backlink to the conversation from Notion or GitHub.

Finding: no prior capture of the inventory existed. The nearest entry, the 2026-06-14 connector boundary capture, covered a different subject. The backlink stayed a manual step because the session can't read its own chat URL. See the capture-and-route protocol reference in `okhp3-notion-capture-router` for the full protocol.

## Extracts the record identified (not created)

| Extract | Type | Confidence |
|---|---|---|
| Claude Session MCP Endpoint URL Registry (June 2026) | Definition | High |
| mcp_servers Parameter Pattern for Claude Artifacts | Prompt | High |
| Deferred Tool Registry: Notion (16 tools) and GitHub (41 tools) | Research Finding | High |
| Claude Capture-to-Notion Loop Protocol | Framework | High |

The first of these stays private by design. The other three are covered in this file.
