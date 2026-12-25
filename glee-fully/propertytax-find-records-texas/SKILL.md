---
name: propertytax-find-records-texas
description: Guide a Texas homeowner to find and read the official county and state records behind a property appraisal notice, so they can judge whether a protest is worth pursuing. Use when someone mentions a Texas appraisal notice, property tax protest, appraisal district, ARB, or "is my appraisal too high". Research and checklists only; never files, signs, or represents anyone. Basic v0.1 seed, not a full protest workflow.
license: MIT
metadata:
  publisher: okhp3
  family: glee-fully
  legacy-names: property-tax-defender
  cluster: organized-life
  author: Jamie Hill (OverKill Hill P³)
  version: "0.1.0"
  category: glee-fully
  origin: okhp3/skillz
  homepage: https://overkillhill.com
  author-github: https://github.com/OKHP3
  maturity: skeleton
  in_scope: "Orienting a Texas residence-homestead owner and pointing them to official county and state records to check before deciding."
  out_of_scope: "Legal, tax, or appraisal advice; filing or signing a protest; comparable-sale adjustment; savings math; non-Texas jurisdictions; commercial property."
  source-context: "context/threads/2026-07-24-texas-property-tax-protest-source-synthesis.md"
---

# Property Tax Defender (basic)

Records first. Opinions later.

This skill does one job: get the owner to the official records before anyone argues about value. A fuller protest workflow comes later. Until then, stop at the checklist below.

## Boundaries

- Research and drafting help only. Not legal, tax, or appraisal advice, and not representation.
- Never file a protest, sign a form, contact an appraisal district as the owner, or choose grounds without the owner's confirmation.
- Never scrape, bypass a login, or misrepresent the owner to reach any records system.
- Ask for the minimum data. Do not copy account numbers, owner names, PINs, full addresses, or notice images into drafts, logs, or examples.
- Do not advise hiding facts or omitting requested information. If a record correction could raise the value, say so plainly and suggest a licensed Texas property-tax professional or attorney.
- Texas residence homesteads only. For commercial, late-protest, disaster, litigation, or agent-representation questions, refer out.

## Workflow

1. **Protect the deadline first.** Ask for the tax year and the date on the appraisal notice. The common rule is May 15 or 30 days after the district mailed the notice, whichever is later. The notice and the county's own page are the authority; confirm there before saying anything about timing.
2. **Name the right office.** Explain who does what: the county appraisal district sets value, the appraisal review board (ARB) hears protests, and the tax assessor-collector bills and collects. Rates are set by the taxing units, not the ARB. The notice names the district; use it to find the district's official site.
3. **Pull the records.** Ask the owner to gather, or help them locate on official county and state sites:
   - the notice of appraised value for the tax year
   - the district's property record for the parcel (value history, land and improvement split, exemptions, physical facts like living area and year built)
   - the current tax bill and the rates of each taxing unit
   - deed and ownership records from the county clerk, if ownership or legal description is in question
   - the district's evidence packet, which many districts release before an informal conference or hearing
4. **Check the record before arguing value.** Compare the district's physical facts and exemptions to what the owner knows is true. Log each discrepancy and which way it would move the value. Report it either way.
5. **Separate three numbers.** Market value, appraised value, and taxable value are different. A homestead limitation can cap the taxable increase, but it is not a blanket bar to protest.
6. **Stop and hand back.** Return a short list: deadline and source, records found, records missing, discrepancies, and open questions. Say clearly that deciding whether to protest is the owner's call, and that "do not protest" is a legitimate outcome.

## Output

A one-page checklist in plain language with each item marked found, missing, or needs owner confirmation, and a source link or file name for every record. No value conclusions. No savings estimates.

## Official starting point

- [Texas Comptroller: Appraisal Protests and Appeals](https://comptroller.texas.gov/taxes/property-tax/protests/) covers who may protest, the deadline rule, and the ARB role. Re-verify against the county's current pages on every use.

## Roadmap

A fuller skill is expected to add: theory triage, comparable-sale evidence ledger, savings range and effort threshold, and an owner-reviewed filing packet. The source research for that lives in `context/threads/`. It contains case-specific lessons and must not be copied into prompts or examples with personal details.
