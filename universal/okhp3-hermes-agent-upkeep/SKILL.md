---
name: okhp3-hermes-agent-upkeep
description: Check, update, verify, repair or roll back a self-hosted Nous Hermes Agent on macOS that runs on a local Ollama model, and keep its model and settings to the owner's standard. Use for Hermes updates, errors, health checks or a local model change.
license: MIT
metadata:
  author: Jamie Hill (OverKill Hill P³)
  version: "0.1.1"
  maturity: draftable
  category: universal
  origin: okhp3/skillz
  homepage: https://overkillhill.com
  author-github: https://github.com/OKHP3
  in_scope: "Version checks, updates, verification, settings drift, local model changes, rollback and troubleshooting for Hermes Agent on one Mac."
  out_of_scope: "Other stack components (use okhp3-local-ai-stack-upgrade), sign-ins, and connecting chat platforms."
---

# okhp3-hermes-agent-upkeep

**OverKill Hill P³** · [overkillhill.com](https://overkillhill.com) · [github.com/OKHP3](https://github.com/OKHP3)

Keep Hermes Agent current and working on one Mac. For Open WebUI, Ollama, LM Studio, Qdrant, SearXNG, OpenClaw or Tailscale, use `okhp3-local-ai-stack-upgrade`.

## Safety rules

1. Begin with read-only checks. Change one component at a time after the owner approves the affected installation and services.
2. The owner handles sign-in, copying and restoring installed configuration, and any backup that contains sign-in material. Use targeted CLI queries for approved, non-sensitive values. Record only redacted diagnostics and backup completion.
3. Keep interactive approvals and `skills.write_approval: true` throughout upkeep. Skills in shared folders can be edited by Hermes.
4. Use the standard graceful updater. Wait for the owner's running work to finish before updating or restarting services.
5. Keep chat connections outside this maintenance workflow. The separate setup requires an explicit owner decision, a user allowlist and an isolated terminal (`terminal.backend: docker`).
6. Preserve the installed Hermes home and its existing permissions. It holds memory, sessions, skills and sign-ins.

## Find the setup first

- Confirm the install type, version and gateway: `hermes --version`, `hermes gateway status`.
- Read the main model from `hermes config get model.default`. Don't assume a model name; the owner may have changed it.
- Look for the owner's own setup scripts and notes. Prefer them over hand edits.
- If your shell is not on the Mac itself, give the owner the commands and read back the results.

## Update

1. **Check.** `hermes update --check`, plus any settings that drifted from the owner's standard.
2. **Read the [release notes](https://github.com/NousResearch/hermes-agent/releases)** for every version in between. Flag config migrations, removed settings, and changes to approvals, sign-in or the custom model provider. Report before changing anything.
3. **Prepare.** Check the local help and show the owner the scope from `hermes update --plan` when available. The owner runs and secures their backup using the [Hermes backup documentation](https://github.com/NousResearch/hermes-agent/blob/main/apps/docs/content/en/reference/cli-commands.md#hermes-backup). The quick snapshot includes sign-in material. Record only the owner's confirmation that the backup completed.
4. **Update.** Wait for owner approval covering the target installation and affected services. Ask the owner to quit the Hermes app. Use the update procedure for the installation type confirmed by the plan.
5. **Verify.** Check that the gateway runs, the approved settings and interactive approvals are intact, and web search works. Confirm that any Hermes or Ollama listener for this local setup binds only to loopback. Have the model use its terminal tool to read a random code from a temporary test file. Then review `hermes doctor`.
6. **Check the fallback** if one is set: `hermes fallback check`.
7. **Record** the version before and after, the result, and anything odd.

## Change the local model

A replacement must support tool calls, serve at least 64,000 tokens of context, and run fully on the GPU. Compare it with the current model using an owner-approved synthetic task on the local endpoint. After the owner confirms the backup and approves the switch, update the model.default, model.context_length and model.ollama_num_ctx settings together. Set the context values to match the window Ollama actually serves. Restart the gateway and run the verify step. Have the owner restore the saved configuration if verification fails.

## Roll back

For a bad settings change, have the owner restore the saved configuration before restarting the approved gateway.

For a bad version, confirm the recovery procedure against the [Hermes update reference](https://github.com/NousResearch/hermes-agent/blob/main/apps/docs/content/en/reference/cli-commands.md#hermes-update) for the installation type. A source checkout can use the steps below. The owner handles restoring any snapshot that contains sign-in material. Preserve sessions created after the snapshot before the owner restores it.

1. `hermes gateway stop`
2. Check out the previous release tag in the managed source folder and reinstall dependencies as the docs describe.
3. Have the owner restore the pre-update snapshot or full backup when a state restore is necessary.
4. `hermes gateway start`, then verify.

## Troubleshooting

| Symptom | Look at |
|---|---|
| Model rejected, or forgets quickly | Context below 64,000. `ollama ps` shows the size in use |
| Very slow | `ollama ps` not at 100% GPU. Unload other large models |
| Falls back to a cloud model | Ollama down or model missing: `ollama list` |
| Cloud sign-in unavailable | The owner signs in again with `hermes auth add` |
| Web search fails with 403 | Check whether SearXNG still permits JSON responses |
| Gateway not running after a restart | FileVault needs a login first. Then `hermes gateway status` and the gateway error log |
| Update stopped partway | Run the approved diagnostic and record a redacted update error summary |

## Report

One-sentence outcome, then a table: Component, Before, After, Result, Rollback. Then what the owner will notice, anything deferred with the reason, and the next action.

## Validation and known limits

Development cases are in [the evaluation specification](./evals/evals.json). They have not
been run. Version 0.1.1 is draftable. The skill was written from one working macOS
setup on Hermes Agent 1.0.8, and no update or rollback has been carried out by
following it. Commands and settings change between releases, so check them
against `hermes --help` and the current Hermes docs before acting.

## About

Built by [Jamie Hill](https://overkillhill.com) · [OverKill Hill P³](https://overkillhill.com)
Published at [github.com/OKHP3](https://github.com/OKHP3)
Part of the [OKHP3/skillz](https://github.com/OKHP3/skillz) Agent Skill library.
MIT License -- free to use, fork, and adapt. A nod to the source is appreciated.
