# Answer bank schema

The bank is private to the candidate. Everything below is synthetic.

## Entry fields

| Field | Meaning |
|---|---|
| `id` | Stable key, kebab case |
| `question` | Canonical wording |
| `variants` | Other wordings seen on forms |
| `answer` | The candidate's answer, in their words |
| `class` | ordinary, constraint, history, compensation, attestation or self-id |
| `scope` | all-forms, one employer, or one kind of role |
| `source` | Where the candidate said it (message, form they completed, call notes they approved) |
| `stated_on` | Date the candidate said it |
| `review_after` | Date after which the agent asks again before using it |
| `notes` | Conditions, such as "only if relocation is fully paid" |

Never-stored items have no entry. The bank records only that the candidate
types them: `{ "id": "government-id", "class": "never-stored" }`.

## Synthetic example

```yaml
- id: relocation
  question: Are you willing to relocate?
  variants:
    - Can you work from our office in another city?
    - Is this location acceptable to you?
  answer: "Only if relocation is fully paid; otherwise I work in my home metro."
  class: constraint
  scope: all-forms
  source: candidate message
  stated_on: 2026-11-02
  review_after: 2027-02-02
  notes: Treat a posting outside the home metro as unknown until relocation terms are known.

- id: travel
  question: What percentage of travel can you accept?
  variants:
    - Are you able to travel up to 25%?
  answer: "Up to 20% overnight travel."
  class: constraint
  scope: all-forms
  source: candidate message
  stated_on: 2026-11-02
  review_after: 2027-02-02
  notes: A posting's "under 25%" is unknown against this cap, not a pass.

- id: work-authorization
  question: Are you legally authorized to work in this country?
  answer: "Yes."
  class: attestation
  scope: all-forms
  source: candidate message
  stated_on: 2026-10-15
  review_after: 2027-10-15
  notes: Prefill only; the candidate confirms on every form.

- id: voluntary-self-id
  question: Voluntary self-identification
  answer: "Candidate completes these themselves."
  class: self-id
  scope: all-forms
  source: candidate message
  stated_on: 2026-10-15
  review_after: 2027-10-15
```

## Mapping record

```text
Form: Northwind Distribution, REQ-10421, step "Application Questions"
Question                               | Proposed | Class       | Entry              | Action
Willing to relocate to the plant city? | Only if relocation is fully paid | constraint | relocation (reworded) | none
Travel up to 25%?                      | Up to 20% overnight | constraint | travel (exact) | ask: posting cap differs
Authorized to work?                    | Yes      | attestation | work-authorization | candidate confirms
Previously employed by Northwind?      | (blank)  | attestation | none               | ask
Desired salary                         | (blank)  | compensation | none for this form | candidate types
```
