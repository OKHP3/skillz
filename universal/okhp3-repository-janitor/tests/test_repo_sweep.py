"""Build a deliberately messy synthetic machine and check every sweep verdict."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/repo_sweep.py'


class SweepTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.base = Path(cls.temp.name).resolve()
        cls.home, cls.remotes = cls.base / 'home', cls.base / 'remote/owner'
        cls.docs, cls.canon = cls.home / 'Documents', cls.home / 'mirrors'
        for path in (cls.docs, cls.canon, cls.remotes):
            path.mkdir(parents=True)
        config = cls.base / 'gitconfig'
        config.write_text('[user]\nname=Test\nemail=test@example.invalid\n'
                          '[init]\ndefaultBranch=main\n[protocol "file"]\nallow=always\n')
        cls.env = dict(os.environ, HOME=str(cls.home), USERPROFILE=str(cls.home),
                       GIT_CONFIG_GLOBAL=str(config), GIT_CONFIG_NOSYSTEM='1')
        cls.build()
        cls.before = cls.files()
        cls.live = cls.sweep('live')
        cls.after = cls.files()
        cls.offline = cls.sweep('offline', '--offline')
        cls.fetched = cls.sweep('fetched', '--fetch')

    @classmethod
    def git(cls, path, *args):
        return subprocess.run(['git', '-C', str(path), *args], check=True,
                              capture_output=True, text=True, env=cls.env).stdout.strip()

    @classmethod
    def commit(cls, path, name, text):
        (path / name).write_text(text)
        cls.git(path, 'add', '-A')
        cls.git(path, 'commit', '-qm', name)

    @classmethod
    def clone(cls, repo, name):
        cls.git(cls.docs, 'clone', '-q', str(cls.remotes / f'{repo}.git'), name)
        return cls.docs / name

    @classmethod
    def build(cls):
        for repo in ('alpha', 'beta', 'gamma', 'delta', 'gone'):
            bare = cls.remotes / f'{repo}.git'
            subprocess.run(['git', 'init', '-q', '--bare', str(bare)], check=True, env=cls.env)
            cls.git(cls.canon, 'clone', '-q', str(bare), repo)
            path = cls.canon / repo
            (path / 'package.json').write_text('{}\n')
            (path / '.gitignore').write_text('node_modules\n.env\n')
            cls.commit(path, 'README.md', f'hello {repo}\n')
            cls.git(path, 'push', '-q', 'origin', 'main')
        clean = cls.clone('alpha', 'clean')
        cls.commit(cls.clone('alpha', 'unpushed'), 'new.txt', 'x\n')
        (cls.clone('alpha', 'dirty') / 'only.txt').write_text('only copy\n')
        stash = cls.clone('alpha', 'stash')
        (stash / 'README.md').write_text('stashed\n')
        cls.git(stash, 'stash', '-q')
        (cls.clone('alpha', 'ignored') / '.env').write_text('PLACEHOLDER=1\n')
        cls.clone('alpha', 'outer')
        (cls.clone('beta', 'outer/inner') / 'n.txt').write_text('nested only\n')
        # Two commits on one file, then squashed on the remote.
        squash = cls.clone('beta', 'squashed')
        cls.git(squash, 'switch', '-qc', 'feature')
        cls.commit(squash, 'm.txt', 'one\n')
        cls.commit(squash, 'm.txt', 'two\n')
        cls.commit(cls.canon / 'beta', 'm.txt', 'two\n')
        cls.git(cls.canon / 'beta', 'push', '-q', 'origin', 'main')
        # A pushed branch later deleted on the remote: origin/lost is a leftover ref.
        pusher = cls.clone('gamma', 'pusher')
        cls.git(pusher, 'switch', '-qc', 'lost')
        cls.commit(pusher, 'lost.txt', 'last copy\n')
        cls.git(pusher, 'push', '-q', 'origin', 'lost')
        cls.clone('gamma', 'ghost')
        cls.git(cls.remotes / 'gamma.git', 'branch', '-qD', 'lost')
        shutil.rmtree(pusher)
        # Linked, detached, dead and orphaned worktrees.
        delta = cls.canon / 'delta'
        cls.git(delta, 'worktree', 'add', '-q', '-b', 'agent', str(cls.home / '.agent/delta'))
        cls.commit(cls.home / '.agent/delta', 'w.txt', 'worktree\n')
        cls.git(delta, 'worktree', 'add', '-q', '--detach', str(cls.base / 'outside'))
        cls.commit(cls.base / 'outside', 'd.txt', 'detached\n')
        cls.git(delta, 'worktree', 'add', '-q', '-b', 'dead', str(cls.home / 'dead'))
        shutil.rmtree(cls.home / 'dead')
        parent = cls.clone('beta', 'parent')
        cls.git(parent, 'worktree', 'add', '-q', '-b', 'o', str(cls.docs / 'orphan'))
        shutil.rmtree(parent)
        # Former clones with no .git, one a CRLF duplicate, one with a file of its own.
        for name in ('alpha-main (1)', 'alpha-copy'):
            shutil.copytree(clean, cls.docs / name, ignore=shutil.ignore_patterns('.git'))
        (cls.docs / 'alpha-main (1)/README.md').write_bytes(b'hello alpha\r\n')
        (cls.docs / 'alpha-copy/library').mkdir()
        (cls.docs / 'alpha-copy/library/x.js').write_text('unique\n')
        shutil.rmtree(cls.remotes / 'gone.git')
        subprocess.run(['git', 'init', '-q', str(cls.docs / 'noremote')], check=True, env=cls.env)
        cls.commit(cls.docs / 'noremote', 'a', 'a\n')

    @classmethod
    def files(cls):
        return {str(p): hashlib.sha256(p.read_bytes()).hexdigest()
                for root in (cls.home, cls.base / 'outside')
                for p in root.rglob('*') if p.is_file() and not p.is_symlink()}

    @classmethod
    def sweep(cls, name, *args):
        out = cls.base / 'reports' / name
        subprocess.run([sys.executable, str(SCRIPT), '--canonical', str(cls.canon),
                        '--out', str(out), *args], check=True, capture_output=True, env=cls.env)
        return json.loads((out / 'sweep.json').read_text(encoding='utf-8'))

    def verdict(self, sweep, path):
        rows = [r for r in sweep['folders'] if Path(r['path']) == path]
        self.assertEqual(len(rows), 1, path)
        return rows[0]['verdict']

    def test_verdicts(self):
        expected = {
            'RESCUE': ['unpushed', 'dirty', 'stash', 'outer/inner', 'ghost', 'alpha-copy', 'noremote'],
            'REVIEW': ['ignored', 'outer', 'squashed', 'orphan'],
            'SAFE TO RETIRE': ['clean', 'alpha-main (1)'],
        }
        for verdict, names in expected.items():
            for name in names:
                with self.subTest(name=name):
                    self.assertEqual(self.verdict(self.fetched, self.docs / name), verdict)
        for path in (self.home / '.agent/delta', self.base / 'outside', self.canon / 'gone'):
            with self.subTest(path=path):
                self.assertEqual(self.verdict(self.fetched, path), 'RESCUE')
        for name in ('alpha', 'beta', 'gamma'):
            self.assertEqual(self.verdict(self.fetched, self.canon / name), 'KEEP')

    def test_dead_worktree_registration_is_reported(self):
        self.assertEqual([Path(w['missing_path']).name for w in self.fetched['dead_worktrees']], ['dead'])

    def test_sweep_without_fetch_changes_no_file(self):
        self.assertEqual(self.before, self.after)

    def test_fetch_ignores_a_refspec_that_overwrites_local_branches(self):
        remote, path = self.base / 'refspec.git', self.base / 'refspec'
        subprocess.run(['git', 'init', '-q', '--bare', str(remote)], check=True, env=self.env)
        self.git(self.base, 'clone', '-q', str(remote), str(path))
        self.commit(path, 'f', '1\n')
        self.git(path, 'push', '-q', 'origin', 'main', 'main:work')
        self.git(path, 'switch', '-qc', 'work')
        self.commit(path, 'g', 'local only\n')
        self.git(path, 'switch', '-q', 'main')
        self.git(path, 'config', '--replace-all', 'remote.origin.fetch', '+refs/heads/work:refs/heads/work')
        before = self.git(path, 'for-each-ref', 'refs/heads')
        report = self.sweep('refspec', '--fetch', '--only', str(path))
        self.assertEqual(self.git(path, 'for-each-ref', 'refs/heads'), before)
        self.assertEqual(self.verdict(report, path), 'RESCUE')

    def test_offline_never_says_safe(self):
        self.assertNotIn('SAFE TO RETIRE', {r['verdict'] for r in self.offline['folders']})

    def test_combine_groups_a_retired_name_under_its_new_home(self):
        out = self.base / 'reports/combined'
        source = self.base / 'reports/fetched/sweep.json'
        subprocess.run([sys.executable, str(SCRIPT), '--combine', str(source), '--into', 'gone=alpha',
                        '--out', str(out)], check=True, capture_output=True, env=self.env)
        text = (out / 'combined-ledger.csv').read_text(encoding='utf-8-sig')
        names = [line.split(',')[0] for line in text.splitlines()[1:]]
        self.assertIn('alpha', names)
        self.assertNotIn('gone', names)


if __name__ == '__main__':
    unittest.main()
