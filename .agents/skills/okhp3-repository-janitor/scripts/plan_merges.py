#!/usr/bin/env python3
"""Trial-merge open pull requests and print a merge order. Never merges or pushes.

Reads open pull requests with `gh api`, fetches their heads without writing any
ref, and builds each merge in the object database with `git merge-tree`. The
working tree, index, branches and GitHub are left alone. Needs Git 2.41 or later.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
import posixpath
import re
import subprocess
import sys

VERSIONED = ('SKILL.md', 'package.json', 'plugin.json', 'pyproject.toml')
EMPTY_TREE = '4b825dc642cb6eb9a060e54bf8d69288fbee4904'
GOOD = {'success', 'neutral', 'skipped'}
IDENTITY = {f'GIT_{who}_{key}': value for who in ('AUTHOR', 'COMMITTER') for key, value in
            (('NAME', 'merge plan'), ('EMAIL', 'merge-plan@example.invalid'),
             ('DATE', '2000-01-01T00:00:00Z'))}
# Git and the GitHub CLI get only these: where things are, how to reach GitHub, and how to sign in.
PASSED_ON = '''PATH PATHEXT SYSTEMROOT WINDIR COMSPEC TEMP TMP TMPDIR LANG LC_ALL USER USERNAME LOGNAME
HOME USERPROFILE HOMEDRIVE HOMEPATH APPDATA LOCALAPPDATA PROGRAMDATA PROGRAMFILES
XDG_CONFIG_HOME XDG_CACHE_HOME XDG_DATA_HOME XDG_STATE_HOME XDG_RUNTIME_DIR DBUS_SESSION_BUS_ADDRESS
HTTP_PROXY HTTPS_PROXY ALL_PROXY NO_PROXY http_proxy https_proxy all_proxy no_proxy
SSL_CERT_FILE SSL_CERT_DIR CURL_CA_BUNDLE GIT_SSL_CAINFO GIT_SSL_CAPATH GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM
GIT_CONFIG_NOSYSTEM GIT_SSH GIT_SSH_COMMAND GIT_ASKPASS SSH_AUTH_SOCK SSH_ASKPASS
GH_TOKEN GITHUB_TOKEN GH_CONFIG_DIR GH_HOST'''.split()
RESULTS = {'clean': 'Merges cleanly', 'conflict': 'Conflict', 'held': 'Hold', 'adds nothing': 'Adds nothing',
           'empty': 'No changes yet'}


class PlanError(Exception):
    """A fact the plan needs could not be read."""


def run(command, ok=(0,), timeout=300):
    env = {name: os.environ[name] for name in PASSED_ON if name in os.environ}
    env.update(IDENTITY, GIT_TERMINAL_PROMPT='0', GIT_OPTIONAL_LOCKS='0')
    try:
        result = subprocess.run(command, capture_output=True, encoding='utf-8', errors='replace',
                                timeout=timeout, env=env)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise PlanError(f'{command[0]} did not run: {exc}') from exc
    if result.returncode not in ok:
        detail = re.sub(r'://[^\s/@]+@', '://', result.stderr.strip())
        raise PlanError(f'{" ".join(command[:8])} failed: {detail[:400]}')
    return result


def api(path):
    try:
        return json.loads(run(['gh', 'api', path]).stdout)
    except ValueError as exc:
        raise PlanError(f'gh api {path} did not return JSON') from exc


def pages(path, key=None):
    found, page = [], 1
    while True:
        data = api(f'{path}{"&" if "?" in path else "?"}per_page=100&page={page}')
        batch = data[key] if key else data
        found += batch
        if len(batch) < 100:
            return found
        page += 1


def printable(text):
    return ''.join(c if c.isprintable() else '?' for c in text)


def plain(text):
    """Titles and names are other people's text: one line, no live Markdown or HTML."""
    text = printable(re.sub(r'\s+', ' ', str(text)))[:100]
    return re.sub(r'([\\`*_\[\]<>|@#&~])', r'\\\1', text)


def code(text):
    """A file name in code format that cannot end the format or the table cell."""
    return '`' + re.sub(r'[`|\s]', '?', printable(str(text))) + '`'


def numbers_text(numbers):
    return ', '.join(f'#{n}' for n in numbers)


def files_text(names):
    more = f' and {len(names) - 5} more' if len(names) > 5 else ''
    return ', '.join(map(code, names[:5])) + more


def version_key(text):
    return tuple(int(part) for part in re.findall(r'\d+', re.split(r'[-+]', text)[0])[:4])


def read_version(name, text):
    if name.endswith('.json'):
        try:
            value = json.loads(text).get('version')
        except (ValueError, AttributeError):
            return None
        return value if isinstance(value, str) else None
    if name.endswith('SKILL.md'):
        parts = re.split(r'^---\s*$', text, maxsplit=2, flags=re.M)
        match = re.search(r'^\s*version:\s*["\']?([^"\'\s#]+)', parts[1] if len(parts) == 3 else '', re.M)
    else:
        match = re.search(r'^version\s*=\s*["\']([^"\']+)', text, re.M)
    return match.group(1) if match else None


class Repo:
    def __init__(self, path, slug='', base=None, method='squash'):
        self.path, self.method, self.versions = path, method, {}
        if not slug:
            url = self.git('remote', 'get-url', 'origin').strip()
            match = re.search(r'github\.com[:/]+([^/\s]+/[^/\s]+?)(?:\.git)?/?$', url)
            if not match:
                raise PlanError('origin is not a github.com address; use PATH=OWNER/REPO')
            slug = match.group(1)
        self.slug = slug
        self.branch = base or api(f'repos/{slug}')['default_branch']

    def call(self, *args, ok=(0,)):
        return run(['git', '-c', 'gc.auto=0', '-c', 'maintenance.auto=false', '-C', str(self.path), *args], ok)

    def git(self, *args, ok=(0,)):
        return self.call(*args, ok=ok).stdout

    def fetch(self, *refs):
        self.git('fetch', '-q', '--no-tags', '--no-prune', '--no-write-fetch-head',
                 '--no-recurse-submodules', '--refmap=', 'origin', *refs)

    def merge(self, ours, theirs):
        """Return (trial commit, []) or (None, conflicted files).

        GitHub ignores merge drivers such as `merge=union`, so this does too.
        A squash records one parent: later work that holds the same commits can then clash.
        """
        result = self.call(f'--attr-source={EMPTY_TREE}', 'merge-tree', '--write-tree', '--name-only', '--no-messages', '-z',
                           ours, theirs, ok=(0, 1))
        tree, *names = result.stdout.split('\0')
        if result.returncode:
            return None, sorted({n for n in names if n})
        parents = ['-p', ours] + (['-p', theirs] if self.method == 'merge' else [])
        return self.git('commit-tree', tree, *parents, '-m', 'merge plan trial').strip(), []

    def changed(self, old, new):
        return [f for f in self.git('diff', '--name-only', '--no-renames', '--ignore-submodules=none', '-z', old, new).split('\0') if f]

    def merge_base(self, a, b):
        return self.git('merge-base', a, b, ok=(0, 1)).split('\n')[0]

    def version(self, commit, name):
        if (commit, name) not in self.versions:
            shown = self.call('show', f'{commit}:{name}', ok=(0, 128))
            self.versions[commit, name] = None if shown.returncode else read_version(name, shown.stdout)
        return self.versions[commit, name]


def read_checks(slug, sha):
    """Two workflows can share a check name, so every result counts, not the last one."""
    checks = [(r['name'], r['conclusion'] or 'pending')
              for r in pages(f'repos/{slug}/commits/{sha}/check-runs', 'check_runs')]
    checks += [(s['context'], s['state']) for s in pages(f'repos/{slug}/commits/{sha}/status', 'statuses')]
    return {'failed': sorted({n for n, c in checks if c not in GOOD | {'pending'}}),
            'pending': sorted({n for n, c in checks if c == 'pending'}), 'total': len(checks)}


def plan_repo(repo, only=None):
    opened = pages(f'repos/{repo.slug}/pulls?state=open')
    heads = {p['head']['ref']: p['number'] for p in opened
             if ((p['head'].get('repo') or {}).get('full_name') or '').lower() == repo.slug.lower()}
    pulls = [p for p in opened if not only or p['number'] in only]
    missing = sorted(set(only or ()) - {p['number'] for p in pulls})
    if missing:
        raise PlanError(f'not open: {numbers_text(missing)}')
    base = api(f'repos/{repo.slug}/git/ref/heads/{repo.branch}')['object']['sha']
    repo.fetch(f'refs/heads/{repo.branch}', *(f'refs/pull/{p["number"]}/head' for p in pulls))
    shas = [base, *(p['head']['sha'] for p in pulls)]
    try:
        for sha in shas:
            repo.git('cat-file', '-e', f'{sha}^{{commit}}')
    except PlanError as exc:
        raise PlanError('a branch moved while it was being read; run this again') from exc
    with ThreadPoolExecutor(6) as pool:
        base_checks, *checks = pool.map(lambda sha: read_checks(repo.slug, sha), shas)
    items = {p['number']: inspect(repo, base, p, c, set(base_checks['failed']), heads)
             for p, c in zip(pulls, checks)}
    for item in items.values():
        own = set(repo.git('rev-list', f'{base}..{item["sha"]}').split()) - {item['sha']}
        item['contains'] = sorted(o['number'] for o in items.values() if o['sha'] in own)
    steps, tip = simulate(repo, base, items)
    return {'repository': repo.slug, 'base': repo.branch, 'base_sha': base,
            'method': repo.method, 'combined_sha': tip,
            'base_failed_checks': base_checks['failed'], 'steps': steps,
            'versions': version_notes(repo, base, items), 'shared_files': shared_files(items),
            'pull_requests': items}


def inspect(repo, base, pull, checks, base_failed, heads):
    sha, target = pull['head']['sha'], pull['base']['ref']
    fork = repo.merge_base(base, sha)
    if not fork and target == repo.branch:
        raise PlanError(f'#{pull["number"]} shares no history with {repo.branch} in this clone; '
                        'if the clone is shallow, run git fetch --unshallow')
    # Work for an unrelated branch, such as a site branch, is held; it must not stop the plan.
    merged, conflicts = repo.merge(base, sha) if fork else (None, [])
    return {'number': pull['number'], 'title': pull['title'], 'url': pull['html_url'], 'sha': sha,
            'draft': bool(pull['draft']),
            'bot': (pull['user'] or {}).get('type') == 'Bot' or
            pull['head']['ref'].startswith(('dependabot/', 'renovate/', 'automation/')),
            'checks': checks, 'new_failures': sorted(set(checks['failed']) - base_failed),
            'known_failures': sorted(set(checks['failed']) & base_failed),
            'behind': int(repo.git('rev-list', '--count', f'{sha}..{base}')),
            'conflicts_with_base': conflicts, 'fork': fork,
            'empty': bool(fork) and sha != fork and not repo.changed(fork, sha),
            # What it would still change on the base; for a conflict, what it changed since it split off.
            'files': repo.changed(base, merged) if merged else repo.changed(fork, sha) if fork else [],
            'target': target, 'stacked_on': heads.get(target) if target != repo.branch else None}


def simulate(repo, base, items):
    """Merge one at a time: ready before draft, people before bots, larger before smaller.

    When two clash, the second one is redone, and the smaller is cheaper to redo.
    """
    left = sorted(items.values(), key=lambda i: (
        i['bot'], bool(i['new_failures']), i['draft'], bool(i['checks']['pending']), -len(i['files']), i['number']))
    steps, tip, done = [], base, []
    while left:
        waiting = {i['number'] for i in left}
        item = next((i for i in left if i['stacked_on'] not in waiting), left[0])
        left.remove(item)
        step = {'number': item['number'], 'result': 'clean', 'conflicts': [], 'clashes_with': []}
        steps.append(step)
        below = next((s['result'] for s in steps if s['number'] == item['stacked_on']), None)
        if not item['fork'] or item['target'] != repo.branch and below not in ('clean', 'adds nothing'):
            step['result'] = 'held'
            continue
        merged, conflicts = repo.merge(tip, item['sha'])
        if conflicts:
            step.update(result='conflict', conflicts=conflicts)
            known = set(item['conflicts_with_base'])
            if set(conflicts) - known:
                step['clashes_with'] = [n for n in done if clash(repo, base, items[n], item, known)]
        elif repo.changed(tip, merged):
            tip = merged
            done.append(item['number'])
        elif item['empty']:
            step['result'] = 'empty'
        else:
            step['result'] = 'adds nothing'
            step['covered_by'] = 'earlier steps' if item['files'] else 'the base'
    return steps, tip


def clash(repo, base, first, second, known):
    """True when the second conflicts beside the first in files it does not conflict in alone."""
    alone = repo.merge(base, first['sha'])[0]
    return bool(set(repo.merge(alone or first['sha'], second['sha'])[1]) - known)


def version_notes(repo, base, items):
    """Version lines can merge without a conflict and still be wrong."""
    claims, notes = {}, []
    for number, item in sorted(items.items()):
        for name in repo.changed(item['fork'], item['sha']) if item['fork'] else []:
            folder = posixpath.dirname(name) + '/' if '/' in name else ''
            if posixpath.basename(name) not in VERSIONED or not any(f.startswith(folder) for f in item['files']):
                continue
            new, old = repo.version(item['sha'], name), repo.version(item['fork'], name)
            if new and new != old:
                claims.setdefault(name, {})[number] = new
                current = repo.version(base, name)
                if current and current != old and version_key(new) <= version_key(current):
                    notes.append({'file': name, 'kind': 'not above the base', 'base': current, 'claims': {number: new}})
    for name, by_number in sorted(claims.items()):
        # A pull request that already contains another one is not competing with it.
        rivals = {n: v for n, v in by_number.items() if not any(
            n in items[o]['contains'] or (o < n and items[o]['sha'] == items[n]['sha']) for o in by_number)}
        if len(rivals) > 1:
            kind = 'same number claimed twice' if len(set(rivals.values())) < len(rivals) else 'different numbers'
            notes.append({'file': name, 'kind': kind, 'base': repo.version(base, name), 'claims': rivals})
    return notes


def shared_files(items):
    touched = {}
    for number, item in sorted(items.items()):
        for name in item['files']:
            touched.setdefault(name, []).append(number)
    return [{'file': name, 'pull_requests': numbers} for name, numbers in
            sorted(touched.items(), key=lambda r: (-len(r[1]), r[0])) if len(numbers) > 1]


def describe(item, step):
    notes = []
    if item['new_failures']:
        notes.append('failing: ' + ', '.join(map(plain, item['new_failures'])))
    if item['known_failures']:
        notes.append('fails on the base too: ' + ', '.join(map(plain, item['known_failures'])))
    if item['checks']['pending']:
        notes.append(f'checks still running: {len(item["checks"]["pending"])}')
    if not item['checks']['total']:
        notes.append('no checks ran')
    if not notes:
        notes.append('checks passed')
    if item['draft']:
        notes.append('draft')
    if item['behind']:
        notes.append(f'behind the base by {item["behind"]}')
    if item['contains']:
        notes.append('contains ' + numbers_text(item['contains']))
    if not item['fork']:
        notes.append(f'targets {plain(item["target"])} and shares no history with the base')
    elif item['stacked_on']:
        notes.append(f'stacked on #{item["stacked_on"]}')
    elif step['result'] == 'held':
        notes.append(f'targets {plain(item["target"])}, which has no open pull request here')
    if step['conflicts']:
        known = item['conflicts_with_base']
        if known:
            notes.append('conflicts with the base in ' + files_text(known))
        rest = [f for f in step['conflicts'] if f not in known]
        if rest:
            who = numbers_text(step['clashes_with']) or 'the steps above together'
            notes.append(f'conflicts with {who} in {files_text(rest)}')
    return '; '.join(notes)


def markdown(plans, unread=()):
    lines = ['# Merge plan', '', 'Trial merges only. Nothing was merged, pushed or checked out.', '']
    lines += [f'**Not read, so not planned:** {plain(path)}.\n' for path in unread]
    for plan in plans:
        items = plan['pull_requests']
        lines += [f'## {plan["repository"]}', '', f'Base: {code(plan["base"])} at `{plan["base_sha"][:8]}`. Each step is tried as a '
                  f'{"squash merge" if plan["method"] == "squash" else "merge commit"}.', '']
        if not items:
            lines += ['No open pull requests.', '']
            continue
        lines += ['| Step | Pull request | Trial result | Notes |', '|---|---|---|---|']
        for index, step in enumerate(plan['steps'], 1):
            item, result = items[step['number']], RESULTS[step['result']]
            if step['result'] == 'adds nothing':
                result += f' (already in {step["covered_by"]})'
            lines.append(f'| {index} | [#{item["number"]}]({item["url"]}) {plain(item["title"])} at `{item["sha"][:8]}` '
                         f'| {result} | {describe(item, step)} |')
        lines.append('')
        for note in plan['versions']:
            claims = ', '.join(f'#{n} sets {plain(v)}' for n, v in note['claims'].items())
            lines.append(f'- Version, {note["kind"]}: {code(note["file"])}, {plain(note["base"] or "none")} '
                         f'on the base; {claims}.')
        for row in plan['shared_files'][:5]:
            lines.append(f'- Shared file: {code(row["file"])} changes in {numbers_text(row["pull_requests"])}.')
        if plan['combined_sha'] != plan['base_sha']:
            lines += ['', 'Test the combined result of the clean steps before the first merge:', '',
                      '```text', f'git worktree add --detach ../merge-plan-check {plan["combined_sha"]}', '```']
        lines.append('')
    return '\n'.join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('repos', nargs='+', metavar='PATH[=OWNER/REPO]', help='local clone of each repository')
    parser.add_argument('--base', help='base branch; the default is the one GitHub reports')
    parser.add_argument('--only', type=int, nargs='+', metavar='NUMBER', help='plan only these (one repository)')
    parser.add_argument('--method', choices=('squash', 'merge'), default='squash', help='how you will merge (default: squash)')
    parser.add_argument('--json', action='store_true', help='print JSON instead of Markdown')
    args = parser.parse_args(argv)
    if args.only and len(args.repos) > 1:
        parser.error('--only needs exactly one repository')
    plans, unread = [], []
    for entry in args.repos:
        path, _, slug = entry.partition('=')
        try:
            plans.append(plan_repo(Repo(path, slug, args.base, args.method), args.only))
        except (PlanError, KeyError, TypeError) as exc:
            unread.append(path)
            print(f'error: {path}: {exc}', file=sys.stderr)
    print(json.dumps(plans, indent=2) if args.json else markdown(plans, unread))
    return 1 if unread else 0


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main())
