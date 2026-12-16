"""Summarize explicitly supplied Maven Surefire XML reports."""

import argparse
import hashlib
import json
import os
import re
import stat
import sys
import xml.etree.ElementTree as ET


MAX_REPORT_BYTES = 64 * 1024 * 1024
COUNTERS = (
    'tests', 'executed', 'passed', 'skipped', 'failures', 'errors',
    'rerun_marked_cases', 'rerun_markers',
)
OUTCOMES = {'skipped': 'skipped', 'failure': 'failures', 'error': 'errors'}
RERUN_TAGS = {'flakyFailure', 'flakyError', 'rerunFailure', 'rerunError'}


def file_version(info):
    return info.st_size, info.st_mtime_ns, info.st_ctime_ns


def read_report(path):
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NONBLOCK), 'rb') as source:
        before = os.fstat(source.fileno())
        if not stat.S_ISREG(before.st_mode):
            raise ValueError('expected a regular file')
        if before.st_size > MAX_REPORT_BYTES:
            raise ValueError('report exceeds the 64 MiB limit')
        data = source.read(MAX_REPORT_BYTES + 1)
        if len(data) > MAX_REPORT_BYTES:
            raise ValueError('report exceeds the 64 MiB limit')
        if file_version(before) != file_version(os.fstat(source.fileno())):
            raise ValueError('report changed during the read')
    return (before.st_dev, before.st_ino), data


class ReportTree(ET.TreeBuilder):
    def doctype(self, name, public_id, system_id):
        raise ValueError('DOCTYPE declarations are unsupported')


def parse_report(data):
    xml = data.decode('utf-8-sig')
    try:
        suite = ET.fromstring(xml, parser=ET.XMLParser(target=ReportTree()))
    except ET.ParseError as exc:
        line, column = exc.position
        raise ValueError(f'invalid XML at line {line}, column {column}') from None
    cases = suite.findall('testcase')
    if suite.tag != 'testsuite' or suite.find('.//testsuite') is not None or len(cases) != len(suite.findall('.//testcase')):
        raise ValueError('expected one testsuite with direct testcase children')

    counts = dict.fromkeys(COUNTERS, 0)
    for case in cases:
        outcomes = [OUTCOMES[child.tag] for child in case if child.tag in OUTCOMES]
        if len(outcomes) > 1:
            raise ValueError('a testcase has conflicting terminal outcomes')
        counts[outcomes[0] if outcomes else 'passed'] += 1
        counts['tests'] += 1
        markers = sum(child.tag in RERUN_TAGS for child in case)
        counts['rerun_marked_cases'] += bool(markers)
        counts['rerun_markers'] += markers
    counts['executed'] = counts['tests'] - counts['skipped']

    for name in ('tests', 'skipped', 'failures', 'errors'):
        value = suite.get(name, '')
        if not re.fullmatch(r'[0-9]{1,20}', value) or int(value) != counts[name]:
            raise ValueError(f'testsuite {name} count disagrees with testcase results')
    return {'sha256': hashlib.sha256(data).hexdigest(), **counts}


def summarize(paths):
    reports = []
    seen = set()
    for position, path in enumerate(paths, 1):
        try:
            identity, data = read_report(path)
            if identity in seen:
                raise ValueError('the same file was specified more than once')
            seen.add(identity)
            reports.append(parse_report(data))
        except OSError as exc:
            raise ValueError(f'report {position}: {exc.strerror}') from None
        except UnicodeDecodeError:
            raise ValueError(f'report {position}: expected UTF-8 XML') from None
        except ValueError as exc:
            raise ValueError(f'report {position}: {exc}') from None

    totals = {name: sum(report[name] for report in reports) for name in COUNTERS}
    return {'status': 'PARSED_ONLY', 'totals': totals, 'reports': reports}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', required=True, action='append', metavar='XML')
    args = parser.parse_args(argv)
    try:
        result = summarize(args.report)
    except ValueError as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
