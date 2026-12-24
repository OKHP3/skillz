# Skillz Forge public-surface requirements

**Status:** Current reconciliation handoff, checked against `origin/main` at
`92b9b2a0` on 2026-12-24. This document defines source and acceptance
requirements. It does not record a Replit run, public-site edit, deployment, or
release.

## Outcome and authority

Keep Skillz Forge and its OverKill Hill project page accurate as the Agent
Skills library changes. Visitors need to understand what Forge does, discover
a skill, inspect its package and evidence status, and reach a supported
installation path without unsupported maturity, safety, or compatibility
claims.

- Installable packages and family membership come from the canonical Skillz
  source tree on `main`.
- Forge catalog, search index, per-skill details, summary, and manifest must
  describe the same distribution package identities from the same source
  revision. `.agents/skills/` is a separate project-local support surface and
  does not count as public distribution.
- The canonical project page is
  <https://overkillhill.com/skillz-forge/>. The older `/projects/skillz/` route
  is a redirect, not the authoring source.
- Forge is hosted at <https://okhp3.github.io/skillz/>. A Replit preview is a
  separate worker surface and is not production evidence.

## Checked source state

At `origin/main` review revision, the full cataloger check found 417
distribution skills in 23 active families and the project catalog check found
55 direct support packages. Unnesting the missed promotion package in this
change exposes 56 support packages. The manifest declares 417 distribution
skills and 23 active families; its support count is updated to 56. The
checked-in Forge catalog and `project-summary.json` instead contain 367 skills
in 22 families; the summary records source revision `8ba99cc` and generation
time `2026-11-27T03:51:57.003Z`. The generated public artifacts therefore do not
represent the current source inventory. These are observed diagnostics, not
counts to hard-code into the site.

At the review revision, the `okhp3-skill-promotion` support package was nested
one directory below its expected catalog surface. This change moves its
contents directly under `.agents/skills/okhp3-skill-promotion/`. The cataloger
rejects future nested packages that its selected layout would omit. This
support correction does not change the public distribution count.

## Requirements

1. Generate root distribution and project-support catalogs separately. Build
   the Forge catalog, search index, per-skill details, and summary only from the
   final intended source revision. Compare package identities and family
   membership across source, manifest, and all generated outputs. Do not commit
   catalog output from an older or different revision.
2. The OverKill Hill site source lives under
   `site-src/pages/skillz-forge/`; regenerate `skillz-forge/index.html` through
   that repository's site builder. Do not edit the redirect page as the
   canonical dossier.
3. Keep inventory presentation truthful before and after JavaScript loads.
   Use a same-revision source summary or a count-neutral loading/unavailable
   state. On fetch failure, provide a clear link to Forge without displaying
   obsolete counts. Tie capability descriptions to observed shipped behavior.
4. Explain Agent Skills briefly and link to the
   [open specification](https://agentskills.io/specification) and relevant
   [GitHub Copilot guidance](https://docs.github.com/en/copilot/concepts/customizations/agent-skills).
   Forge help covers this catalog, its evidence, and supported use; it is not a
   generic course or marketplace.
5. Preserve the static, browser-first architecture. Do not add accounts,
   backend services, a paid deployment, live GitHub write credentials, or
   claims that every indexed skill is safe, compatible with every host, or
   validated for use.

## Replit boundary

Before starting Replit work, verify the exact Skillz and/or OverKill Hill Repl
identity, existing queue and unique checkout changes, Free Mode selection and
capacity. Read queued task output before starting another task. If those facts
cannot be verified, keep the work as a handoff and continue independent Git
work. Do not use a paid fallback or reset a Repl. Reconcile unique Replit
commits through normal GitHub review before synchronizing a branch.

## Acceptance evidence

- Source, manifest, family inventories, Forge catalog, search index, details,
  and summary agree on package identities and family membership. Record the
  catalog source revision.
- Catalog, typecheck, build, browser checks, and required GitHub checks pass on
  the exact PR head. Skipped, incomplete, or failed checks are not acceptance.
- The canonical OverKill Hill authoring source and generated page match. Check
  JavaScript enabled, JavaScript disabled, and summary-fetch failure states;
  verify the old route redirects.
- Verify both public URLs after deployment, including the served summary
  revision, rendered inventory, navigation, and discover-to-install path.
- Report exact PRs, commits, tests, live URLs, unresolved gaps, and separately
  verified Replit state. A local build, merged PR, Replit report, and live
  deployment are distinct evidence claims.

This handoff remains open until its required surfaces are verified. It is not
publication or deployment authorization.
