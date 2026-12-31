# Handoff packet

Put this in the row's Handoff log. It should let the receiver start without the
old conversation.

```markdown
### Handoff <date>: <from> to <to> (<the name the owner uses for it>)
**Reason:** capacity | capability | access | preference | not given
**Goal:** <one sentence>
**Done when**
- <check>: met, <evidence>
- <check>: open
**Finished so far:** <what, with evidence links>
**Next action:** <one step that starts with a verb, exact enough to start>
**Constraints:** <limits, decisions already made, what was ruled out and why>
**Gates:** <copied from the row as it stands>
**Files and links:** <name and where it lives>
**Releasing chat:** <link or title, or not recorded>
**Open questions:** <or none>

**Read-back (receiver, own words):** <goal, next action, its gates, one risk>
**Receiver's hub access:** <read and write, read only, or none>
**Match (coordinator):** yes | no, <difference>
```

## Before you release

- Could someone start the next action from this page alone?
- Does every "met" have evidence that opens for the receiver?
- Are the gates the same as the row's?
- Is anything secret in here? Take it out and say where it lives.

The reason is about the releasing side. "Access" means that the releasing executor
lacks it, not that the receiver can't open the hub.

After an answer, the coordinator fills in the last three lines. Keep an earlier
read-back that didn't count, and add the new one under it.

## Checking a read-back

| The receiver writes | Result |
|---|---|
| The same goal and next action in different words, with a real risk | Match |
| The packet's own sentences | Ask again. Copying doesn't show it was understood |
| A next action that is broader, later or different | Mismatch |
| No mention of a gate the next action runs into | Mismatch |
| No mention of a gate that this next action doesn't reach | Still a match |
| No goal, or no risk | Ask again for the missing part |
| A Status or Current executor that the row doesn't show | It read an old copy or the wrong page. Ask again |
