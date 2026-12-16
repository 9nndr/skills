import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


TOOL = Path(__file__).resolve().parents[1] / 'tools/mermaid_preflight.py'


class MermaidPreflightTest(unittest.TestCase):
    def run_tool(self, markdown, *options):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'example.md'
            path.write_bytes(markdown.encode('utf-8'))
            return subprocess.run([sys.executable, '-B', str(TOOL), str(path), *options],
                                  capture_output=True, text=True, timeout=15)

    def test_ignores_examples_inside_comments_and_non_mermaid_fences(self):
        markdown = (
            'Literal `<!--` in text\n'
            '<!--\n```mermaid\nflowchart TD\nA[\n```\n-->\n'
            '````text\n```mermaid\nflowchart TD\nA[\n```\n````\n'
            '~~~mermaid\nflowchart TD\nA["label with ]"] -->|all (literal| B\n~~~~\n'
            '```mermaid\nsequenceDiagram\nloop Each message\nA->>B: Example\nend\n```\n'
        )
        result = self.run_tool(markdown, '--strict')
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report['status'], 'PASS')
        self.assertEqual(report['sha256'], hashlib.sha256(markdown.encode('utf-8')).hexdigest())
        self.assertEqual(report['diagrams'], [
            {'kind': 'flowchart', 'line': 14},
            {'kind': 'sequenceDiagram', 'line': 18},
        ])
        self.assertEqual(report['findings'], [])

    def test_flags_flow_and_sequence_errors_with_line_numbers(self):
        markdown = ('```mermaid\nflowchart TD\nA[unexpected)\n```\n'
                    '```mermaid\nsequenceDiagram\nalt Retry\nA->>B: Example\n```\n')
        result = self.run_tool(markdown)
        self.assertEqual(result.returncode, 1, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report['status'], 'FAIL')
        self.assertEqual(report['findings'], [
            {'severity': 'FAIL', 'code': 'mismatched_bracket', 'line': 3},
            {'severity': 'FAIL', 'code': 'unclosed_sequence_block', 'line': 7},
        ])

    def test_reports_incomplete_coverage_and_strict_mode(self):
        for markdown, code in (
            ('plain text\n', 'no_complete_diagram'),
            ('```mermaid\n%% comment\n```\n', 'empty_diagram'),
            ('```mermaid\npie\n```\n', 'unsupported_diagram'),
            ('```mermaid\nflowchart TD\n', 'unclosed_fence'),
            ('<!-- no close\n', 'unclosed_html_comment'),
        ):
            with self.subTest(code=code):
                warning = self.run_tool(markdown)
                self.assertEqual(warning.returncode, 2, warning.stderr)
                report = json.loads(warning.stdout)
                self.assertEqual(report['status'], 'WARNING')
                self.assertIn(code, {item['code'] for item in report['findings']})
                strict = self.run_tool(markdown, '--strict')
                self.assertEqual(strict.returncode, 1, strict.stderr)
                self.assertEqual(json.loads(strict.stdout)['status'], 'FAIL')

    def test_missing_input_is_an_error_without_a_report(self):
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / 'missing.md'
            result = subprocess.run([sys.executable, '-B', str(TOOL), str(missing)],
                                    capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, '')
        self.assertIn('error:', result.stderr)
