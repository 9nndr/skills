#!/usr/bin/env python3
"""Verify and add a batch of candidate repos to the library.

Reads TSV lines on stdin: <area> <TAB> <owner/repo> [<TAB> V|L]

For each candidate it checks the GitHub API (exists, not archived, pushed after
the cutoff, licence, size), counts SKILL.md files, clones vendored repos with a
2 MB per-file prune, records sources.tsv, and prints one line of facts per repo
so the catalog row can be written from real numbers.

Needs a GitHub token in the file named by GH_TOKEN_FILE (default
~/.vault/github-token), or in GITHUB_TOKEN.

Example:
  printf 'devops\\taquasecurity/trivy-skills\\n' | python3 tools/add-candidate.py
"""
import json, os, shutil, subprocess, sys

ALLOW = {"MIT", "Apache-2.0", "CC0-1.0", "BSD-3-Clause", "BSD-2-Clause", "Unlicense", "ISC"}
CUTOFF = "2025-06-01"
MAX_VENDOR_KB = 40000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def token():
    p = os.environ.get("GH_TOKEN_FILE", os.path.expanduser("~/.vault/github-token"))
    if os.path.exists(p):
        return open(p).read().strip()
    t = os.environ.get("GITHUB_TOKEN")
    if not t:
        sys.exit("no token: set GH_TOKEN_FILE or GITHUB_TOKEN")
    return t


TOKEN = token()
H = ["-H", f"Authorization: token {TOKEN}", "-H", "Accept: application/vnd.github+json"]


def get(url):
    return subprocess.run(["curl", "-s", "-m", "25"] + H + [url], capture_output=True, text=True).stdout


def known():
    out = set()
    with open(os.path.join(ROOT, "sources.tsv")) as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            out.add(line.split("\t")[1].lower())
    return out


def main():
    seen = known()
    added = []
    for raw in sys.stdin:
        raw = raw.strip()
        if not raw or raw.startswith("#"):
            continue
        parts = raw.split("\t")
        area, repo = parts[0], parts[1]
        mode = parts[2] if len(parts) > 2 else "auto"
        if repo.lower() in seen:
            print("SKIP duplicate", repo)
            continue
        d = json.loads(get(f"https://api.github.com/repos/{repo}"))
        if "full_name" not in d:
            print("FAIL", repo, str(d.get("message"))[:60])
            continue
        if d.get("archived"):
            print("SKIP archived", repo)
            continue
        if d["pushed_at"][:10] < CUTOFF:
            print("SKIP stale", repo, d["pushed_at"][:10])
            continue
        lic = (d.get("license") or {}).get("spdx_id")
        tree = json.loads(get(f"https://api.github.com/repos/{repo}/git/trees/{d['default_branch']}?recursive=1"))
        skills = [p["path"] for p in tree.get("tree", []) if p["path"].endswith("SKILL.md")]
        sha = json.loads(get(f"https://api.github.com/repos/{repo}/commits?per_page=1"))[0]["sha"]
        if mode == "auto":
            mode = "V" if (lic in ALLOW and d["size"] <= MAX_VENDOR_KB) else "L"
        if mode == "V" and lic not in ALLOW:
            print("demote to link (licence)", repo, lic)
            mode = "L"
        if mode == "V" and d["size"] > MAX_VENDOR_KB:
            print("demote to link (size)", repo, d["size"])
            mode = "L"
        name = repo.replace("/", "-").lower()
        if mode == "V":
            tmp = f"/tmp/add-candidate/{name}"
            shutil.rmtree(tmp, ignore_errors=True)
            r = subprocess.run(["git", "clone", "-q", "--depth", "1", "--single-branch",
                                f"https://github.com/{repo}.git", tmp], capture_output=True, text=True)
            if r.returncode:
                print("CLONE FAILED", repo, r.stderr[:80])
                continue
            shutil.rmtree(f"{tmp}/.git", ignore_errors=True)
            subprocess.run(["bash", "-c", f'find "{tmp}" -type f -size +2M ! -iname "LICENSE*" -delete'])
            dst = os.path.join(ROOT, area, name)
            shutil.rmtree(dst, ignore_errors=True)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.move(tmp, dst)
        with open(os.path.join(ROOT, "sources.tsv"), "a") as f:
            f.write(f"{area}\t{repo}\t{'vendored' if mode == 'V' else 'link-only'}\t{lic}\t{sha[:12]}\n")
        names = sorted({p.split("/SKILL.md")[0].split("/")[-1] for p in skills})[:10]
        print(f"{area}\t{repo}\t{mode}\t{lic}\t{d['size']}KB\t{d['pushed_at'][:10]}\t"
              f"{d['stargazers_count']} stars\tskills={len(skills)}\t{names}\t{(d.get('description') or '')[:110]}")
        added.append(repo)
    print(f"ADDED {len(added)}")


if __name__ == "__main__":
    main()
