"""Exercise the public SQLite plan case from a clean directory."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ENTRY = Path(__file__).resolve().parents[1] / 'workflows/examples/sql-execution-plan/run.py'


class SqlExecutionPlanTest(unittest.TestCase):
    def test_cli_produces_four_plans_for_the_same_ids(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run([sys.executable, '-B', str(ENTRY)], cwd=directory,
                                    capture_output=True, text=True, timeout=15)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertRegex(report['sqlite_version'], r'^\d+\.\d+')
            self.assertEqual(report['fixture_rows'], 3000)
            self.assertTrue(report['same_result_ids'])
            before = report['without_index']
            after = report['with_index']
            self.assertEqual(before['date_function']['access'], 'SCAN')
            self.assertEqual(before['half_open_interval']['access'], 'SCAN')
            self.assertEqual(after['date_function']['access'], 'SCAN')
            self.assertEqual(after['half_open_interval']['access'], 'SEARCH')
            self.assertIn('event_created_idx', after['half_open_interval']['plan'][0])
            for phase in (before, after):
                self.assertEqual(phase['date_function']['selected_rows'], 100)
                self.assertEqual(phase['half_open_interval']['selected_rows'], 100)
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_cli_does_not_accept_a_database_or_user_sql(self):
        result = subprocess.run([sys.executable, '-B', str(ENTRY), 'external.db'],
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, '')
