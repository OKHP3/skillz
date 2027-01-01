"""Plan merges for a synthetic repository, with a stand-in for the GitHub CLI."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/plan_merges.py'
FAKE_GH = '''#!{python}
import json, sys
path = sys.argv[2]
data = json.load(open({data!r}))
bare, _, query = path.partition('?')
if bare not in data:
    sys.exit('HTTP 404: ' + bare)
value = data[bare]
if 'page=' in query and not query.endswith('page=1'):
    value = [] if isinstance(value, list) else {{key: [] for key in value}}
print(json.dumps(value))
'''
SKILL = '---\nname: a\nmetadata:\n  version: "{}"\n---\n{}\n'


@unittest.skipIf(os.name == 'nt', 'the stand-in GitHub CLI needs a POSIX shell')
class PlanTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        config = self.root / 'gitconfig'
        config.write_text('[user]\nname=Test\nemail=test@example.invalid\n[init]\ndefaultBranch=main\n')
        self.env = {'PATH': f'{self.root / "bin"}{os.pathsep}{os.environ["PATH"]}', 'HOME': str(self.root),
                    'GIT_CONFIG_GLOBAL': str(config), 'GIT_CONFIG_NOSYSTEM': '1'}
        self.remote, self.work = self.root / 'remote.git', self.root / 'work'
        subprocess.run(['git', 'init', '-q', '--bare', str(self.remote)], check=True, env=self.env)
        subprocess.run(['git', 'clone', '-q', str(self.remote), str(self.work)], check=True,
                       env=self.env, capture_output=True)
        self.pulls, self.data = [], {'repos/o/r': {'default_branch': 'main'}}
        self.commit({'log.md': 'one\n', 'code.txt': 'a\n', 's/SKILL.md': SKILL.format('1.0.0', 'x\n' * 9 + 'end')})
        self.git('push', '-q', 'origin', 'main')
        self.clone = self.root / 'clone'
        subprocess.run(['git', 'clone', '-q', str(self.remote), str(self.clone)], check=True, env=self.env)

    def git(self, *args, path=None):
        return subprocess.run(['git', '-C', str(path or self.work), *args], check=True,
                              capture_output=True, text=True, env=self.env).stdout.strip()

    def commit(self, files):
        for name, text in files.items():
            (self.work / name).parent.mkdir(parents=True, exist_ok=True)
            (self.work / name).write_text(text)
        self.git('add', '-A')
        self.git('commit', '-qm', 'change')
        return self.git('rev-parse', 'HEAD')

    def pull(self, number, files, start='main', target='main', checks=None, **extra):
        self.git('checkout', '-q', '-B', f'b{number}', start)
        sha = self.commit(files)
        self.git('push', '-q', 'origin', f'{sha}:refs/pull/{number}/head')
        entry = {'number': number, 'title': f'Change {number}', 'html_url': f'https://example.invalid/{number}',
                 'draft': False, 'user': {'type': 'User'}, 'base': {'ref': target},
                 'head': {'sha': sha, 'ref': f'b{number}', 'repo': {'full_name': 'o/r'}}}
        self.pulls.append({**entry, **extra})
        self.checks(sha, checks or {'test': 'success'})
        return sha

    def checks(self, sha, checks):
        self.data[f'repos/o/r/commits/{sha}/check-runs'] = {
            'check_runs': [{'name': name, 'conclusion': result} for name, result in checks.items()]}
        self.data[f'repos/o/r/commits/{sha}/status'] = {'statuses': []}

    def update_main(self, files):
        self.git('checkout', '-q', 'main')
        self.commit(files)
        self.git('push', '-q', 'origin', 'main')

    def run_plan(self, *args, base_checks=None, code=0):
        base = self.git('rev-parse', 'main')
        self.checks(base, base_checks or {'test': 'success'})
        self.data['repos/o/r/git/ref/heads/main'] = {'object': {'sha': base}}
        self.data['repos/o/r/pulls'] = self.pulls
        source = self.root / 'data.json'
        source.write_text(json.dumps(self.data))
        (self.root / 'bin').mkdir(exist_ok=True)
        gh = self.root / 'bin/gh'
        gh.write_text(FAKE_GH.format(python=sys.executable, data=str(source)))
        gh.chmod(0o755)
        result = subprocess.run([sys.executable, str(SCRIPT), f'{self.clone}=o/r', *args],
                                capture_output=True, text=True, env=self.env)
        self.assertEqual(result.returncode, code, result.stderr)
        return result

    def plan(self, **kwargs):
        return json.loads(self.run_plan('--json', **kwargs).stdout)[0]

    def results(self, plan):
        return [(s['number'], s['result']) for s in plan['steps']]

    def test_larger_change_goes_first_and_the_clash_is_named(self):
        self.pull(1, {'log.md': 'small\n'})
        self.pull(2, {'log.md': 'large\n', 'new.txt': 'n\n'})
        self.pull(3, {'code.txt': 'b\n'})
        plan = self.plan()
        self.assertEqual(self.results(plan), [(2, 'clean'), (1, 'conflict'), (3, 'clean')])
        self.assertEqual(plan['steps'][1]['clashes_with'], [2])
        self.assertEqual(plan['steps'][1]['conflicts'], ['log.md'])
        self.assertEqual(plan['shared_files'], [{'file': 'log.md', 'pull_requests': [1, 2]}])

    def test_combined_commit_holds_exactly_the_clean_steps(self):
        self.pull(1, {'one.txt': '1\n'})
        self.pull(2, {'two.txt': '2\n'})
        tip = self.plan()['combined_sha']
        names = self.git('ls-tree', '--name-only', tip, path=self.clone).split()
        self.assertEqual(names, ['code.txt', 'log.md', 'one.txt', 's', 'two.txt'])

    def test_squash_merged_work_adds_nothing(self):
        self.pull(1, {'one.txt': '1\n'})
        self.pull(2, {'two.txt': '2\n'})
        self.pull(3, {'two.txt': '2\n', 'three.txt': '3\n'})
        self.update_main({'one.txt': '1\n'})
        plan = self.plan()
        self.assertEqual(self.results(plan), [(3, 'clean'), (2, 'adds nothing'), (1, 'adds nothing')])
        self.assertEqual([s.get('covered_by') for s in plan['steps']], [None, 'earlier steps', 'the base'])

    def test_stacked_work_waits_for_its_base_and_containment_is_reported(self):
        self.pull(1, {'one.txt': '1\n'})
        self.pull(2, {'two.txt': '2\n', 'three.txt': '3\n'}, start='b1', target='b1')
        plan = self.plan()
        self.assertEqual(self.results(plan), [(1, 'clean'), (2, 'clean')])
        self.assertEqual(plan['pull_requests']['2']['contains'], [1])

    def test_stack_on_a_conflict_and_unknown_target_are_held(self):
        self.pull(1, {'log.md': 'x\n'})
        self.pull(2, {'two.txt': '2\n'}, start='b1', target='b1')
        self.pull(3, {'three.txt': '3\n'}, target='release')
        self.update_main({'log.md': 'y\n'})
        plan = self.plan()
        self.assertEqual(dict(self.results(plan)), {1: 'conflict', 2: 'held', 3: 'held'})
        self.assertIn('conflicts with the base in `log.md`', self.run_plan().stdout)

    def test_drafts_failures_and_bots_go_later(self):
        self.pull(1, {'1': '1'}, checks={'test': 'failure'})
        self.pull(2, {'2': '2'}, draft=True)
        self.pull(3, {'3': '3'}, user={'type': 'Bot'})
        self.pull(4, {'4': '4'}, checks={'test': None})
        self.pull(5, {'5': '5'}, checks={'known': 'failure', 'test': 'success'})
        plan = self.plan(base_checks={'known': 'failure'})
        self.assertEqual([n for n, _ in self.results(plan)], [5, 4, 2, 1, 3])
        self.assertEqual(plan['pull_requests']['5']['known_failures'], ['known'])
        self.assertEqual(plan['pull_requests']['1']['new_failures'], ['test'])

    def test_versions_that_merge_cleanly_but_collide(self):
        body = ['x\n' * 9 + 'end'] * 2
        self.pull(1, {'s/SKILL.md': SKILL.format('1.1.0', body[0]), 's/a.txt': 'a\n'})
        self.pull(2, {'s/SKILL.md': SKILL.format('1.1.0', body[1]), 's/b.txt': 'b\n'})
        plan = self.plan()
        self.assertEqual([r for _, r in self.results(plan)], ['clean', 'clean'])
        self.assertEqual([(n['kind'], n['claims']) for n in plan['versions']],
                         [('same number claimed twice', {'1': '1.1.0', '2': '1.1.0'})])

    def test_version_not_above_a_base_that_moved_on(self):
        self.pull(1, {'s/SKILL.md': SKILL.format('1.1.0', 'x\n' * 9 + 'end'), 's/a.txt': 'a\n'})
        self.update_main({'s/SKILL.md': SKILL.format('1.10.0', 'x\n' * 9 + 'end')})
        self.assertEqual([(n['kind'], n['base']) for n in self.plan()['versions']],
                         [('not above the base', '1.10.0')])

    def test_contained_work_is_not_a_rival_version(self):
        self.pull(1, {'s/SKILL.md': SKILL.format('1.1.0', 'end')})
        self.pull(2, {'s/SKILL.md': SKILL.format('1.2.0', 'end')}, start='b1')
        self.assertEqual(self.plan()['versions'], [])

    def test_clone_and_remote_are_left_alone(self):
        self.pull(1, {'one.txt': '1\n'})
        (self.clone / 'mine.txt').write_text('unsaved\n')

        def state():
            files = {p.name for p in (self.clone / '.git').iterdir()}
            return (self.git('for-each-ref', path=self.clone), self.git('status', '--porcelain', path=self.clone),
                    self.git('rev-parse', 'HEAD', path=self.clone), files, self.git('for-each-ref', path=self.remote))
        before = state()
        self.run_plan()
        self.assertEqual(state(), before)

    def test_titles_cannot_add_markup(self):
        self.pull(1, {'one.txt': '1\n'}, title='a | b\n<img src=x> @someone [x](y)')
        row = next(l for l in self.run_plan().stdout.splitlines() if l.startswith('| 1 |'))
        self.assertIn(r'a \| b \<img src=x\> \@someone \[x\](y)', row)

    def test_stack_clashes_after_a_squash_but_not_after_a_merge_commit(self):
        self.pull(1, {'code.txt': 'b\n'})
        self.pull(2, {'code.txt': 'c\n'}, start='b1', target='b1')
        self.assertEqual(self.results(self.plan()), [(1, 'clean'), (2, 'conflict')])
        merged = json.loads(self.run_plan('--json', '--method', 'merge').stdout)[0]
        self.assertEqual(self.results(merged), [(1, 'clean'), (2, 'clean')])

    def test_conflicts_with_base_and_with_a_step_are_told_apart(self):
        self.pull(1, {'log.md': 'big\n', 'code.txt': 'b\n', 'n.txt': 'n\n'})
        self.pull(2, {'log.md': 'small\n', 'code.txt': 'c\n'})
        self.pull(3, {'s/SKILL.md': 'gone\n'})
        self.update_main({'s/SKILL.md': 'moved\n'})
        text = self.run_plan().stdout
        self.assertIn('conflicts with #1 in `code.txt`, `log.md`', text)
        self.assertIn('conflicts with the base in `s/SKILL.md`', text)

    def test_contained_step_that_conflicts_alone_does_not_stop_the_plan(self):
        self.pull(1, {'code.txt': 'c\n'})
        self.update_main({'code.txt': 'b\n'})
        self.pull(2, {'x': 'x\n', 'y': 'y\n', 'code.txt': 'd\n'})
        self.assertEqual(dict(self.results(self.plan())), {1: 'conflict', 2: 'clean'})

    def test_union_merge_setting_is_ignored_like_github_does(self):
        self.update_main({'.gitattributes': 'log.md merge=union\n'})
        self.pull(1, {'log.md': 'one\ntwo\n'})
        self.pull(2, {'log.md': 'one\nthree\n'})
        self.git('pull', '-q', 'origin', 'main', path=self.clone)
        self.assertEqual(self.results(self.plan()), [(1, 'clean'), (2, 'conflict')])

    def test_empty_draft_is_not_called_covered(self):
        self.git('checkout', '-q', '-B', 'seed', 'main')
        self.git('commit', '-q', '--allow-empty', '-m', 'plan')
        self.pull(1, {'one.txt': '1\n'})
        sha = self.git('rev-parse', 'seed')
        self.git('push', '-q', 'origin', f'{sha}:refs/pull/2/head')
        self.pulls.append({**self.pulls[0], 'number': 2, 'head': {'sha': sha, 'ref': 'seed', 'repo': None}, 'user': None})
        self.checks(sha, {})
        self.assertEqual(dict(self.results(self.plan())), {1: 'clean', 2: 'empty'})

    def test_stack_that_restores_the_base_still_counts_after_a_merge_commit(self):
        self.pull(1, {'code.txt': 'b\n'})
        self.pull(2, {'code.txt': 'a\n'}, start='b1', target='b1')
        plan = json.loads(self.run_plan('--json', '--method', 'merge').stdout)[0]
        self.assertEqual(self.results(plan), [(1, 'clean'), (2, 'clean')])
        self.assertEqual(self.git('show', f'{plan["combined_sha"]}:code.txt', path=self.clone), 'a')

    def test_unrelated_target_branch_is_held_without_losing_the_plan(self):
        self.pull(1, {'code.txt': 'b\n'})
        self.git('checkout', '-q', '--orphan', 'pages')
        self.commit({'s/SKILL.md': SKILL.format('9.0.0', 'site')})
        self.pull(2, {'index.html': 'site\n'}, start='pages', target='pages')
        plan = self.plan()
        self.assertEqual(self.results(plan), [(1, 'clean'), (2, 'held')])
        self.assertEqual(plan['versions'], [])
        self.assertIn('shares no history with the base', self.run_plan().stdout)

    def test_unrelated_history_aimed_at_the_base_is_an_error(self):
        self.git('checkout', '-q', '--orphan', 'other')
        self.commit({'index.html': 'site\n'})
        self.pull(1, {'index.html': 'new\n'}, start='other')
        self.assertIn('--unshallow', self.run_plan(code=1).stderr)

    def test_unrelated_settings_are_not_passed_to_git_or_gh(self):
        env = dict(self.env, OTHER_SECRET='x', GIT_DIR='/nowhere', GH_TOKEN='y')
        seen = self.root / 'seen.json'
        self.run_plan()
        gh = self.root / 'bin/gh'
        gh.write_text(f'#!{sys.executable}\nimport json, os\njson.dump(sorted(os.environ), open({str(seen)!r}, "w"))\n')
        subprocess.run([sys.executable, str(SCRIPT), f'{self.clone}=o/r'], capture_output=True, env=env)
        names = json.loads(seen.read_text())
        self.assertIn('GH_TOKEN', names)
        self.assertFalse({'OTHER_SECRET', 'GIT_DIR'} & set(names))

    def test_any_failure_counts_when_checks_share_a_name(self):
        sha = self.pull(1, {'one.txt': '1\n'})
        self.data[f'repos/o/r/commits/{sha}/check-runs']['check_runs'] = [
            {'name': 'build', 'conclusion': 'failure'}, {'name': 'build', 'conclusion': 'success'}]
        self.assertEqual(self.plan()['pull_requests']['1']['new_failures'], ['build'])

    def test_only_still_knows_what_a_stack_rests_on(self):
        self.pull(1, {'one.txt': '1\n'})
        self.pull(2, {'two.txt': '2\n'}, start='b1', target='b1')
        self.assertIn('stacked on #1', self.run_plan('--only', '2').stdout)

    def test_unread_repository_is_named_in_the_report(self):
        self.assertIn('Not read, so not planned', self.run_plan('--only', '9', code=1).stdout)

    def test_moved_head_unknown_number_and_missing_data_fail(self):
        self.pull(1, {'one.txt': '1\n'})
        self.assertIn('not open: #9', self.run_plan('--only', '9', code=1).stderr)
        self.pulls[0]['head'] = dict(self.pulls[0]['head'], sha='1' * 40)
        self.assertIn('branch moved', self.run_plan(code=1).stderr)

    def test_no_open_pull_requests(self):
        self.assertIn('No open pull requests.', self.run_plan().stdout)


if __name__ == '__main__':
    unittest.main()
