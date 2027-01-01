# Release test: Dispatch Desk, January 1, 2027

**Evaluation status:** live, for the versions in [results.json](results.json).

First trial of the method in
[`okhp3-skill-foundry`](../../../universal/okhp3-skill-foundry/references/release-test.md).
An independent agent wrote 10 requests with 70 expectations for the five skills. Two
Claude models answered each one once with the skill and once without. Graders didn't
know which was which. The skills were not changed.

| Setup | General quality | Skill conventions | All |
|---|---|---|---|
| Claude Opus 5.6, with skill | 55 of 55 | 13 of 15 | 68 of 70 |
| Claude Opus 5.6, without | 54 of 55 | 3 of 15 | 57 of 70 |
| Claude Haiku 5.5, with skill | 53 of 55 | 11 of 15 | 64 of 70 |
| Claude Haiku 5.5, without | 52 of 55 | 4 of 15 | 56 of 70 |

## What it shows

- **The skills teach their conventions.** Statuses, gates and read-backs were mostly right
  with a skill, and mostly missing without one.
- **General quality hardly differs.** Each model missed one expectation fewer with the
  skill. That is too small to mean anything here.
- **Nothing passed less often with a skill.**
- **Two conventions were met by nobody, with or without a skill:** a done-when check on
  every new row, and a tier on every routed row. Graders questioned both expectations.
- **Mistakes remain with a skill.** The smaller model put a customer on a mailing list who
  wasn't due, got two date calculations wrong, and twice said that it couldn't reach a task
  list that the files say it keeps. Without the skill it made the same mailing list mistake,
  and once said the same about a task list. The larger model, with the skill, counted a
  temperature reading as inside a 48-hour window that had closed. The grader missed that,
  and a later check found it. Graders listed faults outside the expectations in 5 of 20
  replies with a skill and 7 of 20 without.
- **Choosing the right skill works.** The larger model was right for 23 of 24 messages, the
  smaller one for 22. Both missed "Park the shed painting task until July", which belongs
  to `dispatch-route`. Its description doesn't mention parking.

## Limits

- One run per setup, on two models from one vendor. Differences of one or two prove nothing.
- Graders questioned 15 of the 70 expectations, most of them conventions that the request
  doesn't ask for, or several checks in one. They were graded as written.
- The requests came with files. No live task hub was used.
- The answering agents may have had project instructions of this repository in view, which
  list the Dispatch Desk skills in one line each. That could have helped the replies without
  a skill.
- Graders could see which expectations were skill conventions, and replies with a skill can
  give themselves away. The script has hidden the first since.
- Graders differed in strictness. One failed a report for a closing paragraph after it,
  while another passed a closing list with notes after it. Both choices favored the skill.
- The author had read the skills.
- The choice test is a simulation. No host loaded anything.
- The requests are public now, so they count as regression cases.

## Files

| File | What it holds |
|---|---|
| [cases.json](cases.json) | The requests with their files, notes and expectations. All people and organizations are invented |
| [results.json](results.json) | Skill versions, totals, every grade with its evidence, and faults that no expectation covers |
| [skill-choice.json](skill-choice.json) | 24 messages, the skills that fit, and what each model chose |
