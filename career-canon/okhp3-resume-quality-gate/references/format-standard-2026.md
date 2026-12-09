# Résumé format standard, 2026 (research summary dated 2026-12-08)

The résumé skeleton most people learned decades ago (contact, summary,
reverse-chronological experience, education) still fits how people read. What
changed is the first reader. Write for two at once: a parser and AI ranking
layer, then a human skim measured in seconds. Re-verify these sources before
treating them as current; several are vendor studies.

## Evidence

| Finding | Source |
|---|---|
| Recruiters in a 482-person hiring simulation preferred two-page résumés about 2.3 to 1, more strongly as seniority rose. Vendor study, 2018. | [ResumeGo](https://resumego.net/research/one-or-two-page-resumes) |
| Across 9,707 director-and-above applications, résumés up to two pages drew interviews on 6.2% of applications versus 4.5% for four pages or more. | [Huntr](https://huntr.co/blog/how-long-should-an-executive-resume-be) |
| The initial human screen averaged 7.4 seconds; simple layouts, clear headings, bold titles and bulleted accomplishments held attention. | [Ladders via HR Dive](https://www.hrdive.com/news/eye-tracking-study-shows-recruiters-look-at-resumes-for-74-seconds/541582/) |
| 23 of 25 interviewed recruiters said their ATS does not auto-reject for formatting, content or design; match scores mostly decide review order. Vendor study, 2025. | [Enhancv](https://enhancv.com/blog/does-ats-reject-resumes/) |
| Most hiring managers now use AI somewhere in recruiting, most often to screen résumés. | [Resume Genius 2026](https://resumegenius.com/blog/job-hunting/ai-impact-on-hiring-2026) |
| LLM screeners favored résumés written by the same model, 23% to 60% more shortlisting in simulation, even when humans rated the human-written versions higher. | [Xu, Li and Jiang, arXiv 2509.00462](https://arxiv.org/abs/2509.00462) |
| Heavily AI-generated materials rank as a leading red flag for hiring managers, and "too polished" can read as less capable. | [Resume Genius via CPA Practice Advisor](https://www.cpapracticeadvisor.com/2026/08/13/ai-written-applications-are-now-the-2-red-flag-in-hiring/188492/) |
| About 1% of roughly 200,000 real résumés carried hidden prompt injections; detection is now an active security topic. | [Zhang et al., arXiv 2605.28999](https://arxiv.org/html/2605.28999v1) |
| One vendor's screening algorithms correlated across employers, so a rejection at one predicted rejection at the next. | [Bommasani et al., Stanford](https://hai.stanford.edu/news/ai-hiring-tools-can-yield-racial-bias-and-systemic-rejection) |
| Referred candidates converted to hires several times more often than job-board applicants. | [Pinpoint](https://pinpointhq.com/insights/referrals-are-7x-more-likely-to-be-hired-than-job-board-candidates) |
| Two-column parsing is disputed: one vendor reports modern parsers read it; Workday-focused testing reports scrambled chronology. | [Enhancv test](https://enhancv.com/blog/two-column-resume-ats-test/), [ATS Verification](https://atsverification.com/ats/workday/) |

## The five layers

| Layer | Job | Specification |
|---|---|---|
| Parse | Let any machine read it | Single column, `.docx`, standard headings, contact in the body (not header or footer), no text boxes, tables or images for content |
| Rank | Win the keyword and LLM match | Exact target title in the headline; the posting's own nouns in summary and skills where true; consistent structure per role |
| Skim | Survive seconds | Top third of page one carries headline, a three-sentence summary with the signature number, and the current role |
| Trust | Beat the uniform-AI reaction | Specific, sourced numbers; honest scoping; the candidate's own voice; links to real work |
| Channel | Get past volume | Referral, early application, direct note to the hiring manager; the document is necessary, not sufficient |

## Defaults

- Two pages for experienced candidates; three only for a real appendix such as
  work samples; never more.
- Last 10 to 15 years in full; earlier roles collapsed into one "Earlier
  experience" block with employer, title and years.
- No hidden text, keyword dumps or instructions to screening software.
