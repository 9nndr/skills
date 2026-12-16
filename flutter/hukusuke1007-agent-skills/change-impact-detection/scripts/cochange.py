#!/usr/bin/env python3
"""Git 履歴から、修正の多いファイルと、別ディレクトリで一緒に変わるファイルの組を出す。

作業ツリーは読まず、ブランチも切り替えない。`git log <ref>`、`git ls-tree <ref>`、`git patch-id` だけを使う。
同じ差分（patch-id が同じ）のコミットは、別のブランチへの取り込み直しとして1件に数える。
"""

import argparse
import collections
import itertools
import os
import re
import subprocess
import sys

DEFAULT_SKIP = (
    r"(pnpm-lock\.yaml$|package-lock\.json$|npm-shrinkwrap\.json$|\.lock$|go\.sum$|"
    r"\.md$|\.snap$|(^|/)(__generated__|generated)/|\.generated\.|\.g\.dart$|\.freezed\.dart$|"
    r"\.pb\.go$|_pb2\.py$|\.min\.(js|css)$|(^|/)dist/|(^|/)package\.json$|\.log$|"
    r"^docs/|^design/|^vendor/|\.png$|\.jpe?g$|\.svg$)"
)
DEFAULT_TEST = r"(\.test\.|\.spec\.|_test\.|_spec\.|(^|/)test_|(^|/)(tests?|spec|e2e|__tests__)/)"
DEFAULT_FIX = r"^(hotfix|revert)\b|\bfix(e[sd])?\b|\bbugs?\b|修正|バグ|不具合"
HEAD = "\x1e"
SEP = "\x1f"


def git(repo, *args):
    return subprocess.run(
        ["git", "-C", repo, "-c", "core.quotePath=false", *args],
        check=True,
        capture_output=True,
        text=True,
        errors="replace",
    ).stdout


def patch_ids(repo, ref, since):
    args = ["git", "-C", repo, "log", ref, "--no-merges", "-p", "--format=commit %H"]
    if since:
        args.append(f"--since={since}")
    args.append("--")
    log = subprocess.run(args, check=True, capture_output=True)
    done = subprocess.run(["git", "-C", repo, "patch-id", "--stable"], input=log.stdout, check=True, capture_output=True)
    ids = {}
    for line in done.stdout.decode().splitlines():
        patch, sha = line.split()
        ids[sha] = patch
    return ids


def read_commits(repo, ref, since):
    args = ["log", ref, "--no-merges", "--name-only", "--date=short", f"--format={HEAD}%H{SEP}%ad{SEP}%an{SEP}%s"]
    if since:
        args.append(f"--since={since}")
    args.append("--")
    commits = []
    for line in git(repo, *args).split("\n"):
        if line.startswith(HEAD):
            sha, date, author, subject = line[1:].split(SEP, 3)
            commits.append({"sha": sha, "date": date, "author": author, "subject": subject, "files": []})
        elif line:
            commits[-1]["files"].append(line)
    return commits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", help="Git リポジトリのパス")
    parser.add_argument("--ref", default="HEAD", help="調べるコミットやブランチ（例: origin/main）")
    parser.add_argument("--since", help="この日以降のコミットだけを数える（git log --since に渡す。例: YYYY-MM-DD）")
    parser.add_argument("--min-co", type=int, default=7, help="一緒に変わった回数の下限")
    parser.add_argument("--min-conf", type=float, default=0.45, help="少ないほうの変更回数に対する割合の下限")
    parser.add_argument("--max-files", type=int, default=25, help="これより多くのファイルを変えたコミットは組の集計から除く")
    parser.add_argument("--top", type=int, default=60, help="各表に出す行数")
    parser.add_argument("--skip", default=DEFAULT_SKIP, help="除くパスの正規表現（渡すと既定を置き換える。足すときは --extra-skip）")
    parser.add_argument("--extra-skip", help="既定に足して除くパスの正規表現（例: ^legacy/）")
    parser.add_argument("--test", default=DEFAULT_TEST, help="テストと見なすパスの正規表現（集計から除く）")
    parser.add_argument("--fix", default=DEFAULT_FIX, help="修正コミットと見なす件名の正規表現")
    args = parser.parse_args()

    skip = re.compile(args.skip)
    extra_skip = re.compile(args.extra_skip) if args.extra_skip else None
    test = re.compile(args.test)
    fix = re.compile(args.fix, re.I)

    all_commits = read_commits(args.repo, args.ref, args.since)
    ids = patch_ids(args.repo, args.ref, args.since)
    seen = set()
    commits = []
    for commit in all_commits:
        patch = ids.get(commit["sha"])
        if patch and patch in seen:
            continue
        if patch:
            seen.add(patch)
        commits.append(commit)
    duplicates = len(all_commits) - len(commits)
    existing = set(git(args.repo, "ls-tree", "-r", "--name-only", args.ref, "--").splitlines())
    resolved = git(args.repo, "rev-parse", "--short", args.ref).strip()

    changes = collections.Counter()
    fixes = collections.Counter()
    pair_changes = collections.Counter()
    together = collections.Counter()
    fix_commits = 0

    for commit in commits:
        is_fix = bool(fix.search(commit["subject"]))
        fix_commits += is_fix
        sources = sorted(
            {
                path
                for path in commit["files"]
                if path in existing
                and not skip.search(path)
                and not test.search(path)
                and not (extra_skip and extra_skip.search(path))
            }
        )
        for path in sources:
            changes[path] += 1
            fixes[path] += is_fix
        if len(sources) > args.max_files:
            continue
        for path in sources:
            pair_changes[path] += 1
        for left, right in itertools.combinations(sources, 2):
            if os.path.dirname(left) != os.path.dirname(right):
                together[(left, right)] += 1

    print(f"# 対象: {args.ref} ({resolved})  マージを除くコミット: {len(commits)}  修正コミット（件名で判定）: {fix_commits}  除いた取り込み直し（差分が同じ）: {duplicates}")
    print()
    print("## 修正の多いファイル（修正/変更）")
    for path, count in fixes.most_common(args.top):
        if count:
            print(f"{count}/{changes[path]}\t{path}")

    rows = []
    for (left, right), count in together.items():
        if count < args.min_co:
            continue
        confidence = count / min(pair_changes[left], pair_changes[right])
        if confidence >= args.min_conf:
            rows.append((count, confidence, left, right))
    rows.sort(key=lambda row: (-row[0], -row[1]))

    print()
    print(f"## 別ディレクトリで一緒に変わるファイルの組（{len(rows)}組。回数 / 割合 / 修正の回数）")
    for count, confidence, left, right in rows[: args.top]:
        print(f"{count}\t{confidence:.2f}\tfix {fixes[left]}/{changes[left]}, {fixes[right]}/{changes[right]}\t{left}\t{right}")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(error.stderr)
