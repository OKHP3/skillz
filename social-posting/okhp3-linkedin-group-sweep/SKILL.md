---
name: okhp3-linkedin-group-sweep
description: >
  Find the few posts in a LinkedIn group worth the user's comment: recent
  posts by authors above a follower floor, on subjects where the user has real,
  supplied experience. Use when a group admin asks members to join other
  conversations, or when the user wants visibility with a group's audience. It
  returns a ranked shortlist and a comment plan, and for many-group requests a
  multi-day group plan that says where a comment or an original group post
  fits. It routes drafting and approved posting to sibling skills. Do not use
  to draft standalone posts, to post without per-item approval, or to automate
  engagement on a timer.
license: MIT
compatibility: >
  Needs a signed-in browser pane that can read page DOM and run page scripts.
  Selectors are observed behavior and can change; verify on the page.
metadata:
  public_artifact: true
  author: Public Agent Skill Library
  version: "0.2.0"
  category: social-posting
  origin: portable-agent-skills
  in_scope: "Reading LinkedIn group feeds one group at a time, scoring posts for author reach and user relevance, returning a ranked, paced comment plan, and planning where an original group post fits across several groups over several days."
  out_of_scope: "Drafting final comment or post text, posting without per-item approval, timed or disguised engagement, simulated human behavior, and joining or leaving groups."
---

# okhp3-linkedin-group-sweep

Portable, identity-agnostic Agent Skill.

## Public-package data boundary

This package and its fixtures contain no execution account, person, project,
campaign, topic, bias, opinion, or private URL. Use placeholders in public
examples and obtain all such context from the current run only.

Pick the conversations where the user's experience is the credential, not the
loudest threads in the room.

## Scope

This package selects and sequences. Words come from `okhp3-linkedin-comment`
with `okhp3-linkedin-voice` as the final pass. Approved posting and on-page
verification belong to `okhp3-linkedin-browser-ops`. A comment the user has not
approved word for word is never posted.

## Inputs

Resolve these from the current run. Without a group and an experience packet,
return `NEEDS INPUT`.

| Input | Default |
|---|---|
| Group URL or identifier | Required |
| Experience packet: the user's own proof points, from a résumé, profile, or stated career facts | Required |
| Window | 15 days |
| Author follower floor | 5,000 |
| Shortlist size | 4 to 8 |
| Comments per day | 3 to 4 |
| Admin ask, if any (for example, "join three other posts") | None |
| Exclusions: names, employers, or topics the user will not mention | None |
| Language: drop posts not written in the user's language, and machine-translated posts | User's language |
| Author region preference | None |
| Commercial filter: drop posts that sell a product, service, event seat, or assessment | On |
| Surface: comments, original group posts, or both | Comments |
| Archive destination for drafts, visuals, and the posting log | None |

## Process

1. **Harvest the window.** Open the group feed in the signed-in pane. Load it in
   short scroll bursts that each finish well inside the tool's time limit, then
   extract in a separate call. For each post record the activity identifier,
   author name, profile slug, relative age, comment count, and an opening
   excerpt. Use `references/feed-harvest.md`.
2. **Filter.** Drop posts outside the window, link-only posts, vendor pitches,
   lead-generation offers, fundraising appeals, and posts the user authored.
   With the commercial filter on, also drop product demos, vendor case
   studies, sponsored podcasts or newsletters, free assessments that lead to a
   sale, referral programs, and event sign-ups. Drop posts flagged as
   translated or not written in the user's language.
   Keep posts by the group's admins: they are visible, and admins notice who
   joins them.
3. **Score relevance first.** Match each remaining post against the experience
   packet. A post qualifies only when a comment can rest on something the user
   has actually done. A topic that would force invented experience is out,
   however popular. Use the rubric in `references/candidate-scoring.md`.
4. **Check reach on the shortlist only.** Read follower counts for authors of
   relevant posts, not for the whole feed. Try a batch read first and open
   individual profiles only for the remainder, spaced and capped. Loading many
   profiles in a short span can restrict an account even when nothing is sent.
   Report authors below the floor plainly instead of quietly including them,
   and name any strong-fit post that missed the floor.
5. **Rank and pace.** Rank by relevance, then thread heat (hours old, live
   discussion), then headroom (few comments, so a new comment lands near the
   top), then reach. Spread subjects so a day's comments do not read as a
   pile-on of one theme. Satisfy any admin ask on day one and hold the rest for
   another business day.
6. **Hand off to drafting.** Read each selected post in full, including any
   question the author asked. For each, pass `okhp3-linkedin-comment` the target,
   the one-sentence contribution, and the specific proof points from the packet
   that it may use. Require a fact-lock: every factual detail must trace to the
   packet. Vivid but unsupplied specifics are cut and listed for the user.
7. **Trace every claim before approval.** Split each draft into its factual
   claims and map each one to a packet line in a claim table. Unmapped claims
   are cut before the user sees the draft, not discovered while posting. Check
   these patterns hardest, because they slip past a read-through:
   - chronology ("my first job in", "before I worked in", "since"), checked
     against the dated career history;
   - counts that a later sentence contradicts (for example "three" followed
     by two named items);
   - effects the user never reported ("it caught things neither of us would
     have"), habits ("every night"), and other people's outcomes ("the
     leaders who did best");
   - whole-versus-part claims ("workflows somebody else built" when the user
     said many, not all, were inherited);
   - relative dates ("just", "last week") that will be stale by posting day.
8. **Present for approval.** Return the drafts with the claim table, a compact
   gate table and at most one question about a fact or timing the user should
   confirm.
9. **Post only on approval.** On an explicit approval naming all or specific
   items, route each to `okhp3-linkedin-browser-ops`. It confirms the target post
   from page text, reads the typed text back before clicking, and verifies the
   rendered comment afterward.
10. **Track status and archive.** Record each item as live, pending admin
    approval, or failed, using the platform's own confirmation. Many groups
    moderate new posts. Recheck pending items after one to two days on the
    group's feed. Save the as-posted text, visuals, and the log to the archive
    destination when one is given.

## Many-group requests

A request to cover many groups (for example "at least one post or two comments
in every group") is planned, not run as one sitting.

1. Harvest each group separately and trim groups with no fit; say which were
   trimmed and why.
2. For each remaining group choose the surface: a comment where a qualifying
   post exists, otherwise an original group post drafted by
   `okhp3-linkedin-post` from the user's own material.
3. Spread the work across days. Keep the comment cap per day and limit
   original group posts to a handful per day. Twenty posts in one evening reads
   as a campaign however the timing is varied.
4. Publishing uses `okhp3-linkedin-publish-ops`, whose default is a handoff the
   user clicks through. Operator mode stays one approved item at a time with
   the user present.
5. Never randomize gaps, type in bursts, add deliberate typos, or remove and
   re-attach media to make an automated run look manual. That is disguised
   automation. If asked, decline that part, explain why in one line, and offer
   the handoff kit instead.

## Output contract

Return `Shortlist`, `Recommendation`, `Risks`, and `Next actions`.

- `Shortlist` is a table: rank, author with follower count, post link, what the
  post asks, age and comment count, and the user's angle from the packet.
- `Recommendation` names the posts for today and the posts to hold, with the
  reason for each split.
- `Risks` covers theme pile-on, link-drop rules set by the admin, and any
  public-context concern.

After the user picks posts, return each draft plus a gate table recording the
contribution, facts used, generalizations, rules checked, and length. Never
report a comment as posted until the browser skill verifies it on the page.

## Validation

Before return, verify the following:

- Every shortlisted post sits inside the window.
- Every author's count was read, not guessed.
- Every angle maps to a packet fact.
- No draft contains a fact absent from the packet.
- The daily plan respects the comment cap.
- Nothing was posted without item-level approval.
- Every draft claim maps to a packet line in the claim table.
- A many-group plan spans more than one day and contains no timer.
- Every posted item is labeled live, pending, or failed from the platform's
  own confirmation, not assumed.

## Platform boundary

LinkedIn limits excessive commenting and prohibits bots and automated methods
that post or message. This package reads one group window at a time, plans
many-group work across days, and leaves every comment or post to a per-item
human approval. Decline requests to post or comment on a timer, to post
unapproved text, to work through many groups in one unattended pass, or to
make automated activity look manual.

## Current platform reference

- [LinkedIn Help: comment on posts and reply to a comment](https://www.linkedin.com/help/linkedin/answer/a524166/commenting-on-posts-and-comments?lang=en) (retrieved 2026-08-11) documents comment restrictions and limits on excessive commenting or automation.
- [LinkedIn Help: prohibited software and extensions](https://www.linkedin.com/help/linkedin/answer/a1341387/prohibited-software-and-extensions?lang=en) (retrieved 2026-11-09) lists bots and automated methods as violations of the User Agreement.

## Public-neutrality gate

Keep this package portable for public distribution. Do not embed a person name,
account handle or URL, private identifier, employer or organization identity,
product or project name, campaign name, or user-specific subject in instructions,
examples, references, or evaluation fixtures. Resolve account, destination,
audience, subject, links, current facts, and visibility from execution-time
context. Use placeholders or supplied evidence; platform help links may remain.

## About

This package is distributed as a portable, identity-agnostic Agent Skill.
It resolves account, destination, audience, subject, and source context at execution time.
MIT License -- free to use, fork, and adapt. A nod to the source is appreciated.
