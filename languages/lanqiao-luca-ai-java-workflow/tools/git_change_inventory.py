"""List a Git candidate's commits and worktree paths from a verified baseline."""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys


GIT_SELECTORS = {
    'GIT_DIR', 'GIT_COMMON_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE',
    'GIT_OBJECT_DIRECTORY', 'GIT_ALTERNATE_OBJECT_DIRECTORIES', 'GIT_NAMESPACE',
    'GIT_GRAFT_FILE', 'GIT_SHALLOW_FILE', 'GIT_REPLACE_REF_BASE', 'GIT_QUARANTINE_PATH',
    'GIT_CEILING_DIRECTORIES', 'GIT_DISCOVERY_ACROSS_FILESYSTEM', 'GIT_IMPLICIT_WORK_TREE',
    'GIT_EXEC_PATH', 'GIT_CONFIG',
}
CONFLICTS = {b'DD', b'AU', b'UD', b'UA', b'DU', b'AA', b'UU'}
FULL_COMMIT = re.compile(r'(?:[0-9a-fA-F]{40}|[0-9a-fA-F]{64})')


def git_environment():
    redirects = sorted(
        name for name in os.environ
        if name in GIT_SELECTORS or name.startswith('GIT_CONFIG_')
    )
    if redirects:
        raise ValueError(f'inherited Git selectors set: {", ".join(redirects)}')
    return {
        **os.environ,
        'GIT_OPTIONAL_LOCKS': '0',
        'GIT_NO_REPLACE_OBJECTS': '1',
        'GIT_NO_LAZY_FETCH': '1',
        'GIT_ALLOW_PROTOCOL': '',
    }


def git(repo, env, *arguments, allowed=(0,)):
    command = ['git', '-C', str(repo), '-c', 'core.fsmonitor=false', *arguments]
    try:
        result = subprocess.run(command, env=env, capture_output=True, timeout=30)
    except FileNotFoundError:
        raise ValueError('Git executable was not found') from None
    except subprocess.TimeoutExpired:
        raise ValueError(f'git {arguments[0]} timed out') from None
    if result.returncode not in allowed:
        raise ValueError(f'git {arguments[0]} failed (exit {result.returncode})')
    return result


def status_paths(raw):
    paths = {'staged': [], 'unstaged': [], 'untracked': [], 'conflicts': []}
    for entry in raw.split(b'\0')[:-1]:
        # XY can begin with a space for worktree-only changes.
        state, separator, name = entry[:2], entry[2:3], entry[3:]
        if separator != b' ' or not name:
            raise ValueError('unexpected Git porcelain status')
        path = os.fsdecode(name)
        if state == b'??':
            paths['untracked'].append(path)
        elif state in CONFLICTS:
            paths['conflicts'].append(path)
        else:
            if state[:1] != b' ':
                paths['staged'].append(path)
            if state[1:] != b' ':
                paths['unstaged'].append(path)
    return {name: sorted(items) for name, items in paths.items()}


def inventory(repo, base):
    if not FULL_COMMIT.fullmatch(base):
        raise ValueError('base must be a full commit SHA')
    base = base.lower()
    env = git_environment()
    repo = Path(repo).resolve(strict=True)
    root = git(repo, env, 'rev-parse', '--show-toplevel').stdout.removesuffix(b'\n')
    if Path(os.fsdecode(root)).resolve() != repo:
        raise ValueError('repo must point to the worktree root')
    if git(repo, env, 'rev-parse', '--is-shallow-repository').stdout.strip() != b'false':
        raise ValueError('shallow Git history cannot establish the candidate range')

    graft_path = git(repo, env, 'rev-parse', '--git-path', 'info/grafts').stdout.removesuffix(b'\n')
    try:
        graft_size = (repo / os.fsdecode(graft_path)).stat().st_size
    except FileNotFoundError:
        graft_size = 0
    if graft_size:
        raise ValueError('Git grafts alter the candidate history')

    head = git(repo, env, 'rev-parse', '--verify', 'HEAD^{commit}').stdout.decode('ascii').strip()
    base_commit = git(
        repo, env, 'rev-parse', '--verify', '--end-of-options', f'{base}^{{commit}}',
    ).stdout.decode('ascii').strip()
    if base != base_commit:
        raise ValueError('base must identify the commit itself')
    ancestor = git(repo, env, 'merge-base', '--is-ancestor', base, head, allowed=(0, 1))
    if ancestor.returncode == 1:
        raise ValueError('base must be an ancestor of HEAD')

    commits = git(repo, env, 'rev-list', '--topo-order', '--reverse', f'{base}..{head}').stdout
    changed = git(
        repo, env, 'diff', '--no-ext-diff', '--no-textconv', '--no-renames',
        '--ignore-submodules=dirty', '--name-only', '-z', base, head, '--',
    ).stdout
    worktree = git(
        repo, env, 'status', '--porcelain=v1', '-z', '--untracked-files=all',
        '--no-renames', '--ignore-submodules=dirty',
    ).stdout
    head_after = git(repo, env, 'rev-parse', '--verify', 'HEAD^{commit}').stdout.decode('ascii').strip()
    if head != head_after:
        raise ValueError('HEAD changed during inventory')
    return {
        'base': base,
        'head': head,
        'commits': commits.decode('ascii').splitlines(),
        'committed_paths': sorted(os.fsdecode(path) for path in changed.split(b'\0')[:-1]),
        **status_paths(worktree),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', metavar='WORKTREE_ROOT', required=True)
    parser.add_argument('--base', metavar='FULL_COMMIT_SHA', required=True)
    args = parser.parse_args(argv)
    try:
        result = inventory(args.repo, args.base)
    except (OSError, RuntimeError, ValueError) as exc:
        message = exc.strerror if isinstance(exc, OSError) else str(exc)
        print(f'error: {message}', file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
