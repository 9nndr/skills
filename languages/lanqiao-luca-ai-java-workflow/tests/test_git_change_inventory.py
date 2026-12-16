import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


TOOL = Path(__file__).resolve().parents[1] / 'tools' / 'git_change_inventory.py'


class GitChangeInventoryTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.repo = Path(scratch.name)
        self.env = {key: value for key, value in os.environ.items() if not key.startswith('GIT_')}
        self.git('init', '-b', 'main')
        self.git('config', 'user.name', 'Example Author')
        self.git('config', 'user.email', 'author@example.invalid')
        self.git('config', 'commit.gpgsign', 'false')
        self.write('both.txt', 'start')
        self.write('conflict.txt', 'start')
        self.write('.gitignore', 'ignored.txt\n')
        self.git('add', '.')
        self.git('commit', '-m', 'Base fixture')
        self.base = self.git('rev-parse', 'HEAD').stdout.strip()

    def git(self, *arguments, check=True):
        return subprocess.run(
            ['git', '-C', str(self.repo), *arguments],
            capture_output=True, text=True, check=check, env=self.env,
        )

    def write(self, name, contents):
        (self.repo / name).write_text(contents, encoding='utf-8')

    def run_tool(self, base, repo=None, env=None):
        return subprocess.run(
            [sys.executable, '-B', str(TOOL), '--repo', str(repo or self.repo), '--base', base],
            capture_output=True, text=True, env=self.env if env is None else env,
        )

    def assert_inventory(self, expected):
        index = self.repo / '.git' / 'index'
        index_before = index.read_bytes()
        result = self.run_tool(self.base)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), expected)
        self.assertEqual(index.read_bytes(), index_before)
        self.assertEqual(self.git('rev-parse', 'HEAD').stdout.strip(), expected['head'])

    def test_commit_and_worktree_layers_preserve_unusual_names(self):
        self.write('committed.txt', 'new')
        self.git('add', 'committed.txt')
        self.git('commit', '-m', 'Commit fixture')
        head = self.git('rev-parse', 'HEAD').stdout.strip()
        self.git('mv', 'conflict.txt', 'renamed.txt')
        self.write('both.txt', 'staged')
        self.git('add', 'both.txt')
        self.write('both.txt', 'unstaged')
        strange_name = '草稿 space\nnext.txt'
        self.write(strange_name, 'untracked')
        self.write('ignored.txt', 'ignored')
        self.assert_inventory({
            'base': self.base, 'head': head, 'commits': [head],
            'committed_paths': ['committed.txt'],
            'staged': ['both.txt', 'conflict.txt', 'renamed.txt'],
            'unstaged': ['both.txt'], 'untracked': [strange_name], 'conflicts': [],
        })
        self.assertEqual((self.repo / 'both.txt').read_text(), 'unstaged')
        self.assertEqual((self.repo / strange_name).read_text(), 'untracked')

    def test_conflict_is_reported_separately_and_own_history_is_retained(self):
        self.git('checkout', '-b', 'other')
        self.write('conflict.txt', 'from other\n')
        self.git('commit', '-am', 'Other fixture')
        other = self.git('rev-parse', 'HEAD').stdout.strip()
        self.git('checkout', 'main')
        self.write('conflict.txt', 'from main\n')
        self.git('commit', '-am', 'Main fixture')
        head = self.git('rev-parse', 'HEAD').stdout.strip()
        self.assertEqual(self.git('merge', 'other', check=False).returncode, 1)
        self.assert_inventory({
            'base': self.base, 'head': head, 'commits': [head],
            'committed_paths': ['conflict.txt'],
            'staged': [], 'unstaged': [], 'untracked': [], 'conflicts': ['conflict.txt'],
        })
        result = self.run_tool(other)
        self.assertEqual(result.returncode, 2)
        self.assertIn('ancestor', result.stderr)
        self.assertEqual(result.stdout, '')

    def test_rejects_short_refs_subdirectories_and_environment_redirects(self):
        subdir = self.repo / 'nested'
        subdir.mkdir()
        env = {**self.env, 'GIT_INDEX_FILE': 'fixture-private-value'}
        for result, reason in (
            (self.run_tool('HEAD'), 'full commit SHA'),
            (self.run_tool(self.base, repo=subdir), 'worktree root'),
            (self.run_tool(self.base, env=env), 'GIT_INDEX_FILE'),
        ):
            self.assertEqual(result.returncode, 2)
            self.assertIn(reason, result.stderr)
            self.assertNotIn('fixture-private-value', result.stderr)
            self.assertEqual(result.stdout, '')

    def test_clean_repository_at_baseline(self):
        self.assert_inventory({
            'base': self.base, 'head': self.base, 'commits': [],
            'committed_paths': [], 'staged': [], 'unstaged': [], 'untracked': [], 'conflicts': [],
        })
