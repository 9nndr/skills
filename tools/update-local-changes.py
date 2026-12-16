#!/usr/bin/env python3
"""Redact credential-shaped strings in the copied files and rewrite LOCAL-CHANGES.md.

GitHub's push protection refuses commits that contain strings shaped like live API
keys. Upstream skill packs often use real-looking example keys in their docs,
tests and secret-scanning fixtures, so the literal is replaced with a placeholder
and every edit is recorded here. Nothing else in those files changes.

Idempotent: already-redacted text no longer matches. Run it before every commit.

  python3 tools/update-local-changes.py
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".git"}

PATTERNS = [
    (re.compile(r"sk_live_[A-Za-z0-9]{10,}"), "sk_live_EXAMPLE_REDACTED", "Stripe-shaped example key"),
    (re.compile(r"sk_test_[A-Za-z0-9]{10,}"), "sk_test_EXAMPLE_REDACTED", "Stripe-shaped test key"),
    (re.compile(r"rk_live_[A-Za-z0-9]{10,}"), "rk_live_EXAMPLE_REDACTED", "Stripe-shaped restricted key"),
    (re.compile(r"rk_test_[A-Za-z0-9]{10,}"), "rk_test_EXAMPLE_REDACTED", "Stripe-shaped restricted test key"),
    (re.compile(r"ghp_[A-Za-z0-9]{20,}"), "ghp_EXAMPLE_REDACTED", "GitHub-shaped token"),
    (re.compile(r"github_pat_[A-Za-z0-9_]{20,}"), "github_pat_EXAMPLE_REDACTED", "GitHub fine-grained token"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AKIAEXAMPLEREDACT", "AWS-shaped access key id"),
    (re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"), "xoxb-EXAMPLE-REDACTED", "Slack-shaped bot token"),
    (re.compile(r"dt0c[0-9a-z]{2}\.[A-Z0-9]{20,}\.[A-Z0-9]{40,}"), "dt0c01.EXAMPLE_REDACTED.EXAMPLE", "Dynatrace API token"),
    (re.compile(r"sk-ant-[A-Za-z0-9_-]{30,}"), "sk-ant-EXAMPLE_REDACTED", "Anthropic-shaped key"),
    (re.compile(r"(?<![A-Za-z0-9])sk-(?:proj-)?[A-Za-z0-9]{40,}"), "sk-EXAMPLE_REDACTED", "OpenAI-shaped key"),
    (re.compile(r"npm_[A-Za-z0-9]{36}"), "npm_EXAMPLE_REDACTED", "npm token"),
    (re.compile(r"hf_[A-Za-z0-9]{30,}"), "hf_EXAMPLE_REDACTED", "Hugging Face token"),
    (re.compile(r"SG\.[A-Za-z0-9_-]{16,}\.[A-Za-z0-9_-]{30,}"), "SG.EXAMPLE_REDACTED.EXAMPLE", "SendGrid-shaped key"),
    (re.compile(r"SK[0-9a-f]{32}"), "SKEXAMPLE_REDACTED", "Twilio-shaped key"),
    (re.compile(r"[MN][A-Za-z0-9]{23}\.[A-Za-z0-9_-]{6}\.[A-Za-z0-9_-]{27}"), "DISCORD_EXAMPLE_REDACTED", "Discord-shaped token"),
]

GENERATED = {"LOCAL-CHANGES.md"}


def existing():
    out = {}
    path = os.path.join(ROOT, "LOCAL-CHANGES.md")
    if not os.path.exists(path):
        return out
    for line in open(path, encoding="utf-8"):
        if line.startswith("| `"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 2:
                out[cells[0].strip("`")] = set(x.strip() for x in cells[1].split(","))
    return out


def main():
    changed = existing()
    # Only files touched since the last pass need scanning; set FULL_RESCAN=1 to
    # walk everything again (a fresh clone, or after a failed run).
    cutoff = 0
    doc = os.path.join(ROOT, "LOCAL-CHANGES.md")
    if os.path.exists(doc) and os.environ.get("FULL_RESCAN") != "1":
        cutoff = os.path.getmtime(doc)
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fn in files:
            path = os.path.join(root, fn)
            rel = os.path.relpath(path, ROOT)
            if rel in GENERATED or not os.path.isfile(path) or os.path.islink(path):
                continue
            try:
                if cutoff and os.path.getmtime(path) <= cutoff:
                    continue
            except OSError:
                continue
            try:
                text = open(path, encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            new, hits = text, set()
            for rx, rep, label in PATTERNS:
                replaced = rx.sub(rep, new)
                if replaced != new:
                    hits.add(label)
                    new = replaced
            if new != text:
                open(path, "w", encoding="utf-8").write(new)
                changed[rel] = hits
                print("redacted", rel)

    rows = "\n".join(f"| `{p}` | {', '.join(sorted(h))} |" for p, h in sorted(changed.items()))
    body = f"""# Local changes

Everything here is a copy of a public GitHub repo at the commit pinned in `sources.tsv`, except {len(changed)} files that were edited before publishing.

GitHub refuses a push that contains strings shaped like live API keys, and these upstream files use real-looking example credentials in their documentation, tests and secret-scanning fixtures. Only the credential-shaped literal was replaced, with a placeholder (`sk_live_EXAMPLE_REDACTED`, `AKIAEXAMPLEREDACT`, `ghp_EXAMPLE_REDACTED`, `github_pat_EXAMPLE_REDACTED`, `xoxb-EXAMPLE-REDACTED`, `dt0c01.EXAMPLE_REDACTED.EXAMPLE`, and a similar placeholder for each provider). Nothing else in those files changed. Diff against upstream to confirm.

Most of them sit in the security, backend and MCP packs, which is expected: a secret scanner, or a skill about secret handling, has to contain fake secrets to illustrate the rule.

| File | What was replaced |
| --- | --- |
{rows}

If you need the original text, fetch it from the upstream repo at the commit in `sources.tsv`.
"""
    open(os.path.join(ROOT, "LOCAL-CHANGES.md"), "w", encoding="utf-8").write(body)
    print(f"{len(changed)} files documented")


if __name__ == "__main__":
    main()
