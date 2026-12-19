# Fact ledger schema

The ledger is a private, generated projection of a candidate's evidence canon
(see `okhp3-career-evidence-canon`). It exists so a script can check what a human
already decided. It is never the source of a new fact.

| Key | Type | Purpose |
|---|---|---|
| `ledger_version` | date string | Bump whenever the canon changes a fact the ledger encodes. |
| `source_of_truth` | string | Where the canon lives. The canon wins on any disagreement. |
| `contact` | object | `phone`, `email`, `linkedin`, `portfolio_patterns` (regex list). |
| `restricted_disclosures` | list | Each item: `id`, `name`, `terms`, `allowed_target_patterns`, `why`. Terms block unless the target matches a pattern or the candidate approves the `id` for this application. |
| `hard_gates` | list | `{id, name, pattern, why}` regex gates, plus the specials `restricted_disclosures` and `contact`. |
| `soft_checks` | list | `{id, name, pattern, penalty}` with optional `context` (must match somewhere), `unless` (skip when it matches), `per_hit`, `cap`, and `dimension` (`fact` default, or `voice`). A penalty of 0 makes an info-only finding. |
| `replacements` | list | Mechanical fixes used by corpus perfection: `{id, name, pattern, replacement}` with optional paragraph `context` and `unless_anywhere`. Only encode fixes the candidate has confirmed. A replacement must be idempotent: its pattern must not match its own output (use a lookbehind such as `(?<!formerly )`), or the fix is skipped and reported. |
| `todo_patterns` | list | `{name, pattern}` prompts for a human-quality rewrite. |
| `canonical_metrics` | list | `{id, label, pattern}` for the verified numbers the candidate wants to lead with. |
| `honest_scoping_markers` | list | Phrases that keep maturity accurate (pilot, prototype, proposed, synthetic, read-only). |
| `owner_confirmed_numbers` | list of strings | Numbers the candidate confirmed that are not yet in a master file. |
| `allowed_number_sources` | list of paths | Files, relative to `--career-root`, whose numbers count as verified. |
| `gold_references`, `master_reference` | paths | Benchmarks for calibration; the master is graded leniently. |
| `min_words` | integer | Skip fragments shorter than this in catalog mode (default 150). |

## Writing good rules

- Encode **decisions**, not guesses: a date the candidate settled, a name form
  they chose, a disclosure boundary they set.
- Prefer a soft check with context over a blunt hard gate when the same word is
  sometimes right.
- Use the `why` field. The next person to edit the ledger needs the reason.
- Keep personal circumstances of third parties out of the ledger entirely.
- Encode understatement as well as overstatement. A soft check can catch a
  tenure or span smaller than the canonical figure, the same way a date check
  catches a wrong end date.
- Leave counts of public artifacts out of `owner_confirmed_numbers` when they
  grow over time. Recount them from the live source at send time instead.
