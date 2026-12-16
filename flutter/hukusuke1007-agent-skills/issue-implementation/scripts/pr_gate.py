#!/usr/bin/env python3
"""push と PR の前に、検査の結果（pr_check.py の出力）がそろっているかを調べる PRゲート。

使い方:
  pr_gate.py --config checks.json --repo {対象} --check tasks/.../pr-check-{略称}-1.md [--require e2e]

OK になるのは、次を全部満たすときだけ（終了コード 0）。満たさないものを並べて、終了コード 1 で終わる。
- 検査の結果のファイルがある。
- 結果を取ったコミットが、今の HEAD と同じで、コミットしていない変更が無い状態で流している。
- 今の作業ツリーにも、コミットしていない変更と、追跡していないファイルが無い。
- 検査の一覧で optional でない検査（lint、test など）が、全部「成功」で入っている。
- 流した検査は、最後に流した結果が全部「成功」である（実行中、失敗、上限時間は NG）。
- --require で名前を指定した検査が、成功で入っている。E2E を足す・直す PR と Issue の最後の PR では
  E2E を、DB スキーマ・ルール・トランザクションを変える PR と Issue の最後の PR では実物の DB で流すテストを指定する。
"""
import argparse
import json
import pathlib
import re
import subprocess
import sys

COMMIT = re.compile(r"のコミット `([0-9a-f]+)` で流した。(.*)")
ROW = re.compile(r"^\| `([^`|]+)` \| `.*` \| ([^|]+) \| [^|]* \| [^|]*\|$")


def git(repo, *args):
    done = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    return done.stdout.strip()


def load_checks(config):
    path = pathlib.Path(config)
    if not path.exists():
        sys.exit(f"[pr_gate] NG: 検査の一覧が無い（{path}）")
    return json.loads(path.read_text())["checks"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--check", required=True)
    parser.add_argument("--require", action="append", default=[])
    args = parser.parse_args()

    checks = load_checks(args.config)
    names = [c["name"] for c in checks]
    unknown = [name for name in args.require if name not in names]
    if unknown:
        sys.exit(f"[pr_gate] NG: 検査の一覧に無い名前: {'、'.join(unknown)}（あるのは {'、'.join(names)}）")

    repo = pathlib.Path(args.repo).resolve()
    check = pathlib.Path(args.check)
    if not check.exists():
        sys.exit(f"[pr_gate] NG: 検査の結果が無い（{check}）。pr_check.py を流す")

    head = git(repo, "rev-parse", "--short", "HEAD")
    problems = []
    if git(repo, "status", "--porcelain"):
        problems.append("今の作業ツリーに、コミットしていない変更か、追跡していないファイルがある")

    results = {}
    commits = []
    for line in check.read_text().splitlines():
        found = COMMIT.search(line)
        if found:
            commits.append(found.group(1))
            if "コミットしていない変更は無い" not in found.group(2):
                problems.append(f"コミット `{found.group(1)}` の結果は、コミットしていない変更がある状態で流している")
            continue
        row = ROW.match(line.strip())
        if row:
            status = row.group(2).strip()
            if status == "流していない" and row.group(1) in results:
                continue
            results[row.group(1)] = status

    if not commits:
        problems.append("結果のファイルに、流したコミットの記録が無い")
    for commit in sorted(set(commits)):
        if not (head.startswith(commit) or commit.startswith(head)):
            problems.append(
                f"結果を取ったコミット `{commit}` が、今の HEAD `{head}` と違う。"
                "コミットした後に、--only を付けずに全部を流し直す（古い結果の節は同じファイルに残るので、別のファイルに出すか消してから）"
            )
    for name, status in results.items():
        if status not in ("成功", "流していない"):
            problems.append(f"検査 `{name}` が成功していない（{status}）")
    for c in checks:
        if not c.get("optional") and results.get(c["name"]) != "成功":
            problems.append(f"必須の検査 `{c['name']}` が、成功で入っていない（{results.get(c['name'], '結果の表に無い')}）")
    for name in args.require:
        if results.get(name) != "成功":
            problems.append(f"指定した検査 `{name}` が、成功で入っていない（{results.get(name, '結果の表に無い')}）")

    if problems:
        print("[pr_gate] NG（push と PR の前に直す）:")
        for problem in problems:
            print(f"  - {problem}")
        sys.exit(1)
    passed = sum(1 for status in results.values() if status == "成功")
    skipped = len(results) - passed
    print(f"[pr_gate] OK: `{head}` で {passed} つの検査が成功している（流していない検査 {skipped} つ）")


if __name__ == "__main__":
    main()
