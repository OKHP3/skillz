# Résumé stamp contract (`resume-stamp/1`)

A stamp makes every résumé traceable without adding anything a screener could
read as an attempt to game it. It has two parts.

## On the page

One footer line on every page, centered, 8 point, gray:

> Prepared Dec 9, 2026 · Page 1 of 2

The date is the day the skill saved this version. Contact details stay in the
body, because some parsers skip headers and footers. Use `--footer first` only
when the candidate wants the line on page one alone.

## In the file only

Document properties hold organizing values. A file browser can search and sort
on them; a screener reading the page never sees them.

| Property | Holds |
|---|---|
| Title | "<candidate> résumé, <title> at <company>" |
| Subject | "<title> at <company>" |
| Tags (keywords) | company; title; requisition ID; version; status; up to three extra organizing tags |
| Category | Résumé |
| Status | draft, submitted, hindsight, master or archived |
| `Resume.Company`, `Resume.JobTitle`, `Resume.RequisitionId`, `Resume.PostingUrl` | The posting as advertised |
| `Resume.JobDescriptionFile`, `Resume.JobDescriptionSha256`, `Resume.JobDescriptionRetrieved` | The saved description's file name, hash and date, never its location |
| `Resume.ApplicationDate`, `Resume.Prepared` | When it was sent and when this version was made |
| `Resume.Version`, `Resume.ParentFile`, `Resume.ParentSha256`, `Resume.ChangeNote`, `Resume.History` | The revision trail, last 20 versions |
| `Resume.Stamp` | `resume-stamp/1` |

Word also records its own last-saved time and revision count. Leave them alone.

## Rules

- Identifiers only. Never copy skill keywords, the description's text or
  anything meant for screening software into properties. The gate fails a file
  whose tags hold more than organizing values.
- No locations. The script refuses a value that looks like a local path or an
  account folder, and it stores file names, not paths.
- A revision names its parent. The version increments and the history keeps the
  parent's hash, so an edited copy can always be traced to what was sent.
- A hindsight copy (a better version built after the fact) is stamped
  `hindsight`, keeps the original's application date, and shows today's prepared
  date. The footer itself says it was not the version that was sent.
- The record behind a stamp is private run data. It never ships with this skill.

## Commands

For one opening, run these review examples inside the verified role's
private `supporting-details` child under exclusive control. Use fresh
outputs and leave the input unchanged. Keep stamp records and previews
here. Only the final résumé formats go at the role root. Shared templates
and aggregate corpus runs retain their own destinations.

```
python3 scripts/resume_stamp.py stamp --file draft.docx --record stamp.json --out review.docx [--parent earlier.docx]
python3 scripts/resume_stamp.py check --file review.docx
python3 scripts/resume_stamp.py inspect --file review.docx
python3 scripts/resume_stamp.py pdf --file review.docx --out preview.pdf
```

`pdf` renders with LibreOffice and copies the stamp into the PDF's document
information when `pypdf` is installed. `okhp3-targeted-resume/scripts/build_resume_template.py`
writes the placeholder template. It ships as code, not as a `.docx`, because a
binary in a skill package can't be read by reviewers or security scanners.
