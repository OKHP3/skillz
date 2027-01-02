# okhp3-mermaid-theme-builder

Apply one visual theme to Mermaid diagrams and keep it applied. The skill runs the same engine as the [Mermaid Theme Builder](https://okhp3.github.io/mermaid-theme-builder) app, headless, on Node 20 or newer with no dependencies. `SKILL.md` is the agent's guide.

## Install

Copy this whole folder, not only `SKILL.md`, because the instructions call the scripts. Create the skills folder first if you do not have one.

Run this from a clone of this repository:

```bash
mkdir -p ~/.claude/skills /path/to/your-project/.claude/skills
cp -r skills/okhp3-mermaid-theme-builder ~/.claude/skills/                       # personal
cp -r skills/okhp3-mermaid-theme-builder /path/to/your-project/.claude/skills/   # one project
```

For other agents, put the folder wherever the agent reads skills, or point its instructions file at `SKILL.md`.

Example prompts: "Apply the OverKill Hill P³ theme to this flowchart", "Make this sequence diagram GitHub-safe", "Check that the diagrams in docs/ follow our theme".

## Enforce a theme

Export your theme from the app as `team.theme.json` and commit it. Then:

```bash
node .claude/skills/okhp3-mermaid-theme-builder/scripts/check-drift.mjs --theme team.theme.json docs README.md
```

```
docs/flow.md:12  flowchart  matches
docs/flow.md:30  sequenceDiagram  different theme
    themeVariables.actorBkg: expected #111827, actual #ffffff
docs/new.mmd:1  erDiagram  no theme
3 diagrams in 2 files: 1 match, 1 no theme, 1 different theme, 0 unreadable settings, 0 fixed.
```

- Meaning is compared, not text. Key order, directive or front matter, metadata comments and the author's own settings are not drift.
- `--fix` rewrites drifted diagrams only. It leaves unreadable settings, unclosed fences and unknown families for a person.
- Give the same `--renderer` in CI as you used to theme the files. Text outside shapes has a color that reads on light and dark pages with `--renderer github`, and the theme's own color without a renderer. `--renderer mermaid-live` leaves out what only older Mermaid versions read.
- For Confluence and self-managed GitLab, add `--mermaid-version` with the version there if you entered one in the app or gave one to `apply-theme.mjs`. Draw a diagram that holds only `info` to see it.
- A `mermaid` block that is only a fragment is reported as family `unknown`. Tag it `text` to leave it out.
- Fences inside lists, quotes, MkDocs admonitions and tabs, and MDX components are read. Any other fence indented by four spaces is left out, because Markdown reads it as plain code.
- `.git`, other dot folders and `node_modules` are skipped unless named. Symlinks inside a folder are not followed.

### GitHub Actions

Commit the skill folder to your repository, then add `.github/workflows/diagram-theme.yml`:

```yaml
name: Diagram theme
on: [pull_request]
permissions:
  contents: read
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with:
          node-version: 22
      - run: >
          node .claude/skills/okhp3-mermaid-theme-builder/scripts/check-drift.mjs
          --theme team.theme.json .
```

### Pre-commit

With the [pre-commit](https://pre-commit.com) framework, in `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: local
    hooks:
      - id: diagram-theme
        name: Diagram theme
        language: system
        entry: node .claude/skills/okhp3-mermaid-theme-builder/scripts/check-drift.mjs --theme team.theme.json
        files: \.(md|mdx|mmd|mermaid)$
```

Or as a plain `.git/hooks/pre-commit` script (checks the working copy of staged files):

```sh
#!/bin/sh
git diff --cached --name-only --diff-filter=ACMR -z -- '*.md' '*.mdx' '*.mmd' '*.mermaid' |
  xargs -0 -r node .claude/skills/okhp3-mermaid-theme-builder/scripts/check-drift.mjs --theme team.theme.json --
```

## Maintaining

In the app repository, `node scripts/build-skill-core.mjs` regenerates `scripts/lib/theme-core.mjs`, `assets/palettes.json` and `assets/renderer-profiles.json` from `src/`. A unit test fails when they are stale. Skill tests: `node --test tests/*.test.mjs`.

Run the security scan again after a change to a script. It marks a file as unread when an imported function gets a template literal with a value in it, so join plain strings there.
