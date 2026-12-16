import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


TOOL = Path(__file__).resolve().parents[1] / 'tools' / 'java_release_check.py'


class JavaReleaseCheckTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.compiler = self.root / 'javac'
        self.compiler.write_text(
            f'#!{sys.executable}\n' + """import os
from pathlib import Path
import sys
assert not ({'CLASSPATH', 'JDK_JAVAC_OPTIONS', 'JAVA_TOOL_OPTIONS',
             '_JAVA_OPTIONS', 'JDK_JAVA_OPTIONS'} & os.environ.keys())
args = sys.argv[1:]
assert '-proc:none' in args
for option in ('-classpath', '--source-path'):
    assert not list(Path(args[args.index(option) + 1]).iterdir())
assert Path(args[-1]).is_file()
release = args[args.index('--release') + 1]
if release == '11':
    print('fixture API unavailable', file=sys.stderr)
    sys.exit(1)
if release == '17':
    Path(args[args.index('-d') + 1], 'Example.class').write_bytes(b'class fixture')
    sys.exit(0)
sys.exit(2)
""",
            encoding='utf-8',
        )
        self.compiler.chmod(0o700)
        self.source = self.root / 'Example.java'
        self.source.write_text('class Example {}\n', encoding='utf-8')

    def check(self, release, *sources):
        command = [sys.executable, '-B', str(TOOL), '--javac', str(self.compiler),
                   '--release', str(release)]
        for source in sources:
            command.extend(['--source', str(source)])
        env = {**os.environ, 'JDK_JAVAC_OPTIONS': '-fixture-injection', 'CLASSPATH': '/fixture'}
        return subprocess.run(command, env=env, capture_output=True, text=True)

    def test_compiles_with_explicit_isolated_sources(self):
        result = self.check(17, self.source)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {
            'status': 'COMPILED', 'target_release': 17,
            'source_sha256': [hashlib.sha256(self.source.read_bytes()).hexdigest()],
            'class_count': 1,
        })
        self.assertFalse((self.root / 'Example.class').exists())

    def test_rejection_is_not_an_unknown_or_success(self):
        rejected = self.check(11, self.source)
        self.assertEqual(rejected.returncode, 1, rejected.stderr)
        self.assertEqual(json.loads(rejected.stdout)['status'], 'REJECTED')
        self.assertIn('fixture API unavailable', rejected.stderr)
        unknown = self.check(100, self.source)
        self.assertEqual(unknown.returncode, 2)
        self.assertEqual(unknown.stdout, '')

    def test_rejects_duplicate_missing_and_non_source_inputs(self):
        for paths in ((self.source, self.source), (self.root / 'Missing.java',), (self.compiler,)):
            with self.subTest(paths=paths):
                result = self.check(17, *paths)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, '')
