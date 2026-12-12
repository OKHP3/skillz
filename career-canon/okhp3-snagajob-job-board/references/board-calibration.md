# Board calibration

A board-neutral probe set. Run it before the first scan on any job board and
again when results drift. Each probe takes a few read-only calls and produces
one line on a dated calibration sheet kept in the candidate's private
workspace. Probes never sign in, save, apply or message.

| Probe | How | Record |
|---|---|---|
| Location format | Search the same short query with a ZIP and with "City, ST". Compare any resolved-location field and the distances returned. | The format that resolves correctly |
| Radius ceiling | Request a radius above the expected limit and read the error or the clamp. | Maximum radius |
| Query length | Run a one-word, a three-word and an eight-word query for the same role. Count relevant titles in the first page of each. | Best query length and the drop-off point |
| Keyword scope | Use a word that appears in employer names (for example "solutions" or "group"). Check whether matches come from titles, employer names or body text. | Fields the keyword searches |
| Relevance vs count | Compare the total count for a specific query with a blank query in the same radius. | Whether counts mean relevance or just radius |
| Pay reliability | Collect headline pay for ten professional postings. Flag bands that repeat across unrelated employers and hourly bands on salaried titles. Compare with pay stated in the text. | Placeholder bands and when headline pay can be used |
| Location truth | For five postings, compare listed location with the work location in the text, including remote roles. | Whether listed location can be trusted |
| Reposts | Search the same query a few days apart. Match employer plus requisition across different IDs. | Dedupe key |
| Apply path | Count postings by apply path (board-native, employer redirect, unknown). | Share that can be applied to on the board |
| Freshness | Compare posted dates, expiry fields and whether detail pages still open. | Fields that are reliable for freshness |
| Noise classes | Note recurring junk (staffing posts without a client, gig work, clearance roles, title collisions). | Junk filters for the criteria file |

## Drift triggers

Re-run the probes when any of these happens: a scan returns no keepers for a
week after previously finding some, a probe's recorded format starts failing,
the integration's tool list changes, or a fact in the board's reference file is
contradicted by a live page.

## Output

A calibration sheet line reads: date, board, probe, result, evidence (call or
page), and the criteria-file setting it changed. Board-specific findings worth
keeping across candidates go into that board's reference file with an evidence
label. Candidate-specific settings stay in the private criteria file.
