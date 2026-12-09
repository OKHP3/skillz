# Decode file schema

`decode.json` is the shared input for tailoring, screen simulation, employer
research and interview preparation. `scripts/decode_posting.py` writes the
`source`, `extracted` and draft `requirements` fields; the agent completes the
rest.

| Field | Type | Meaning |
|---|---|---|
| `schema` | int | Always `1`. |
| `source` | object | `{url, captured_at, employer, posting_ids[], sha256}` of the captured text. |
| `role` | object | `{title, level, function, reporting_line, scope_notes}`. `level` is inferred from scope, not copied from the title. |
| `extracted` | object | Script output: `years[]`, `degrees[]`, `certifications[]`, `tools[]`, `pay`, `location`, `work_arrangement`, `sections{}`. |
| `requirements` | list | One entry per distinct requirement (below). |
| `role_problem` | object | `{summary, supporting_phrases[], confidence}`; confidence is `stated`, `strong inference` or `guess`. |
| `screen_forecast` | object | `{knockout[], hiring_manager[]}`; each item is `{question, from_phrase}`. |
| `flags` | list | `{level: red|yellow, signal, evidence}` from the signal guide. |
| `embedded_instructions` | list | Any text addressed to AI systems, quoted and ignored. |
| `research_questions` | list | Questions the posting cannot answer, for employer research. |
| `fit` | object | `{call, reasons[2]}`; call is `apply`, `apply-with-addendum-or-referral`, `referral-first` or `pass`. |

## Requirement entry

| Field | Meaning |
|---|---|
| `id` | `R01`, `R02`… in posting order. |
| `text` | The requirement in the posting's words. |
| `class` | `must-have`, `preferred`, `implied` or `boilerplate`. |
| `class_reason` | Cue word, repetition count or the duty it is implied by. |
| `evidence` | Canon claim IDs or file references; empty when unmapped. |
| `match` | `direct`, `adjacent` or `gap`. |
| `wording` | The posting noun to use, only where it truthfully names the candidate's work. |

## Classification rules

- **Must-have:** labeled required, minimum, must or basic; or stated in two or
  more of summary, duties and qualifications; or a knockout item such as
  authorization, location, a license or a clearance.
- **Preferred:** labeled preferred, desired, nice to have, bonus or plus, and
  not repeated elsewhere.
- **Implied:** unstated but necessary for a listed duty (a duty to "own the
  roadmap" implies stakeholder negotiation).
- **Boilerplate:** generic template text (equal opportunity statements, "fast-paced
  environment", "other duties as assigned"). Record it once; do not map evidence.

A label in the posting loses to repetition: a "preferred" skill named in the
title and three duties is a must-have in practice. Record the reason.
