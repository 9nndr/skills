#!/usr/bin/env python3
"""エージェントの会話の記録から、利用者の発言、止まっていた時間、エラーを取り出す。

使い方:
  transcript_stats.py <記録.jsonl> [--from "YYYY-MM-DD HH:MM"] [--to "YYYY-MM-DD HH:MM"]
                      [--gap-minutes 20] [--utc-offset 9] [--notice 正規表現] [--strip-tag タグ名] [--all]

- 記録の形（行ごとに step_index と created_at を持つ形、timestamp と message を持つ形）は自動で見分ける。
- 時刻は --utc-offset の時差（省くと、このコンピューターの時差）で表示する。--from と --to も同じ時差で書く。
  記録の時刻に時差が無いときは UTC として読む。
- 発言の種類は語による下書きである。1通ずつ読んで直す（references/classification.md）。
- --all を付けると、通知（PR の更新、サブエージェントの完了）も一覧に出す。
- --notice は通知と見なす発言の先頭の正規表現、--strip-tag は発言から取り除く前置きのタグ名。どちらも複数回渡せ、既定に足される。
"""
import argparse
import collections
import datetime
import json
import pathlib
import re
import sys

LOCAL = datetime.datetime.now().astimezone().tzinfo
FORMAT_PROBE_ROWS = 20

STATUS = re.compile(r"状況|どうなって|どう？|動いて|うごいて|とまっ|止まっ|やり取りできます|ってこと？")
DOUBT = re.compile(r"ほんと|ちゃんと|したの？|されてますか|やった？|本当に")
MEANING = re.compile(r"ってなに|って何|ってなん|なんだっけ|なんだった|どういう|どれですか|何をみれば|具体的に|わかりません")
ACK = re.compile(r"^(はい|OK|ＯＫ|了解|おねがい|お願いします)[。、！\s]*.{0,12}$", re.I)
NOTICE_PATTERNS = [
    r"Delegated task",
    r"Update on pull request",
    r"Context handoff",
    r"<task-notification",
    r"<local-command",
    r"This session is being continued",
    r"\[Request interrupted",
]
STRIP_TAGS = [r"[A-Za-z0-9_-]+_instructions", "runtime_info", "ADDITIONAL_METADATA", "system-reminder"]
NOTICE = re.compile("^(" + "|".join(NOTICE_PATTERNS) + ")")


def to_local(stamp):
    when = datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    if when.tzinfo is None:
        when = when.replace(tzinfo=datetime.timezone.utc)
    return when.astimezone(LOCAL)


def clean(text):
    inner = re.search(r"<user_request>(.*?)</user_request>", text, flags=re.S)
    if inner:
        text = inner.group(1)
    for tag in STRIP_TAGS:
        text = re.sub(rf"<({tag})>.*?</\1>", "", text, flags=re.S)
    text = re.sub(r"</?(USER_REQUEST|user_request)>", "", text)
    for tag in STRIP_TAGS:
        text = re.sub(rf"<{tag}>.*", "（前置きだけが残った発言。記録を直接読む）", text, flags=re.S)
    return re.sub(r"\s+", " ", text).strip()


def read_step_log(rows):
    events = []
    for row in rows:
        if not row.get("created_at"):
            continue
        when = to_local(row["created_at"])
        if row["type"] == "USER_INPUT":
            events.append((when, "user", clean(row.get("content", ""))))
        elif row["type"] == "ERROR_MESSAGE":
            events.append((when, "error", clean(row.get("content", ""))))
        else:
            events.append((when, "agent", ""))
    return events


def read_message_log(rows):
    events = []
    for row in rows:
        stamp = row.get("timestamp")
        if not stamp or row.get("isSidechain"):
            continue
        when = to_local(stamp)
        if row.get("type") == "user" and not row.get("isMeta"):
            content = row.get("message", {}).get("content")
            if isinstance(content, list):
                content = " ".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
            text = clean(content or "")
            events.append((when, "user" if text else "agent", text))
        elif row.get("type") in ("assistant", "user"):
            events.append((when, "agent", ""))
    return events


def classify(text):
    if NOTICE.search(text):
        return "通知"
    if len(text) <= 40 and DOUBT.search(text):
        return "疑い・抜けの指摘"
    if len(text) <= 40 and STATUS.search(text):
        return "状況の確認"
    if len(text) <= 80 and MEANING.search(text):
        return "意味の聞き直し"
    if ACK.search(text):
        return "承認だけ"
    if DOUBT.search(text):
        return "疑い・抜けの指摘"
    return "依頼・決定・質問"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("file")
    parser.add_argument("--from", dest="start")
    parser.add_argument("--to", dest="end")
    parser.add_argument("--gap-minutes", type=float, default=20)
    parser.add_argument("--utc-offset", type=float)
    parser.add_argument("--notice", action="append", default=[])
    parser.add_argument("--strip-tag", action="append", default=[])
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()

    global LOCAL, NOTICE
    if args.utc_offset is not None:
        LOCAL = datetime.timezone(datetime.timedelta(hours=args.utc_offset))
    NOTICE = re.compile("^(" + "|".join(NOTICE_PATTERNS + args.notice) + ")")
    STRIP_TAGS.extend(re.escape(tag) for tag in args.strip_tag)

    path = pathlib.Path(args.file).expanduser()
    if not path.exists():
        sys.exit(f"記録が無い: {path}")
    rows = []
    for line in path.read_text(errors="replace").splitlines():
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(row, dict):
            rows.append(row)
    if not rows:
        sys.exit("読める行が無い")
    is_step_log = any("step_index" in row for row in rows[:FORMAT_PROBE_ROWS])
    events = read_step_log(rows) if is_step_log else read_message_log(rows)

    def bound(value):
        return datetime.datetime.strptime(value, "%Y-%m-%d %H:%M").replace(tzinfo=LOCAL) if value else None

    start, end = bound(args.start), bound(args.end)
    if end:
        end += datetime.timedelta(seconds=59)
    events = [e for e in events if (not start or e[0] >= start) and (not end or e[0] <= end)]
    events.sort(key=lambda e: e[0])
    if not events:
        sys.exit("期間の中に記録が無い")

    users = [(when, text, classify(text)) for when, kind, text in events if kind == "user" and text]
    counts = collections.Counter(kind for _, _, kind in users)
    human = sum(n for kind, n in counts.items() if kind != "通知")

    print(f"# {path.name}")
    print(f"期間: {events[0][0]:%Y-%m-%d %H:%M} 〜 {events[-1][0]:%Y-%m-%d %H:%M}（UTC{events[0][0].utcoffset().total_seconds() / 3600:+g}）")
    print(f"\n## 利用者の発言の種類（下書き。通知を除く {human} 通）\n")
    print("| 種類 | 通 |\n| --- | --- |")
    for kind, n in counts.most_common():
        print(f"| {kind} | {n} |")

    print(f"\n## 記録が {args.gap_minutes:g} 分以上 空いた所\n")
    print("| 最後の記録 | 次の記録 | 空いた時間 | 次の記録の中身 |\n| --- | --- | --- | --- |")
    for (before, _, _), (after, kind, text) in zip(events, events[1:]):
        minutes = (after - before).total_seconds() / 60
        if minutes >= args.gap_minutes:
            label = text[:50] if kind == "user" else "（エージェントの記録）"
            print(f"| {before:%m-%d %H:%M} | {after:%m-%d %H:%M} | {int(minutes // 60)}時間{int(minutes % 60)}分 | {label} |")
    print("\n空いた時間は、利用者が席を外していた時間と、エージェントが止まっていた時間の両方を含む。前後の発言で見分ける。")

    errors = [(when, text) for when, kind, text in events if kind == "error"]
    if errors:
        print("\n## 記録に残ったエラー\n")
        for when, text in errors:
            print(f"- {when:%m-%d %H:%M} {text[:120]}")

    print("\n## 利用者の発言の一覧\n")
    print("| 時刻 | 種類（下書き） | 発言 |\n| --- | --- | --- |")
    for when, text, kind in users:
        if kind == "通知" and not args.all:
            continue
        print(f"| {when:%m-%d %H:%M} | {kind} | {text[:140].replace('|', '｜')} |")


if __name__ == "__main__":
    main()
