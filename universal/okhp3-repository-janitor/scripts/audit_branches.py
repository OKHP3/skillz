#!/usr/bin/env python3
"""Sort a GitHub repository's leftover branches. Never deletes, pushes or changes a ref.

Reads branches and pull requests with `gh api`, fetches the branch tips without
writing any ref, and asks whether each branch's work is in the default branch,
including after a squash merge. Needs Git 2.41 or later and a signed-in GitHub CLI.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

EMPTY_TREE = '4b825dc642cb6eb9a060e54bf8d69288fbee4904'
# Git and the GitHub CLI get only these: where things are, how to reach GitHub, and how to sign in.
PASSED_ON = '''PATH PATHEXT SYSTEMROOT WINDIR COMSPEC TEMP TMP TMPDIR LANG LC_ALL USER USERNAME LOGNAME
HOME USERPROFILE HOMEDRIVE HOMEPATH APPDATA LOCALAPPDATA PROGRAMDATA PROGRAMFILES
XDG_CONFIG_HOME XDG_CACHE_HOME XDG_DATA_HOME XDG_STATE_HOME XDG_RUNTIME_DIR DBUS_SESSION_BUS_ADDRESS
HTTP_PROXY HTTPS_PROXY ALL_PROXY NO_PROXY http_proxy https_proxy all_proxy no_proxy
SSL_CERT_FILE SSL_CERT_DIR CURL_CA_BUNDLE GIT_SSL_CAINFO GIT_SSL_CAPATH GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM
GIT_CONFIG_NOSYSTEM GIT_SSH GIT_SSH_COMMAND GIT_ASKPASS SSH_AUTH_SOCK SSH_ASKPASS
GH_TOKEN GITHUB_TOKEN GH_CONFIG_DIR GH_HOST'''.split()
DONE, REVIEW, ONLY, KEEP = 'DONE', 'REVIEW', 'NO PULL REQUEST', 'KEEP'
HEADINGS = {
    DONE: 'Already in the default branch. Propose these for deletion.',
    REVIEW: 'A pull request exists, but the branch holds something the default branch lacks.',
    ONLY: 'No pull request at this commit, and the default branch lacks the work. This may be the only copy.',
    KEEP: 'In use, recent, protected or possibly behind a pull request elsewhere. Leave alone.',
}
SAFE = re.compile(r'[\w./@+=#-]+')  # Anything else could act on a shell when the name is pasted into a command.
LINE = re.compile(rf'([\w.-]+/[\w.-]+) ({SAFE.pattern}) ([0-9a-f]{{40}}|[0-9a-f]{{64}})(?: .*)?')
LASTING = re.compile(r'(gh-pages|prod(uction)?|staging|stable|live|docs?-site|(release|deploy(ment)?|hotfix|support)s?([/_-].*)?'
                     r'|v?\d+(\.(\d+|x))+)', re.I)


class AuditError(Exception):
    """A fact the audit needs could not be read."""


def run(command, ok=(0,), timeout=300):
    env = {name: os.environ[name] for name in PASSED_ON if name in os.environ}
    # Replace refs and system attributes could make the clone tell a different story than GitHub.
    env.update(GIT_TERMINAL_PROMPT='0', GIT_OPTIONAL_LOCKS='0', GIT_NO_REPLACE_OBJECTS='1', GIT_ATTR_NOSYSTEM='1')
    try:
        result = subprocess.run(command, capture_output=True, encoding='utf-8', errors='replace',
                                stdin=subprocess.DEVNULL, timeout=timeout, env=env)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise AuditError(f'{command[0]} did not run: {exc}') from exc
    if result.returncode not in ok:
        detail = re.sub(r'://[^\s/@]+@', '://', result.stderr.strip())
        raise AuditError(f'{" ".join(command[:8])} failed: {detail[:400]}')
    return result


def api(path):
    try:
        return json.loads(run(['gh', 'api', path]).stdout)
    except ValueError as exc:
        raise AuditError(f'gh api {path} did not return JSON') from exc


def pages(path):
    found, page = [], 1
    while True:
        batch = api(f'{path}{"&" if "?" in path else "?"}per_page=100&page={page}')
        found += batch
        if len(batch) < 100:
            return found
        page += 1


def code(text):
    """Branch and file names are other people's text: keep them inside code format."""
    return '`' + ''.join('?' if c in '`|' or c.isspace() or not c.isprintable() else c for c in str(text)) + '`'


class Repo:
    def __init__(self, path, slug=''):
        self.path = path
        if self.git('rev-parse', '--is-shallow-repository').strip() != 'false':
            raise AuditError('the clone is shallow, so its history cannot prove anything; run git fetch --unshallow')
        if self.info('grafts'):
            raise AuditError('the clone has a grafts file, so its history cannot prove anything; remove info/grafts')
        # A merge driver or a local merge attribute can make a real change look like no change.
        self.custom_merge = 'merge' in self.info('attributes') or \
            bool(self.git('config', '--get-regexp', r'^merge\.(default|.*\.driver)$', ok=(0, 1)).strip())
        if not slug:
            url = self.git('remote', 'get-url', 'origin').strip()
            match = re.search(r'github\.com[:/]+([^/\s]+/[^/\s]+?)(?:\.git)?/?$', url)
            if not match:
                raise AuditError('origin is not a github.com address; use PATH=OWNER/REPO')
            slug = match.group(1)
        self.slug = slug

    def info(self, name):
        path = Path(self.git('rev-parse', '--path-format=absolute', '--git-path', f'info/{name}').strip())
        return path.read_text(encoding='utf-8', errors='replace') if path.is_file() else ''

    def call(self, *args, ok=(0,)):
        return run(['git', '-c', 'gc.auto=0', '-c', 'maintenance.auto=false', '-c', 'merge.renormalize=false',
                    '-c', f'core.attributesFile={os.devnull}', '-c', 'remote.origin.followRemoteHEAD=never', '-C', str(self.path), *args], ok)

    def git(self, *args, ok=(0,)):
        return self.call(*args, ok=ok).stdout

    def fetch(self, *refs):
        for start in range(0, len(refs), 100):  # Windows limits the length of a command.
            self.git('fetch', '-q', '--no-tags', '--no-prune', '--no-write-fetch-head',
                     '--no-recurse-submodules', '--refmap=', 'origin', *refs[start:start + 100])

    def contains(self, commit, base):
        """True when the commit is in the base's history. A commit Git doesn't have is not."""
        for needed in (commit, base):
            if not needed or self.call('cat-file', '-e', f'{needed}^{{commit}}', ok=(0, 1, 128)).returncode:
                return False
        return self.call('merge-base', '--is-ancestor', commit, base, ok=(0, 1)).returncode == 0

    def merge_base(self, a, b):
        return self.git('merge-base', a, b, ok=(0, 1)).split('\n')[0]

    def adds_nothing(self, base, tip):
        """Would merging the branch leave the base exactly as it is?

        Not if a commit on the branch touched a file that its tip leaves as it was: that
        work was added and taken out again, and only the branch still has it.
        """
        start = self.merge_base(base, tip)
        if not start or self.custom_merge:
            return False
        touched = self.names('log', '--format=', '-c', f'{base}..{tip}')
        if touched - self.names('diff', start, tip):
            return False
        result = self.call(f'--attr-source={EMPTY_TREE}', 'merge-tree', '--write-tree', '--name-only',
                           '--no-messages', '-z', base, tip, ok=(0, 1))
        return not result.returncode and \
            result.stdout.split('\0')[0].strip() == self.git('rev-parse', f'{base}^{{tree}}').strip()

    def missing(self, base, tip):
        """Files the branch changed whose version at the tip is not what the base has now."""
        start = self.merge_base(base, tip) or EMPTY_TREE
        changed = self.names('diff', start, tip)
        return sorted(changed & self.names('diff', base, tip)), len(changed)

    def names(self, command, *args):
        out = self.git(command, '--name-only', '--no-relative', '--no-renames', '--ignore-submodules=none', '-z', *args)
        return {n for n in (part.strip('\n') for part in out.split('\0')) if n}


def same_repo(side, slug):
    return ((side.get('repo') or {}).get('full_name') or '').lower() == slug.lower()


def classify(repo, name, tip, base, pulls, facts):
    """Return (verdict, reasons, pull request number or None, missing files)."""
    mine = [p for p in pulls if p['head']['ref'] == name and same_repo(p['head'], repo.slug)]
    uses = [p['number'] for p in mine if p['state'] == 'open']
    targets = [p['number'] for p in pulls if p['state'] == 'open' and p['base']['ref'] == name]
    hold = []
    if uses:
        hold.append('open pull request ' + ', '.join(f'#{n}' for n in uses))
    if targets:
        hold.append('target of open pull request ' + ', '.join(f'#{n}' for n in targets))
    if facts['protected'].get(name):
        hold.append('protected')
    if name == facts['pages']:
        hold.append('GitHub Pages publishes from it')
    if LASTING.fullmatch(name):
        hold.append('the name suggests a release or deployment branch')
    if not SAFE.fullmatch(name):
        hold.append('the name holds characters that a shell could act on, so handle it by hand')
    if facts['fork']:
        hold.append('this is a fork, so the branch may be behind a pull request in the original')
    age = (facts['now'] - int(repo.git('show', '-s', '--format=%ct', tip).strip())) / 3600
    if age < facts['hours']:
        hold.append(f'last commit is under {facts["hours"]:g} hours old')

    at_tip = [p for p in pulls if p['head']['sha'] == tip and same_repo(p['head'], repo.slug)]
    merged = next((p for p in at_tip if p.get('merged_at') and repo.contains(p.get('merge_commit_sha'), base)), None)
    proof, number, lost = '', merged['number'] if merged else None, []
    if repo.contains(tip, base):
        proof = 'every commit is in the default branch'
    elif merged:
        proof = f'exact commit that pull request #{number} merged'
    elif repo.adds_nothing(base, tip):
        proof = 'merging it would change nothing'
    if hold:
        return KEEP, hold + ([proof] if proof else []), number, lost
    if proof:
        return DONE, [proof], number, lost

    lost, total = repo.missing(base, tip)
    share = f'{len(lost)} of {total} changed files differ from the default branch'
    if not lost:
        count = repo.git('rev-list', '--count', f'{base}..{tip}').strip()
        share = f'its files add nothing now, but the work in its {count} commits may be nowhere else'
    inside = next((p['number'] for p in facts['landed'] if p['head']['sha'] != tip and repo.contains(tip, p['head']['sha'])), None)
    if inside:
        share = f'its commits are inside pull request #{inside}, which was merged, so check what that kept; {share}'
    earlier = [p for p in mine if p.get('merged_at') and p['head']['sha'] != tip]
    if at_tip:
        latest = max(at_tip, key=lambda p: p['number'])
        where = f'merged into {code(latest["base"]["ref"])}' if latest.get('merged_at') else 'closed without merging'
        return REVIEW, [f'pull request #{latest["number"]} was {where}', share], latest['number'], lost
    reasons = ['moved since pull request ' + ', '.join(f'#{p["number"]}' for p in earlier) + ' merged'] if earlier else []
    return ONLY, reasons + [share], None, lost


def fetch_heads(repo, pulls):
    """Get merged pull requests' own commits. GitHub keeps them after the branch is deleted."""
    wanted = sorted({p['head']['sha'] for p in pulls})
    have = set(repo.git('cat-file', '--batch-check=%(objectname)', '--batch-all-objects').split())
    wanted = [sha for sha in wanted if sha not in have]
    try:
        repo.fetch(*wanted)
    except AuditError:  # One that GitHub no longer serves only costs a hint, never a verdict.
        for sha in wanted:
            try:
                repo.fetch(sha)
            except AuditError:
                continue


def pages_branch(slug):
    """The branch GitHub Pages publishes from, or '' when GitHub won't say."""
    try:
        return (api(f'repos/{slug}/pages').get('source') or {}).get('branch')
    except AuditError:
        return ''


def audit(repo, hours, now=None):
    meta = api(f'repos/{repo.slug}')
    repo.slug = meta['full_name']  # GitHub answers to an old name, but pull requests carry the new one.
    default = meta['default_branch']
    branches = pages(f'repos/{repo.slug}/branches')
    tips = {b['name']: b['commit']['sha'] for b in branches}
    if default not in tips:
        raise AuditError(f'{repo.slug} has no {default} branch to compare with')
    pulls = pages(f'repos/{repo.slug}/pulls?state=all')
    # By commit, so a push during the audit changes nothing.
    repo.fetch(*sorted(set(tips.values())))
    facts = {'protected': {b['name']: b.get('protected') for b in branches}, 'fork': meta.get('fork'),
             'pages': pages_branch(repo.slug) if meta.get('has_pages') else None,
             'hours': hours, 'now': now or time.time(),
             # Work combined into another pull request and squashed shows up only in that one's own commits.
             'landed': [p for p in pulls if p.get('merged_at') and p['base']['ref'] == default]}
    others = sorted(n for n in tips if n != default)
    fetch_heads(repo, facts['landed'])
    with ThreadPoolExecutor(8) as pool:
        results = list(pool.map(lambda n: classify(repo, n, tips[n], tips[default], pulls, facts), others))
    rows = [{'branch': n, 'commit': tips[n], 'verdict': v, 'reasons': why, 'pull_request': number, 'missing_files': lost}
            for n, (v, why, number, lost) in zip(others, results)]
    return {'repository': repo.slug, 'default_branch': default, 'default_commit': tips[default],
            'auto_delete': meta.get('delete_branch_on_merge'), 'pages_unknown': facts['pages'] == '', 'branches': rows}


def report(result):
    rows, base = result['branches'], result['default_branch']
    lines = [f'# {result["repository"]}', '',
             f'{len(rows)} branches besides {code(base)}, compared with {code(result["default_commit"][:12])}.']
    if result['auto_delete'] is False:
        lines.append('GitHub does not delete branches after a merge here. Turning that on stops most leftovers.')
    if result['pages_unknown']:
        lines.append('The branch that GitHub Pages publishes from could not be read. Check it before deleting anything.')
    for verdict, heading in HEADINGS.items():
        group = [r for r in rows if r['verdict'] == verdict]
        if group:
            lines += ['', f'## {verdict} ({len(group)})', '', heading, '', '| Branch | Commit | Evidence |', '|---|---|---|']
        for row in group:
            extra = ''
            if row['missing_files']:
                names, more = row['missing_files'][:3], len(row['missing_files']) - 3
                extra = ': ' + ', '.join(map(code, names)) + (f' and {more} more' if more > 0 else '')
            lines.append(f'| {code(row["branch"])} | {code(row["commit"][:12])} | {"; ".join(row["reasons"])}{extra} |')
    return '\n'.join(lines) + '\n'


def read_list(path):
    wanted, bad = {}, []
    for count, line in enumerate(Path(path).read_text(encoding='utf-8').split('\n'), 1):
        if not line.strip() or line.startswith('#'):
            continue
        match = LINE.fullmatch(line.strip())
        if match:
            wanted.setdefault(match.group(1), []).append(match.groups()[1:])
        else:
            bad.append(str(count))
    if bad:
        raise AuditError(f'{path}: cannot read line {", ".join(bad)}; expected OWNER/REPO BRANCH FULL_COMMIT')
    return wanted


def recheck(path):
    """Compare an approved list with GitHub now. Returns (report, True when nothing changed)."""
    groups = {'READY': [], 'GONE': [], 'MOVED': [], 'IN USE': []}
    for slug, items in read_list(path).items():
        meta = api(f'repos/{slug}')
        if meta['full_name'].lower() != slug.lower():
            raise AuditError(f'{slug} is now {meta["full_name"]}; make a new list')
        default = meta['default_branch']
        live = {b['name']: b for b in pages(f'repos/{slug}/branches')}
        opened = pages(f'repos/{slug}/pulls?state=open')
        busy = {p['base']['ref'] for p in opened} | {p['head']['ref'] for p in opened if same_repo(p['head'], slug)}
        for name, commit in items:
            state = ('GONE' if name not in live else 'IN USE' if name in busy | {default} or live[name].get('protected')
                     else 'MOVED' if live[name]['commit']['sha'] != commit else 'READY')
            groups[state].append(f'{slug} {code(name)} {commit[:12]}')
    meaning = {'READY': 'still at the approved commit and not in use', 'GONE': 'already deleted',
               'MOVED': 'holds new commits, so the approval no longer covers it',
               'IN USE': 'an open pull request uses it, or it is protected'}
    lines = [f'# Approved list against GitHub: {len(groups["READY"])} of {sum(map(len, groups.values()))} ready']
    for state, items in groups.items():
        if items:
            lines += ['', f'## {state} ({len(items)}): {meaning[state]}', ''] + [f'- {i}' for i in items]
    return '\n'.join(lines) + '\n', not (groups['MOVED'] or groups['IN USE'])


def main(argv=None):
    parser = argparse.ArgumentParser(description='Sort leftover GitHub branches. Read-only.')
    parser.add_argument('clones', nargs='*', metavar='PATH[=OWNER/REPO]', help='full clones of the repositories')
    parser.add_argument('--hours', type=float, default=24, help='keep branches with a commit newer than this (default 24)')
    parser.add_argument('--json', metavar='FILE', help='also write every result to this file')
    parser.add_argument('--list', metavar='FILE', help='also write the DONE branches with full commits to a new file')
    parser.add_argument('--recheck', metavar='FILE', help='compare an approved list with GitHub now; needs no clone')
    args = parser.parse_args(argv)
    if bool(args.recheck) == bool(args.clones):
        parser.error('give either clones to audit or --recheck FILE')
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    try:
        if args.recheck:
            text, unchanged = recheck(args.recheck)
            print(text, end='')
            return 0 if unchanged else 1
        results = []
        for item in args.clones:
            path, _, slug = item.partition('=')
            results.append(audit(Repo(path, slug), args.hours))
            print(report(results[-1]))
        if args.json:
            Path(args.json).write_text(json.dumps(results, indent=1) + '\n', encoding='utf-8')
        if args.list:
            lines = ['# OWNER/REPO BRANCH COMMIT. Evidence for a decision, not permission to delete.']
            lines += [f'{r["repository"]} {b["branch"]} {b["commit"]} {"; ".join(b["reasons"])}'
                      for r in results for b in r['branches'] if b['verdict'] == DONE]
            with open(args.list, 'x', encoding='utf-8') as out:  # Never over a list someone already edited.
                out.write('\n'.join(lines) + '\n')
    except (AuditError, OSError) as exc:
        print(f'Stopped, nothing was changed: {exc}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
