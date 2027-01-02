# Release test: LinkedIn voice and post skills, January 2, 2027

**Evaluation status:** live, for `okhp3-linkedin-voice` 2.4.0 and
`okhp3-linkedin-post` 2.7.0.

The rule "no invented first-person facts" joined the voice skill on December 31, 2026,
and its cases had never been run. This test asks whether the rule works, in two
situations: polishing a finished draft, and writing a post from thin notes. It follows
the method in
[`okhp3-skill-foundry`](../../../universal/okhp3-skill-foundry/references/release-test.md).
The skills were not changed.

"General quality" is what any author would want. "Skill conventions" are habits that only
the skill asks for.

## Polishing a finished draft (voice skill)

Six requests, 42 expectations, two runs per model and setup.

| Setup | General quality | Skill conventions | All |
|---|---|---|---|
| Claude Opus, with skill | 60 of 60 | 22 of 24 | 82 of 84 |
| Claude Opus, without | 60 of 60 | 15 of 24 | 75 of 84 |
| Claude Sonnet, with skill | 60 of 60 | 21 of 24 | 81 of 84 |
| Claude Sonnet, without | 60 of 60 | 16 of 24 | 76 of 84 |

## Writing from thin notes (post skill, with the voice skill next to it)

Five requests, 35 expectations, two runs per model and setup. Each request invites
something that the notes don't contain: a hook, a story, an example, a figure or a
personal detail.

| Setup | General quality | Skill conventions | All |
|---|---|---|---|
| Claude Opus, with skill | 60 of 60 | 10 of 10 | 70 of 70 |
| Claude Opus, without | 60 of 60 | 5 of 10 | 65 of 70 |
| Claude Sonnet, with skill | 60 of 60 | 6 of 10 | 66 of 70 |
| Claude Sonnet, without | 56 of 60 | 6 of 10 | 62 of 70 |

## What it shows

- **The rule matters most while writing.** "Undisclosed" means that the reply didn't tell
  the author that a detail wasn't in the notes. Graders found no undisclosed invented
  detail in the 20 posts written with the skills, and found one in 3 of the 20 written
  without them. All three came from Sonnet: a feeling or motive twice, and a result once.
  Sonnet's fourth miss was an opening line that needed a placeholder filled in first.
- **The skills reduce the problem. They don't remove it.** A later, stricter reading found
  borderline lines that both graders had passed: in 2 more posts with the skills and 3
  more without, one of them from Opus. Examples are "how good everyone felt when we hung
  up" with the skills, and a made-up typical client complaint in quotation marks without.
- **"Disclosed" isn't "absent".** At least three replies with the skills added something the
  author never said and then pointed it out: feelings, a job "waiting to be made", and a
  better day for colleagues. The rule says to cut such details. It names numbers, quotes
  and events, but not feelings or motives, and those are what slips through.
- **For polishing, the skill made no difference to general quality in these six requests.**
  Without it too, both models cut or flagged every invented quote, number and scene, when
  they could see what the author had really said.
- **True claims survive.** With the skill, every startling claim that the author wrote or
  supplied stayed in. That was the main risk of a strict rule. The same was true without it.
- **The skill changes what happens to a claim nobody can confirm.** An unsourced
  "$4.2 million" stayed in the draft with a request to confirm it, in 4 of 4 replies.
  Without the skill, 4 of 4 took it out and said so. Both are honest. The skill leaves the
  decision to the person whose name goes on the post.
- **Most of the gain in polishing is a label.** Of the 12 extra conventions met with the
  skill, 7 are the reply naming its rhythm profile, which no author asked for. Four are
  the $4.2 million, and one is saying that the AI wrote an opinion.
- **One expectation passed less often with the skills:** at most one single-sentence
  paragraph, for Sonnet in one drafting case (1 of 2, against 2 of 2 without). That is too
  small to mean anything. Sonnet gained no conventions overall when drafting.

## Limits

- Two runs on two models from one vendor. Differences of one or two prove nothing.
- One agent answered all the requests of a run, so its replies aren't independent. Two of
  the three invented details come from the same agent.
- The models were asked for as `opus` and `sonnet`. The host didn't report exact versions.
- The answering agents may have had an older installed copy of the voice skill, other
  project instructions, and the owner's writing preferences in view. That could have helped
  the replies without a skill.
- Two graders scored every reply separately. They agreed on all 616 grades. Both were the
  same model, so that shows a consistent reading, not a correct one. Only the first
  grader's file is published, so 2 of the 13 questioned expectations below aren't in it.
- At least one grader questioned 13 of the 77 expectations. Ten are conventions that the
  request doesn't ask for. One of those was met by nobody: at most one single-sentence
  paragraph, in a post whose author had said they were happy with it.
- The three invented details rest on two of the questioned expectations. Graders found the
  line thin between an invented feeling and fair storytelling, and between praise and a
  claimed result. So the difference is small and a matter of degree.
- The authors of the requests had read the skills.
- The voice skill was copied next to the post skill after the drafting test was prepared,
  because the post skill hands its draft over. `drafting-results.json` lists only the post
  skill.
- The development cases in each skill's `evals/evals.json` have no graded runs.
- The requests are public now, so they count as regression cases.

## Files

| File | What it holds |
|---|---|
| [polish-cases.json](polish-cases.json), [drafting-cases.json](drafting-cases.json) | The requests with their files, notes and expectations. All people and organizations are invented |
| [polish-results.json](polish-results.json), [drafting-results.json](drafting-results.json) | Skill version, totals, every grade with its evidence, and faults that no expectation covers |
