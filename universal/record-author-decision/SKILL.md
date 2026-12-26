---
name: record-author-decision
description: Turn a question, option set, or discussion into a decision memo with options, trade-offs, one clear recommendation, risks, and next actions, or record a decision already made. Use for "should I", "which option", "help me decide", or "write up the decision".
license: MIT
metadata:
  author: Jamie Hill (OverKill Hill P³)
  version: "0.1.0"
  maturity: draftable
  category: universal
  publisher: okhp3
  family: universal
  origin: okhp3/skillz
  homepage: https://overkillhill.com
  author-github: https://github.com/OKHP3
  in_scope: "Decision memos and decision records drafted from supplied or researched material, in any chat or agent host."
  out_of_scope: "Declaring a decision final on the user's behalf, or legal, financial, or medical sign-off."
---

# Decision Memo

**OverKill Hill P³** · [overkillhill.com](https://overkillhill.com) · [github.com/OKHP3](https://github.com/OKHP3)

A recommendation with a winner, not three equally valid options.

## Modes

- **Decide:** the user has not chosen. Produce the full memo and recommend.
- **Record:** the user has chosen. Record what was decided, why, and what
  follows. Do not re-argue the choice.

Pick the mode from the request. Ask one question only if the mode or the
decision itself is unclear.

## Procedure

1. State the decision in one line and the constraint that matters most
   (cost, time, risk, reversibility).
2. Gather facts. Use what the user supplied first. If an option depends on a
   changeable fact (price, version, availability), check it with whatever web
   or document search this host offers. With no search tool, label the fact
   `unverified`. Never claim a search that did not run.
3. Build two to four real options. Include "do nothing" only when it is viable.
4. Compare on the criteria that decide this, not a generic list.
5. Recommend one option and say why it wins on the deciding constraint.
6. Name the risks of the recommendation and one mitigation each.
7. Label assumptions as assumptions.

## Output: Decide mode

```text
Executive summary: 5-8 bullets, recommendation included

Options
| Option | Upside | Downside | Cost/effort |

Recommendation: <option>, because <deciding reason>

Risks and mitigations
- <risk> -> <mitigation>

Next actions
- [ ] <action>

Follow-ups worth doing: 2-5 items that would improve the decision
```

## Output: Record mode

```text
Decision: <statement> | Status: decided | Date: <date or unknown>
Context: <why now>
Alternatives considered: <option -> why not>
Rationale: <supported reasons>
Consequences and follow-ups: <action, owner if known>
Open questions: <unresolved>
```

## Never

- Hedge the recommendation into a tie.
- Present an assumption or unverified figure as fact.
- Claim legal, financial, medical, or compliance approval.

## About

Built by [Jamie Hill](https://overkillhill.com) · [OverKill Hill P³](https://overkillhill.com)
Published at [github.com/OKHP3](https://github.com/OKHP3)
Part of the [OKHP3/skillz](https://github.com/OKHP3/skillz) Agent Skill library.
MIT License -- free to use, fork, and adapt. A nod to the source is appreciated.
