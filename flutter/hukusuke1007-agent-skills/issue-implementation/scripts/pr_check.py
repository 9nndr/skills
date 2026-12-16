#!/usr/bin/env python3
"""PR を出す前の検査を、決まった順に上限時間つきで流し、結果を Markdown に書く。

使い方:
  pr_check.py --config checks.json --repo {対象} --out tasks/.../pr-check-{略称}-1.md
  pr_check.py --config checks.json --repo {対象} --out ... --only e2e   指定したものだけ。結果は同じファイルに足す
  pr_check.py --config checks.json --list                              流すものを見る

- 検査の一覧は JSON。形は references/checks-example.json。timeout を省いた検査は 1800 秒で止める。

- 全部で数十分かかる。バックグラウンドで起動し、出力の「[pr_check] 結果:」の行か終了で待つ。
- 結果のファイルは、検査が1つ終わるたびに書き、実行中は1分ごとに書き直す。
- 検査の一覧で "optional": true のもの（E2E）は、--only で名前を指定したときだけ流す。
- 結果の表は、そのまま PROGRESS.md の「テストの結果」に貼る。1つでも失敗すると終了コードは 1。
"""
import argparse
import datetime
import json
import os
import pathlib
import re
import signal
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
TAIL_LINES = 40
BEAT_SECONDS = 60
DEFAULT_TIMEOUT = 1800
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def load_checks(config):
    path = pathlib.Path(config)
    if not path.exists():
        sys.exit(f"検査の一覧が無い: {path}")
    suite = json.loads(path.read_text())
    for check in suite.get("checks", []):
        missing = [key for key in ("name", "cmd") if key not in check]
        if missing:
            sys.exit(f"検査の一覧に {'・'.join(missing)} の無い検査がある: {check}")
        check.setdefault("timeout", DEFAULT_TIMEOUT)
    return suite


def git(repo, *args):
    done = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    return done.stdout.strip()


def run(check, repo, beat):
    started = time.monotonic()
    with tempfile.TemporaryFile(mode="w+", errors="replace") as captured:
        process = subprocess.Popen(
            check["cmd"],
            shell=True,
            cwd=repo,
            stdout=captured,
            stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL,
            start_new_session=True,
        )
        status = None
        while status is None:
            elapsed = time.monotonic() - started
            try:
                code = process.wait(timeout=min(BEAT_SECONDS, max(0.1, check["timeout"] - elapsed)))
                status = "成功" if code == 0 else f"失敗（終了コード {code}）"
            except subprocess.TimeoutExpired:
                if time.monotonic() - started >= check["timeout"]:
                    os.killpg(process.pid, signal.SIGTERM)
                    try:
                        process.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        os.killpg(process.pid, signal.SIGKILL)
                        process.wait()
                    status = f"上限時間（{check['timeout']}秒）を超えたので止めた"
                else:
                    beat(round(time.monotonic() - started))
        captured.seek(0)
        output = captured.read()
    seconds = round(time.monotonic() - started)
    lines = [ANSI.sub("", line) for line in output.splitlines() if line.strip()]
    return status, seconds, lines


def cell(text):
    return text.replace("|", "\\|")


def summary_line(lines, patterns):
    for line in reversed(lines):
        if any(re.search(p, line) for p in patterns):
            return line.strip()[:160].replace("|", "｜")
    return ""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--repo")
    parser.add_argument("--out")
    parser.add_argument("--only", default="")
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args()

    suite = load_checks(args.config)
    if args.list:
        for c in suite["checks"]:
            mark = "（--only で指定したときだけ）" if c.get("optional") else ""
            print(f"{c['name']}: {c['cmd']}  上限 {c['timeout']}秒 {mark}")
        return

    names = [c["name"] for c in suite["checks"]]
    only = [name for name in args.only.split(",") if name]
    unknown = [name for name in only if name not in names]
    if unknown:
        sys.exit(f"検査の一覧に無い名前: {'、'.join(unknown)}（あるのは {'、'.join(names)}）")
    checks = [c for c in suite["checks"] if (c["name"] in only if only else not c.get("optional"))]
    if not args.repo or not args.out:
        sys.exit("--repo と --out が要る")
    repo = pathlib.Path(args.repo).resolve()
    if not (repo / ".git").exists():
        sys.exit(f"Git のリポジトリではない: {repo}")

    branch = git(repo, "branch", "--show-current")
    commit = git(repo, "rev-parse", "--short", "HEAD")
    dirty = len(git(repo, "status", "--porcelain").splitlines())
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    earlier = out.read_text().rstrip() + "\n\n" if only and out.exists() else ""

    if dirty:
        print(f"[pr_check] 注意: コミットしていない変更が {dirty} ファイルある。PR に貼る結果は、コミットした後に流したものにする", flush=True)

    rows, details = [], []
    skipped = [] if only else [c for c in suite["checks"] if c not in checks]

    def write(running=""):
        head = f"## PR の前の検査（{now}{'、' + '・'.join(only) + ' だけ' if only else ''}）"
        text = [
            head,
            "",
            f"`{repo.name}` のブランチ `{branch}` のコミット `{commit}` で流した。"
            + (f"コミットしていない変更が {dirty} ファイルあった（この結果は、PR の先頭のコミットの結果ではない）。" if dirty else "コミットしていない変更は無い。"),
            "",
            "| 検査 | 実行したもの | 結果 | 時間 | 出力の要約 |",
            "| --- | --- | --- | --- | --- |",
            *rows,
        ]
        if running:
            text.append(running)
        for c in skipped:
            text.append(f"| `{c['name']}` | `{cell(c['cmd'])}` | 流していない | － | |")
        text.append("")
        text.extend(details)
        out.write_text(earlier + "\n".join(text))

    failed = False
    for check in checks:
        print(f"[pr_check] {check['name']}: {check['cmd']}", flush=True)

        def beat(seconds, check=check):
            stamp = datetime.datetime.now().strftime("%H:%M")
            write(f"| `{check['name']}` | `{cell(check['cmd'])}` | 実行中（{stamp} 時点） | {seconds}秒 | |")

        beat(0)
        status, seconds, lines = run(check, repo, beat)
        log = out.with_name(f"{out.stem}.{check['name']}.log")
        log.write_text("\n".join(lines) + "\n")
        failed = failed or status != "成功"
        rows.append(f"| `{check['name']}` | `{cell(check['cmd'])}` | {status} | {seconds}秒 | {summary_line(lines, suite.get('summary_patterns', []))} |")
        if status != "成功":
            tail = "\n".join(lines[-TAIL_LINES:])
            details.append(f"### `{check['cmd']}` の出力の末尾\n\n全文は `{log.name}`。\n\n```\n{tail}\n```\n")
        write()
        print(f"[pr_check] {check['name']}: {status}（{seconds}秒）", flush=True)

    print(f"[pr_check] 結果: {out}（{'失敗あり' if failed else '全部成功'}）", flush=True)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
