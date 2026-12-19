# Rubric (scorer 2026-12-19.1)

| Dimension | Points | How it is scored |
|---|---|---|
| Hard gates | Pass or block | Ledger `hard_gates`: banned patterns, restricted disclosures for targets that do not allow them, claims that mix employers the candidate keeps separate, and contact details that do not match. Any hit is **Blocked** regardless of score. |
| Fact accuracy and currency | 25 | Ledger soft checks deduct their stated penalty. Each number not found in the master sources or `owner_confirmed_numbers` costs 1 point, up to 8. Years and posting IDs are ignored. Numbers of 10 or less are ignored unless they count a named thing (apps, models, agents, skills, posts, parts, people, teams, sites and similar, written as digits or words from two to ten); those are checked like any other number. |
| Evidence density | 20 | 2.5 points per canonical metric present, capped at 20. |
| Tailoring | 20 | Coverage of the top 40 job-description keywords (unigrams plus repeated bigrams, stop words removed); 60% coverage earns full marks. Without a job description on file, the headline is matched to the role title, capped at 12. |
| Voice and honesty | 15 | Minus 2 per run of three or more sentences of five words or fewer (max minus 6); voice-dimension soft checks such as weak openers and filler; minus 2 when no honest-scoping language appears. |
| Structure and completeness | 20 | Phone 3, email 3, LinkedIn 2, an Experience section 3, Education or Credentials 2, Skills 2, length of 1 to 3 pages 3 (or 450 to 1,300 words when page metadata is missing), portfolio link 2. |

Grade bands: **A** 85 or higher, **B** 75 to 84, **C** 65 to 74, **D** below 65, **Blocked** on any hard gate.

Delivery threshold for a new tailored résumé: A with zero gates, unless the
candidate explicitly accepts a lower score after seeing why.

## Calibration notes

- The scorer rewards evidence that already exists in the canon. It can never be
  raised honestly by adding numbers; unsourced numbers lower it.
- Small counts drift easily between versions ("six models" for two, an
  "eight-part series" still in draft). The 2026-12-19.1 scorer checks them when
  they count a named thing, so a master that says "two models" allows 2, not 6.
- The small-count check skips durations such as "five years managing teams"
  and parts of larger quantities such as "six hundred users" in both drafts
  and masters. It does not convert "six hundred" to 600.
  Verify these claims against the source before delivery.
- A grade measures the draft against the ledger. It cannot see who did the work,
  understatement or claims still open in the drafting matrix.
- A folder name or requisition ID is not a title. The scorer strips trailing
  numeric, `R`, `LI`, `REQ`, `JN` and 8-hex IDs before matching.
- Scraped job descriptions full of page markup depress keyword coverage. Save
  clean posting text.
- Short targets (one-page roles) can hit the structure cap when page metadata is
  absent; render the file to confirm the real page count.
