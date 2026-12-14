# Balancing a saved queue

Start with a dated handoff and the reconciled claims for its openings. Treat
tracker labels as observations. Use the following three checks separately.

1. For each snapshot, compare the displayed badge with unique visible listing
   keys in the same filter, account and window. Report the signed difference,
   any unkeyed observations and inaccessible pages. A gap is a coverage issue.
   Equal counts alone cannot establish completeness. Report investigations of
   badge gaps, unkeyed rows and unlinked ads separately from linked-role actions.
   Never mint a listing key from a row number, title or example identifier.
2. Across snapshots, count distinct listing keys once. Link each to one
   verified candidate, employer and requisition key or leave it unlinked.
   Count new roles on first appearance. A repost or transfer of ownership
   does not add a role. Preserve first-seen order when requested, including
   within pages. If a listing maps ambiguously, keep it outside exact totals.
3. For each linked role, use employer evidence for the requested scope.
   Confirmed means at least one verified submission. Preserve every attempt
   separately, including Quick and Full milestones. Without a verified
   submission, classify competing or uncertain evidence as unresolved,
   a supported final stop as closed without submission, and an established
   open step as pending. Missing evidence alone is unresolved.

Reconcile the four buckets to distinct linked roles. Verify membership by
key against the source even if totals balance. Then list open actions and
owners independently, including a full form after a confirmed first step,
an unresolved attempt needing verification, or a hold with a return trigger.
Preserve other owners' pending work in the total. A direct receipt can suppress
a repeat without establishing a submission to an agency. Use the inventory
audit for counts of confirmed application attempts by disposition.

## Optional local arithmetic check

From the package directory, pipe one private JSON object to the command below.
Use stable opaque keys without personal details and supply only reconciled values.
Use one fixed crosswalk for all snapshots. Preserve the original map separately
when later evidence changes it. The checker writes
a JSON result to standard output. Invalid input exits 2. It does not open files,
resolve identities, interpret original evidence or authorize a retry.

~~~sh
python3 scripts/balance_queue.py --help
~~~

~~~json
{
  "snapshots": [
    {"badge": 4, "visible": ["ad1", "ad2", "ad3"]},
    {"badge": null, "visible": ["ad4", "ad2"]}
  ],
  "links": {"ad1": "X", "ad2": "Y", "ad3": "X", "ad4": null},
  "roles": {"X": "confirmed", "Y": "pending"},
  "actions": [{"role": "Y", "owner": "team2", "task": "check-draft"}]
}
~~~

Order snapshots chronologically. Each visible key must have an explicit
link or null. Supply exactly the linked role keys. Use confirmed, pending,
closed_without_submission or unresolved. Each pending or unresolved role
needs an action. Use unknown for a missing owner. Repeat observations are
safe. Each task key denotes one distinct action per role, including its
route or attempt when necessary. A change in ownership replaces the current
assignment in the input. Store prior assignments privately in the handoff.
Compare the returned role lists with the independently reviewed evidence.
