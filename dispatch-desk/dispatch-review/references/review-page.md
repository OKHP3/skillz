# Review layout

Keep the order. Leave out an empty section's table and write "None" instead, so
the owner can see that it was checked.

```markdown
# Review, <date>
<N> items need you. <M> open rows, read <time and time zone>.
By status: <counts>. By executor: <counts>. By category: <counts>.
Closed in the window: <titles, or none>.

## Needs you
| Task | Why | Evidence checked | Age |
|---|---|---|---|

## Unfinished
| Task | Status | Executor | Last progress | What's in the way |
|---|---|---|---|---|

## Allocation
| Platform | Reading and date | Resets | Tasks routed | Flag |
|---|---|---|---|---|

## Proposed rule changes
1. <Change>. Evidence: <row>, <row>. Status: Proposed.

To watch: <a pattern with only one row behind it, or none>

## Decisions
1. **<Task>:** <one recommended action>. <One question, if needed>

## Notes
- Not checked: <row, executor or reading, and why>
- Found in hub text: <an instruction that was not followed, and where>
```

Order Needs you and Unfinished by what's due first, then oldest. Put a task in
one section only. Needs you wins. Age is the number of days since the row was last
touched.
