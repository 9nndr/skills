import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


TOOL = Path(__file__).resolve().parents[1] / 'tools' / 'surefire_tally.py'


class SurefireTallyTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)

    def report(self, name, body, tests, skipped=0, failures=0, errors=0):
        path = self.root / name
        path.write_text(
            f'<testsuite tests="{tests}" skipped="{skipped}" failures="{failures}" errors="{errors}">'
            f'{body}</testsuite>',
            encoding='utf-8',
        )
        return path

    def tally(self, *reports):
        command = [sys.executable, '-B', str(TOOL)]
        for report in reports:
            command.extend(['--report', str(report)])
        return subprocess.run(command, capture_output=True, text=True)

    def test_multiple_reports_and_terminal_outcomes(self):
        first = self.report(
            'TEST-first.xml',
            '<testcase name="fictional-private"><flakyFailure/></testcase>'
            '<testcase><skipped/></testcase>',
            tests=2, skipped=1,
        )
        second = self.report(
            'TEST-second.xml',
            '<testcase><failure/><rerunFailure/></testcase><testcase><error/></testcase>',
            tests=2, failures=1, errors=1,
        )
        result = self.tally(first, second)
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        self.assertEqual(output['status'], 'PARSED_ONLY')
        self.assertEqual(output['totals'], {
            'tests': 4, 'executed': 3, 'passed': 1, 'skipped': 1, 'failures': 1,
            'errors': 1, 'rerun_marked_cases': 2, 'rerun_markers': 2,
        })
        self.assertRegex(output['reports'][0]['sha256'], r'^[0-9a-f]{64}$')
        self.assertNotIn('fictional-private', result.stdout)
        self.assertNotIn(str(first), result.stdout)

    def test_empty_report_and_duplicate_file_alias(self):
        empty = self.report('TEST-empty.xml', '', tests=0)
        output = json.loads(self.tally(empty).stdout)
        self.assertTrue(all(value == 0 for value in output['totals'].values()))
        alias = self.root / 'alias.xml'
        os.link(empty, alias)
        result = self.tally(empty, alias)
        self.assertEqual(result.returncode, 2)
        self.assertIn('same file', result.stderr)
        self.assertEqual(result.stdout, '')

    def test_inconsistent_malformed_and_missing_reports_fail_closed(self):
        bad_summary = self.report('TEST-mismatch.xml', '<testcase/>', tests=2)
        malformed = self.root / 'malformed.xml'
        malformed.write_text('<testsuite><testcase>', encoding='utf-8')
        doctype = self.root / 'doctype.xml'
        doctype.write_text('<!DOCTYPE testsuite><testsuite/>', encoding='utf-8')
        conflict = self.report('conflict.xml', '<testcase><failure/><error/></testcase>', 1)
        for path, message in (
            (bad_summary, 'count disagrees'),
            (malformed, 'invalid XML'),
            (doctype, 'DOCTYPE'),
            (conflict, 'conflicting terminal outcomes'),
            (self.root / 'missing.xml', 'report 1'),
        ):
            with self.subTest(path=path.name):
                result = self.tally(path)
                self.assertEqual(result.returncode, 2)
                self.assertIn(message, result.stderr)
                self.assertEqual(result.stdout, '')
