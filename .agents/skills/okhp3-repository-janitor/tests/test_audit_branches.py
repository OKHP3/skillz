"""Audit branches of a synthetic repository, with a stand-in for the GitHub CLI."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/audit_branches.py'
FAKE_GH = '''#!{python}
import json, sys
path = sys.argv[2]
data = json.load(open({data!r}))
bare, _, query = path.partition('?')
if bare not in data:
    sys.exit('HTTP 404: ' + bare)
value = data[bare]
if 'state=open' in query:
    value = [p for p in value if p['state'] == 'open']
if 'page=' in query:
    page = int(query.split('&page=' if '&page=' in query else 'page=')[-1])
    value = value[(page - 1) * 100:page * 100]
print(json.dumps(value))
'''


@unittest.skipIf(os.name == 'nt', 'the stand-in GitHub CLI needs a POSIX shell')
class AuditTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        config = self.root / 'gitconfig'
        config.write_text('[user]\nname=Test\nemail=test@example.invalid\n[init]\ndefaultBranch=main\n')
        self.env = dict(HOME=str(self.root), GIT_CONFIG_GLOBAL=str(config), GIT_CONFIG_NOSYSTEM='1',
                        GIT_AUTHOR_DATE='2020-01-01T00:00:00Z', GIT_COMMITTER_DATE='2020-01-01T00:00:00Z',
                        PATH=f'{self.root / "bin"}{os.pathsep}{os.environ["PATH"]}')
        self.remote, self.work, self.clone = (self.root / n for n in ('remote.git', 'work', 'clone'))
        self.run_ok('git', 'init', '-q', '--bare', str(self.remote))
        self.git('config', 'uploadpack.allowAnySHA1InWant', 'true', path=self.remote)
        self.run_ok('git', 'clone', '-q', str(self.remote), str(self.work))
        self.pulls, self.protected, self.meta = [], set(), {'default_branch': 'main', 'fork': False,
                                                            'full_name': 'o/r', 'delete_branch_on_merge': False}
        self.extra = {}
        self.commit({'log.md': 'one\n', 'code.txt': 'a\n'})
        self.git('push', '-q', 'origin', 'main')
        self.run_ok('git', 'clone', '-q', str(self.remote), str(self.clone))

    def run_ok(self, *command):
        return subprocess.run(command, check=True, capture_output=True, text=True, env=self.env).stdout.strip()

    def git(self, *args, path=None):
        return self.run_ok('git', '-C', str(path or self.work), *args)

    def commit(self, files):
        for name, text in files.items():
            (self.work / name).write_text(text)
        self.git('add', '-A')
        self.git('commit', '-q', '--allow-empty', '-m', 'change')
        return self.git('rev-parse', 'HEAD')

    def branch(self, name, files, start='main'):
        self.git('checkout', '-q', '-B', name, start)
        sha = self.commit(files)
        self.git('push', '-q', '-f', 'origin', name)
        return sha

    def on_main(self, *merge):
        """Run a merge (or nothing) on main, push it and return the new commit."""
        self.git('checkout', '-q', 'main')
        if merge:
            self.git('merge', '-q', *merge)
            if '--squash' in merge:
                self.git('commit', '-q', '-m', 'squash')
        self.git('push', '-q', 'origin', 'main')
        return self.git('rev-parse', 'HEAD')

    def pull(self, number, name, sha, state='closed', merge=None, target='main', owner='o/r'):
        self.pulls.append({'number': number, 'state': state, 'merged_at': '2020-01-02T00:00:00Z' if merge else None,
                           'merge_commit_sha': merge, 'base': {'ref': target},
                           'head': {'ref': name, 'sha': sha, 'repo': {'full_name': owner}}})
        self.git('push', '-q', '-f', 'origin', f'{sha}:refs/pull/{number}/head')

    def call(self, *args, code=0):
        names = self.git('for-each-ref', '--format=%(refname:short) %(objectname)', 'refs/heads', path=self.remote)
        data = {'repos/o/r': self.meta, 'repos/o/r/pulls': self.pulls, 'repos/o/r/branches': [
            {'name': n, 'commit': {'sha': s}, 'protected': n in self.protected}
            for n, s in (line.split() for line in names.splitlines())]}
        data.update(self.extra)
        source = self.root / 'data.json'
        source.write_text(json.dumps(data))
        (self.root / 'bin').mkdir(exist_ok=True)
        gh = self.root / 'bin/gh'
        gh.write_text(FAKE_GH.format(python=sys.executable, data=str(source)))
        gh.chmod(0o755)
        result = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, env=self.env)
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        return result

    def audit(self, *args):
        out = self.root / 'out.json'
        self.call(f'{self.clone}=o/r', '--json', str(out), *args)
        return {b['branch']: b for b in json.loads(out.read_text())[0]['branches']}

    def expect(self, name, verdict, words, *args):
        row = self.audit(*args)[name]
        self.assertEqual(row['verdict'], verdict, row)
        self.assertIn(words, '; '.join(row['reasons']))
        return row

    def test_merge_commit_is_done(self):
        self.branch('a', {'a.txt': 'x\n'})
        self.on_main('--no-ff', 'a')
        self.expect('a', 'DONE', 'every commit is in the default branch')

    def test_squash_is_done_even_after_main_changed_the_same_file(self):
        sha = self.branch('a', {'code.txt': 'b\n'})
        merge = self.on_main('--squash', 'a')
        self.pull(1, 'a', sha, merge=merge)
        self.commit({'code.txt': 'c\n'})
        self.on_main()
        row = self.expect('a', 'DONE', 'exact commit that pull request #1 merged')
        self.assertEqual(row['pull_request'], 1)

    def test_name_reused_after_the_merge_is_not_done(self):
        sha = self.branch('a', {'a.txt': 'x\n'})
        merge = self.on_main('--squash', 'a')
        self.pull(1, 'a', sha, merge=merge)
        self.branch('a', {'new.txt': 'only here\n'})
        row = self.expect('a', 'NO PULL REQUEST', 'moved since pull request #1 merged')
        self.assertEqual(row['missing_files'], ['new.txt'])

    def test_merge_recorded_by_github_but_absent_from_main_is_not_done(self):
        sha = self.branch('a', {'a.txt': 'x\n'})
        other = self.branch('side', {'s.txt': 's\n'})
        self.pull(1, 'a', sha, merge=other, target='side')
        self.expect('a', 'REVIEW', 'pull request #1 was merged into `side`')

    def test_same_content_without_a_pull_request_is_done(self):
        self.branch('a', {'a.txt': 'x\n'})
        self.git('checkout', '-q', 'main')
        self.commit({'a.txt': 'x\n', 'b.txt': 'y\n'})
        self.on_main()
        self.expect('a', 'DONE', 'merging it would change nothing')

    def test_closed_pull_request_needs_review_and_names_what_main_lacks(self):
        sha = self.branch('a', {'a.txt': 'x\n', 'code.txt': 'b\n'})
        self.pull(1, 'a', sha)
        self.git('checkout', '-q', 'main')
        self.commit({'a.txt': 'x\n'})
        self.on_main()
        row = self.expect('a', 'REVIEW', '1 of 2 changed files differ')
        self.assertEqual(row['missing_files'], ['code.txt'])

    def test_work_combined_into_a_squashed_pull_request_is_named_but_not_called_done(self):
        sha = self.branch('a', {'a.txt': 'x\n'})
        self.pull(1, 'a', sha)
        both = self.branch('both', {'a.txt': 'changed\n'}, start='a')
        merge = self.on_main('--squash', 'both')
        self.pull(2, 'both', both, merge=merge)
        self.git('push', '-q', 'origin', ':refs/heads/both')
        self.expect('a', 'REVIEW', 'inside pull request #2, which was merged')

    def test_unpublished_work_is_flagged_as_a_possible_only_copy(self):
        self.branch('a', {'a.txt': 'x\n'})
        self.expect('a', 'NO PULL REQUEST', '1 of 1 changed files differ')
        self.assertIn('may be the only copy', self.call(f'{self.clone}=o/r').stdout)

    def test_unrelated_history_is_not_done(self):
        self.git('checkout', '-q', '--orphan', 'a')
        self.commit({'z.txt': 'z\n'})
        self.git('push', '-q', 'origin', 'a')
        self.expect('a', 'NO PULL REQUEST', 'changed files differ')

    def test_same_name_in_a_fork_does_not_count(self):
        sha = self.branch('a', {'a.txt': 'x\n'})
        self.pull(1, 'a', sha, merge=self.on_main(), owner='someone/r')
        self.expect('a', 'NO PULL REQUEST', '1 of 1')

    def test_same_commit_merged_under_another_branch_name_is_done(self):
        sha = self.branch('a', {'a.txt': 'x\n'})
        merge = self.on_main('--squash', 'a')
        self.pull(1, 'older-name', sha, merge=merge)
        self.git('checkout', '-q', 'main')
        self.commit({'a.txt': 'y\n'})
        self.on_main()
        self.expect('a', 'DONE', 'exact commit that pull request #1 merged')

    def test_work_added_and_taken_out_again_is_not_done(self):
        self.branch('a', {'proto.py': 'idea\n'})
        self.git('rm', '-q', 'proto.py')
        self.git('commit', '-q', '-m', 'take it out')
        self.git('push', '-q', 'origin', 'a')
        self.expect('a', 'NO PULL REQUEST', 'the work in its 2 commits may be nowhere else')

    def test_local_merge_settings_cannot_fake_a_result(self):
        self.branch('a', {'code.txt': 'b\n'})
        self.git('checkout', '-q', 'main')
        self.commit({'code.txt': 'c\n'})
        self.on_main()
        self.git('config', 'merge.ours.driver', 'true', path=self.clone)
        (self.clone / '.git/info').mkdir(exist_ok=True)
        (self.clone / '.git/info/attributes').write_text('* merge=ours\n')
        self.expect('a', 'NO PULL REQUEST', '1 of 1')
        (self.clone / '.git/info/attributes').unlink()
        self.git('config', 'merge.default', 'ours', path=self.clone)
        self.expect('a', 'NO PULL REQUEST', '1 of 1')

    def test_line_ending_settings_cannot_fake_a_result(self):
        self.branch('a', {'code.txt': 'a\r\n'})
        for key, value in (('merge.renormalize', 'true'), ('core.autocrlf', 'true')):
            self.git('config', key, value, path=self.clone)
        self.expect('a', 'NO PULL REQUEST', '1 of 1')

    def test_replaced_history_cannot_fake_a_result(self):
        sha = self.branch('a', {'a.txt': 'x\n'})
        self.git('fetch', '-q', 'origin', path=self.clone)
        fake = self.git('commit-tree', 'origin/main^{tree}', '-p', sha, '-m', 'fake', path=self.clone)
        self.git('replace', 'origin/main', fake, path=self.clone)
        self.expect('a', 'NO PULL REQUEST', '1 of 1')
        (self.clone / '.git/info').mkdir(exist_ok=True)
        (self.clone / '.git/info/grafts').write_text(f'{self.git("rev-parse", "main")} {sha}\n')
        self.assertIn('grafts', self.call(f'{self.clone}=o/r', code=2).stderr)

    def test_renamed_repository_still_sees_its_open_pull_requests(self):
        self.branch('a', {})
        self.pull(1, 'a', self.git('rev-parse', 'a'), state='open', owner='o/new')
        self.meta['full_name'] = 'o/new'
        names = [{'name': n, 'commit': {'sha': self.git('rev-parse', n)}} for n in ('main', 'a')]
        self.extra.update({'repos/o/new/pulls': self.pulls, 'repos/o/new/branches': names})
        self.expect('a', 'KEEP', 'open pull request #1')
        approved = self.root / 'approved.txt'
        approved.write_text(f'o/r a {self.git("rev-parse", "a")}\n')
        self.assertIn('o/r is now o/new', self.call('--recheck', str(approved), code=2).stderr)

    def test_release_and_publishing_branches_are_kept(self):
        names = ('gh-pages', 'production', 'release/1.0', 'v1.2.x', 'site')
        for name in names:
            self.branch(name, {})
        self.meta['has_pages'] = True
        self.extra['repos/o/r/pages'] = {'source': {'branch': 'site'}}
        self.assertEqual({n: r['verdict'] for n, r in self.audit().items()}, dict.fromkeys(names, 'KEEP'))
        self.extra.clear()
        self.assertIn('could not be read', self.call(f'{self.clone}=o/r').stdout)

    def test_second_page_of_pull_requests_counts(self):
        sha = self.branch('a', {})
        self.pulls = [{'number': n, 'state': 'closed', 'merged_at': None, 'merge_commit_sha': None, 'base': {'ref': 'main'},
                       'head': {'ref': 'x', 'sha': '0' * 40, 'repo': None}} for n in range(2, 102)]
        self.pull(1, 'a', sha, state='open', owner='O/R')
        self.expect('a', 'KEEP', 'open pull request #1')

    def test_unavailable_merged_head_does_not_stop_the_audit(self):
        sha = self.branch('a', {'a.txt': 'x\n'})
        self.pull(1, 'b', sha, merge=self.git('rev-parse', 'main'))
        self.pulls[0]['head']['sha'] = '1' * 40
        self.expect('a', 'NO PULL REQUEST', '1 of 1')

    def test_used_protected_and_recent_branches_are_kept(self):
        for name in ('head', 'target', 'locked'):
            self.branch(name, {})
        self.pull(1, 'head', self.git('rev-parse', 'head'), state='open', target='target')
        self.protected.add('locked')
        self.env.update(GIT_COMMITTER_DATE='')
        self.branch('fresh', {})
        rows = self.audit()
        self.assertEqual({n: r['verdict'] for n, r in rows.items()},
                         dict.fromkeys(('head', 'target', 'locked', 'fresh'), 'KEEP'))
        self.assertIn('open pull request #1', rows['head']['reasons'])
        self.assertIn('target of open pull request #1', rows['target']['reasons'])
        self.assertIn('merging it would change nothing', rows['fresh']['reasons'])
        self.assertEqual(self.audit('--hours', '0')['fresh']['verdict'], 'DONE')

    def test_every_branch_of_a_fork_is_kept(self):
        self.branch('a', {})
        self.meta['fork'] = True
        self.expect('a', 'KEEP', 'this is a fork')

    def test_more_than_one_page_of_branches(self):
        for n in range(101):
            self.git('branch', f'n{n}', 'main')
        self.git('push', '-q', 'origin', '--all')
        self.assertEqual(len(self.audit()), 101)

    def test_nothing_in_the_clone_or_on_the_remote_changes(self):
        self.branch('a', {'a.txt': 'x\n'})
        before = [self.git('for-each-ref', path=p) for p in (self.clone, self.remote)]
        self.audit()
        self.assertEqual(before, [self.git('for-each-ref', path=p) for p in (self.clone, self.remote)])
        self.assertEqual(self.git('status', '--porcelain', path=self.clone), '')
        self.assertFalse((self.clone / '.git/FETCH_HEAD').exists())

    def test_shallow_clone_is_refused(self):
        self.commit({'code.txt': 'b\n'})
        self.on_main()
        shallow = self.root / 'shallow'
        self.run_ok('git', 'clone', '-q', '--depth', '1', f'file://{self.remote}', str(shallow))
        self.assertIn('shallow', self.call(f'{shallow}=o/r', code=2).stderr)

    def test_branch_names_cannot_break_the_table(self):
        self.branch('a|b`c', {})
        out = self.call(f'{self.clone}=o/r').stdout
        self.assertIn('| `a?b?c` |', out)
        self.assertIn('characters that a shell could act on', out)

    def test_approved_list_is_rechecked(self):
        for name in ('ready', 'gone', 'moved', 'used'):
            self.branch(name, {})
        approved = self.root / 'approved.txt'
        self.call(f'{self.clone}=o/r', '--list', str(approved))
        self.assertIn('exists', self.call(f'{self.clone}=o/r', '--list', str(approved), code=2).stderr)
        self.assertIn('4 of 4 ready', self.call('--recheck', str(approved)).stdout)
        self.git('push', '-q', 'origin', ':refs/heads/gone')
        self.assertIn('3 of 4 ready', self.call('--recheck', str(approved)).stdout)
        self.branch('moved', {'m.txt': 'm\n'})
        self.pull(1, 'used', self.git('rev-parse', 'used'), state='open')
        out = self.call('--recheck', str(approved), code=1).stdout
        for state in ('1 of 4 ready', '## READY (1)', '## GONE (1)', '## MOVED (1)', '## IN USE (1)'):
            self.assertIn(state, out)

    def test_recheck_holds_protected_default_and_target_branches(self):
        for name in ('locked', 'target'):
            self.branch(name, {})
        self.protected.add('locked')
        self.pull(1, 'x', self.git('rev-parse', 'main'), state='open', target='target')
        approved = self.root / 'approved.txt'
        approved.write_text(''.join(f'o/r {n} {self.git("rev-parse", n)}\n' for n in ('locked', 'target', 'main')))
        self.assertIn('## IN USE (3)', self.call('--recheck', str(approved), code=1).stdout)

    def test_list_with_a_short_commit_is_refused(self):
        approved = self.root / 'approved.txt'
        approved.write_text('o/r a 1234567\n')
        self.assertIn('cannot read line 1', self.call('--recheck', str(approved), code=2).stderr)

    def test_unrelated_settings_are_not_passed_to_git_or_gh(self):
        seen, gh = self.root / 'seen.json', self.root / 'bin/gh'
        gh.parent.mkdir(exist_ok=True)
        gh.write_text(f'#!{sys.executable}\nimport json, os\njson.dump(sorted(os.environ), open({str(seen)!r}, "w"))\n')
        gh.chmod(0o755)
        env = dict(self.env, OTHER_SECRET='x', GIT_DIR='/nowhere', GH_TOKEN='y')
        subprocess.run([sys.executable, str(SCRIPT), f'{self.clone}=o/r'], capture_output=True, env=env)
        names = json.loads(seen.read_text())
        self.assertIn('GH_TOKEN', names)
        self.assertFalse({'OTHER_SECRET', 'GIT_DIR'} & set(names))


if __name__ == '__main__':
    unittest.main()
