"""Compile explicit Java sources against the platform APIs of a target release."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile


MAX_SOURCE_BYTES = 4 * 1024 * 1024
MAX_SOURCES = 64
JAVA_OPTIONS = {'CLASSPATH', 'JDK_JAVAC_OPTIONS', 'JAVA_TOOL_OPTIONS',
                '_JAVA_OPTIONS', 'JDK_JAVA_OPTIONS'}


def snapshot(source, destination):
    with os.fdopen(os.open(source, os.O_RDONLY | os.O_NONBLOCK), 'rb') as handle:
        before = os.fstat(handle.fileno())
        if not stat.S_ISREG(before.st_mode):
            raise ValueError('expected a regular Java source file')
        data = handle.read(MAX_SOURCE_BYTES + 1)
        if len(data) > MAX_SOURCE_BYTES:
            raise ValueError('source exceeds the 4 MiB limit')
        after = os.fstat(handle.fileno())
        if (before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (
            after.st_size, after.st_mtime_ns, after.st_ctime_ns,
        ):
            raise ValueError('source changed while being read')
    destination.write_bytes(data)
    return (before.st_dev, before.st_ino), hashlib.sha256(data).hexdigest()


def check_release(javac, release, sources):
    if release < 8:
        raise ValueError('target release must be at least 8')
    if len(sources) > MAX_SOURCES:
        raise ValueError('too many sources, maximum is 64')
    compiler = Path(javac)
    if not compiler.is_absolute() or not compiler.is_file() or not os.access(compiler, os.X_OK):
        raise ValueError('javac must identify a trusted executable by absolute path')
    env = {name: value for name, value in os.environ.items() if name not in JAVA_OPTIONS}
    with tempfile.TemporaryDirectory(prefix='java-release-check-') as directory:
        root = Path(directory)
        empty = root / 'empty'
        output = root / 'classes'
        empty.mkdir()
        output.mkdir()
        files = []
        digests = []
        seen = set()
        for index, item in enumerate(sources, 1):
            source = Path(item)
            if source.suffix != '.java':
                raise ValueError(f'source {index}: expected a .java file')
            folder = root / str(index)
            folder.mkdir()
            destination = folder / source.name
            try:
                identity, digest = snapshot(source, destination)
            except OSError as exc:
                raise ValueError(f'source {index}: {exc.strerror or "read failed"}') from None
            if identity in seen:
                raise ValueError(f'source {index}: the same source was supplied more than once')
            seen.add(identity)
            files.append(str(destination))
            digests.append(digest)
        arguments = [
            str(compiler), f'-J-Djava.io.tmpdir={root}', '--release', str(release),
            '-proc:none', '-encoding', 'UTF-8', '-classpath', str(empty),
            '--source-path', str(empty), '-d', str(output), *files,
        ]
        try:
            run = subprocess.run(arguments, cwd=root, env=env, capture_output=True, timeout=60)
        except subprocess.TimeoutExpired:
            raise ValueError('javac timed out') from None
        if run.stdout:
            sys.stderr.buffer.write(run.stdout)
        if run.stderr:
            sys.stderr.buffer.write(run.stderr)
        if run.returncode not in (0, 1):
            raise ValueError(f'javac could not complete the check (exit {run.returncode})')
        return run.returncode, {
            'status': 'COMPILED' if run.returncode == 0 else 'REJECTED',
            'target_release': release,
            'source_sha256': digests,
            'class_count': sum(1 for entry in output.rglob('*.class') if entry.is_file()),
        }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--javac', required=True, metavar='ABSOLUTE_PATH')
    parser.add_argument('--release', required=True, type=int)
    parser.add_argument('--source', required=True, action='append', metavar='JAVA_FILE')
    options = parser.parse_args(argv)
    try:
        code, result = check_release(options.javac, options.release, options.source)
    except (OSError, ValueError) as exc:
        print(f'error: {exc.strerror if isinstance(exc, OSError) else exc}', file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return code


if __name__ == '__main__':
    sys.exit(main())
