"""Repository checks run in CI: manifests agree, links resolve, no personal paths. Run: python tests/check_repo.py"""
import glob
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
errors = []

plugin = json.load(open(".claude-plugin/plugin.json", encoding="utf-8"))
market = json.load(open(".claude-plugin/marketplace.json", encoding="utf-8"))
listed = {p["name"]: p for p in market["plugins"]}
if plugin["name"] not in listed:
    errors.append(f"plugin {plugin['name']!r} missing from marketplace.json")
elif listed[plugin["name"]].get("version") != plugin["version"]:
    errors.append(f"version mismatch: plugin.json {plugin['version']} vs marketplace.json "
                  f"{listed[plugin['name']].get('version')}")
json.load(open("hooks/hooks.json", encoding="utf-8"))

for f in glob.glob("agents/*.md"):
    fm = re.match(r"---\n(.*?)\n---\n", open(f, encoding="utf-8").read(), re.S)
    if not fm or not re.search(r"^name: \S+", fm.group(1), re.M) or \
            not re.search(r"^description: .+", fm.group(1), re.M):
        errors.append(f"{f}: needs frontmatter with name and description")

skill = open("skills/android/SKILL.md", encoding="utf-8").read()
m = re.match(r"---\nname: (\S+)\ndescription: (.+?)\n---\n", skill, re.S)
if not m:
    errors.append("SKILL.md frontmatter must start with name and description")
elif len(m.group(2)) > 1024:
    errors.append(f"SKILL.md description is {len(m.group(2))} characters; keep it under 1024")

docs = (["README.md"] + glob.glob("skills/android/*.md") + glob.glob("skills/android/references/*.md")
        + glob.glob("skills/android/recipes/*.md") + glob.glob("commands/*.md"))
for f in docs:
    text = open(f, encoding="utf-8").read()
    for link in re.findall(r"\]\(([^)#\s]+)\)", text):
        if not link.startswith("http") and not os.path.exists(os.path.join(os.path.dirname(f), link)):
            errors.append(f"{f}: broken link {link}")
    for name in re.findall(r"`([a-z0-9-]+\.md)`", text):
        if name not in ("SKILL.md", "README.md", "CLAUDE.md") and \
                not os.path.exists(os.path.join("skills/android/references", name)) and                 not os.path.exists(os.path.join("skills/android/recipes", name)):
            errors.append(f"{f}: mentions missing reference {name}")

# Only files git tracks: ignored output (eval results, builds) may hold local paths and is never published.
tracked = subprocess.run(["git", "ls-files"], capture_output=True, text=True).stdout.splitlines()
for f in tracked:
    if os.path.isfile(f) and f.endswith((".md", ".py", ".sh", ".json", ".yml")):
        text = open(f, encoding="utf-8", errors="replace").read()
        if re.search(r"(?i)[a-z]:[\\/]+Users[\\/]+(?!me[\\/])|/Users/(?!me/)[a-z]|/home/(?!me/)[a-z]", text) and "check_repo.py" not in f:
            errors.append(f"{f}: contains a personal path")

for e in errors:
    print("ERROR", e)
print(f"{len(errors)} problem(s)")
sys.exit(1 if errors else 0)
