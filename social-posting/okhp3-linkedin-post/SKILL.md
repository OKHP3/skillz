---
name: okhp3-linkedin-post
description: Draft a source-backed LinkedIn post from a chosen angle or named topic. Use for standalone posts, public progress updates, launch or checkpoint recaps, deadline updates, "write a post about X", or the author's own first comment for a post. It applies voice and the final public-context scrub, then returns a draft only.
license: MIT
metadata:
  public_artifact: true
  author: Public Agent Skill Library
  version: "2.7.0"
  category: social-posting
  origin: portable-agent-skills
  in_scope: "The named LinkedIn content ideation, drafting, or voice-filtering workflow."
  out_of_scope: "Publishing unless the user explicitly approves it, employer-confidential context, impersonation, or unrelated social-platform management."
---

# okhp3-linkedin-post

Portable, identity-agnostic Agent Skill.

## Public-package data boundary

This package and its fixtures contain no execution account, person, project,
campaign, topic, bias, opinion, or private URL. Use placeholders in public
examples and obtain all such context from the current run only.

Drafting, from a chosen angle to finished output.

## Scope

This package drafts a LinkedIn post and, on request, the author's own first
comment for it. It does not publish, schedule, reply to other people's
comments, or create content for another platform.

## Process

1. **Input.** A chosen angle (core insight + evidence + category, from `okhp3-linkedin-angles`' registry) or a directly-named topic. For repository activity, require the public ref, bounded observation window, timezone, retrieval time, and source locations before making a count or “since yesterday” claim.
2. **Calibrate to the author.** When the user has recent posts available, read
   several and note their length range, paragraph count, how they open, and how
   they close. Draft inside that range. Do not shrink a post to a generic
   single paragraph because it is going to a group: a group post is still the
   author's post. Two group shapes match how people actually post: a short
   framing note above a re-share of the author's own post, or a standalone post
   at the author's usual length.
3. **Batches.** When drafting several posts at once, vary length, opening, and
   paragraph count across the set. A set of drafts with the same length and the
   same shape reads as generated even when each one is good. Pair each with a
   visual only where it adds a fact, a picture, or a sequence the text cannot.
4. **Draft.** Write the post. Lead with the angle's core insight. Do not use throat-clearing or a generic hook such as “Ever wondered...”. Keep a pending contest, award, or launch outcome pending; never write hope, preparation, or audience voting as a win.
5. **CTA and links.** Choose one primary destination. If the user supplied multiple public surfaces, include secondary links only when each has a distinct named role and the post remains scannable. Do not replace supplied URLs, invent destinations, or turn a comment-shaped request into a standalone campaign post.
6. **Voice pass.** Hand the draft, the author's notes, and the evidence to `okhp3-linkedin-voice`, and say who wrote the draft, for the brand-rule pass (em dashes, paragraph consolidation, ROY density, link routing, uncertainty, invented first-person facts, and requested hashtag count).
7. **Public-context scrub - final gate, hard, non-negotiable.** Run `references/public-context-scrub-checklist.md` against the voice-polished draft. This runs LAST, after voice, because voice polish can itself introduce specifics. No draft leaves this skill without passing this gate, regardless of how confident earlier steps were.
8. **Output.** Return the finished draft, evidence note, primary CTA, secondary-link roles, and gate report. Include every first-person claim that the voice pass cut, rewrote, or left unconfirmed. If anything was caught and removed at step 7, note only its category. State that publication remains a separate, explicitly authorized host action.

## Author first comment (optional)

Draft this only when the user asks for it. It belongs here, not in
`okhp3-linkedin-comment`, because it is part of composing the post: it often
carries the link moved out of the post body (bare domains in a post can create
an unwanted link-preview card) or the hashtags the user wants kept out of the
post.

1. Decide its job with the user: carry the primary link, add one piece of
   context the post left out, or voice a **counterpoint**. Default to one job.
2. **Counterpoint variant.** The author voices the opposing view openly, for
   example "Devil's advocate, from the `<ROLE>` side of the desk." Name a role,
   never a real person, and never invent a quote or imply someone else wrote
   it. Steelman the view in its own paragraph, concede what it gets right,
   answer it, then close with one question that invites both sides. It must
   read as the author's own framing, not a staged second voice.
3. **Hashtags and links.** Place hashtags in the comment only when the user
   asks, and keep the requested count across post plus comment without
   duplicates. Keep one primary link; if the post already carries it, do not
   repeat it.
4. Run the comment through `okhp3-linkedin-voice` (comments use the `off`
   rhythm profile unless the user asks otherwise) and the same public-context
   scrub as the post.
5. Return it as a separate `First comment` section with its timing: post it
   right after the post goes live, as the author. Posting it remains a
   separate, explicitly approved action.

## Order matters

Draft -> CTA/link check -> Voice -> public-context scrub -> output. Not scrub-then-voice: voice polish happens on content, then the final safety check happens on the actual thing that is about to be published, not an earlier draft of it.

## Relationship to angles

If no angle was provided and the user just says "write a post about X" with no prior `okhp3-linkedin-angles` pass, that's fine. Angles is for triage of EXISTING work, not a mandatory gate before every post. Direct topic requests skip straight to drafting.

## Claim check

Before output, list each factual claim and the supplied fact behind it. Cut or
generalize any claim without one. Check chronology words ("first", "before",
"since") against dated history, counts against the rest of the draft, and
relative dates ("just", "last week") against the posting day.

## Output contract

Return one paste-ready LinkedIn draft followed by a compact evidence and gate report. When requested, add a `First comment` section with its job, hashtag and link placement, and go-live timing. The draft must contain no employer-identifying material beyond work history the user has said may be public, no unsupported factual claims presented as facts, no settled language for an undecided outcome, and no unresolved public-context findings. Preserve any user-specified hashtag count exactly. If the requested claim cannot survive the scrub, return a generalized version or stop with the specific category of blocker.

## Validation

Before return, verify the order was draft, CTA/link check, voice, then public-context
scrub; confirm the report names the evidence window and any category corrected;
and do not return a claim whose evidence remains unsupported, stale,
employer-specific beyond cleared work history, or dependent on an undecided outcome.

## References

- `references/public-context-scrub-checklist.md` - final employer-context and public-safety gate.
- `okhp3-linkedin-voice` - load this sibling skill as the separate final prose pass; its rules are not a hidden package dependency.

## Current platform references

- [LinkedIn Help: Post and share updates](https://www.linkedin.com/help/linkedin/answer/a527227) (retrieved 2026-08-11) documents post visibility, comment, and partnership-label choices that remain account-side decisions.
- [LinkedIn Professional Community Policies](https://www.linkedin.com/legal/professional-community-policies) (retrieved 2026-08-11) supports the truthfulness, disclosure, and non-manipulation boundaries.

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
