#!/usr/bin/env bash
# Commit the copied skills and keep one draft pull request up to date.
# Usage: publish-skill-sync.sh <summary file> <NUL separated path list>
# Needs GH_TOKEN and KEY, the content key that sync-owned-skills.mjs printed.
set -euo pipefail

summary=$1
paths=$2
branch=automation/skill-sync
title='Copy updated skills from their home repositories'
bot='41898282+github-actions[bot]@users.noreply.github.com'

if [ -z "${GH_TOKEN:-}" ]; then
  echo '::error::Skills changed, but secret AUTOMATION_TOKEN is missing. See the top of skill-sync.yml.'
  exit 1
fi

remote="https://github.com/${GITHUB_REPOSITORY}.git"
export GIT_TERMINAL_PROMPT=0
authed() { git -c credential.helper= -c 'credential.helper=!f() { echo username=x-access-token; echo "password=$GH_TOKEN"; }; f' "$@"; }

number=$(gh pr list --head "$branch" --base main --state open --json number --jq '.[0].number // empty')
lease=
if authed fetch --quiet --depth=1 "$remote" "refs/heads/$branch"; then
  lease=$(git rev-parse FETCH_HEAD)
  if [ -n "$number" ]; then
    # One commit by this workflow is all the branch should hold. Keep anything else.
    others=$(gh api "repos/$GITHUB_REPOSITORY/pulls/$number/commits" --jq "[.[] | select(.commit.author.email != \"$bot\")] | length")
    if [ "$others" != 0 ]; then
      echo "::warning::Pull request #$number has commits by someone else, so it was not replaced. Merge or close it first."
      exit 0
    fi
    if git log -1 --format=%B FETCH_HEAD | grep -qx "Skill-Sync-Key: $KEY" \
        && [ "$(gh pr view "$number" --json mergeable --jq .mergeable)" != CONFLICTING ]; then
      echo "Pull request #$number already holds these versions."
      exit 0
    fi
  fi
fi

git config user.name 'github-actions[bot]'
git config user.email "$bot"
git switch --quiet -C "$branch"
git add --update
# --force: an ignore rule must not drop a file from an exact copy.
xargs -0 git add --force -- < "$paths"
git commit --quiet -m "$title" -m "$(sed -n '/^- /p' "$summary")" -m "Skill-Sync-Key: $KEY"
authed push --quiet --force-with-lease="refs/heads/$branch:$lease" "$remote" "HEAD:refs/heads/$branch"

if [ -n "$number" ]; then
  gh pr edit "$number" --body-file "$summary"
else
  gh pr create --draft --base main --head "$branch" --title "$title" --body-file "$summary"
fi
