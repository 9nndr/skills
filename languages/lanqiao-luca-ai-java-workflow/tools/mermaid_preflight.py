"""Run a limited structure check on Mermaid blocks in a Markdown document."""

import argparse
import hashlib
import json
import os
import re
import stat
import sys


FENCE = re.compile(r'^ {0,3}(`{3,}|~{3,})(.*)$')
INLINE_CODE = re.compile(r'(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)')
BRACKETS = {')': '(', ']': '[', '}': '{'}
SEQUENCE_BLOCKS = {'alt', 'opt', 'loop', 'par', 'critical', 'break', 'rect', 'box'}
MAX_BYTES = 4 * 1024 * 1024


def finding(severity, code, line):
    return {'severity': severity, 'code': code, 'line': line}


def strip_html_comments(line, number, comment_start):
    parts = []
    while line:
        if comment_start is not None:
            closing = line.find('-->')
            if closing < 0:
                return ''.join(parts), comment_start
            parts.append(' ' * (closing + 3))
            line = line[closing + 3:]
            comment_start = None
        else:
            if '<!--' not in line:
                parts.append(line)
                break
            visible = INLINE_CODE.sub(lambda match: ' ' * len(match[0]), line)
            opening = visible.find('<!--')
            if opening < 0:
                parts.append(line)
                break
            parts.append(line[:opening])
            line = line[opening:]
            comment_start = number
    return ''.join(parts), comment_start


def flow_findings(statements):
    stack = []
    quoted = None
    quote_line = None
    for number, text in statements:
        escaped = False
        for char in text:
            if quoted:
                if escaped:
                    escaped = False
                elif char == '\\':
                    escaped = True
                elif char == quoted:
                    quoted = None
            elif char in ('"', '|'):
                quoted, quote_line = char, number
            elif char in BRACKETS.values():
                stack.append((char, number))
            elif char in BRACKETS:
                if not stack or stack.pop()[0] != BRACKETS[char]:
                    return [finding('FAIL', 'mismatched_bracket', number)]
    problems = []
    if quoted:
        problems.append(finding('FAIL', 'unclosed_label', quote_line))
    if stack:
        problems.append(finding('FAIL', 'unclosed_bracket', stack[-1][1]))
    return problems


def sequence_findings(statements):
    stack = []
    problems = []
    for number, text in statements:
        token = text.split()[0]
        if token in SEQUENCE_BLOCKS:
            stack.append(number)
        elif text.rstrip(';') == 'end':
            if stack:
                stack.pop()
            else:
                problems.append(finding('FAIL', 'unmatched_sequence_end', number))
    problems.extend(finding('FAIL', 'unclosed_sequence_block', line) for line in stack)
    return problems


def check_diagram(first_line, body):
    statements = [(line, text.strip()) for line, text in body if text.strip() and not text.lstrip().startswith('%%')]
    kind = 'empty'
    if not statements:
        problems = [finding('WARNING', 'empty_diagram', first_line)]
    else:
        (header_line, header), *rest = statements
        kind = header.split()[0].rstrip(';')
        if kind in ('flowchart', 'graph'):
            # Keep inline declarations after the direction/first semicolon in scope.
            problems = flow_findings(statements)
        elif kind == 'sequenceDiagram':
            problems = sequence_findings(rest)
        else:
            kind = 'unsupported'
            problems = [finding('WARNING', 'unsupported_diagram', header_line)]
    return {'line': first_line, 'kind': kind}, problems


def scan(markdown):
    diagrams, problems = [], []
    fence = None
    comment_start = None
    body = []
    for number, line in enumerate(markdown.splitlines(), 1):
        if fence is not None:
            delimiter, language, first_line = fence
            match = FENCE.fullmatch(line)
            if (match and match[1][0] == delimiter[0] and len(match[1]) >= len(delimiter)
                    and not match[2].strip()):
                if language == 'mermaid':
                    diagram, issues = check_diagram(first_line, body)
                    diagrams.append(diagram)
                    problems.extend(issues)
                fence, body = None, []
            elif language == 'mermaid':
                body.append((number, line))
            continue

        visible, comment_start = strip_html_comments(line, number, comment_start)
        match = FENCE.fullmatch(visible)
        if match and (match[1][0] == '~' or '`' not in match[2]):
            info = match[2].split()
            fence = (match[1], info[0].lower() if info else '', number)

    if fence is not None:
        problems.append(finding('WARNING', 'unclosed_fence', fence[2]))
    if comment_start is not None:
        problems.append(finding('WARNING', 'unclosed_html_comment', comment_start))
    if not diagrams:
        problems.append(finding('WARNING', 'no_complete_diagram', None))
    return diagrams, problems


def read_markdown(path):
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NONBLOCK), 'rb') as source:
        before = os.fstat(source.fileno())
        if not stat.S_ISREG(before.st_mode):
            raise ValueError('expected a regular Markdown file')
        data = source.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError('Markdown exceeds the 4 MiB limit')
        after = os.fstat(source.fileno())
        if (before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (
            after.st_size, after.st_mtime_ns, after.st_ctime_ns,
        ):
            raise ValueError('Markdown changed while being read')
    return data


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('markdown', metavar='MARKDOWN')
    parser.add_argument('--strict', action='store_true', help='return failure when warnings are present')
    args = parser.parse_args(argv)
    try:
        data = read_markdown(args.markdown)
        diagrams, problems = scan(data.decode('utf-8-sig'))
    except UnicodeDecodeError:
        print('error: expected UTF-8 Markdown', file=sys.stderr)
        return 2
    except (OSError, ValueError) as exc:
        print(f'error: {exc.strerror if isinstance(exc, OSError) else exc}', file=sys.stderr)
        return 2

    status = 'PASS'
    if any(problem['severity'] == 'FAIL' for problem in problems) or (args.strict and problems):
        status = 'FAIL'
    elif problems:
        status = 'WARNING'
    print(json.dumps({
        'status': status, 'sha256': hashlib.sha256(data).hexdigest(),
        'diagrams': diagrams, 'findings': problems,
    }, indent=2))
    return {'PASS': 0, 'FAIL': 1, 'WARNING': 2}[status]


if __name__ == '__main__':
    sys.exit(main())
