"""Offline toolkit checks, packaging and global link management. Python 3.9+."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
# Deliberately restricted YAML subset. Reject unsupported shapes instead of guessing.
HEADER = re.compile(
    r'---\nname: ([^\n]+)\ndescription: ("[^\n]+")\nlicense: Apache-2.0\n'
    r'metadata:\n +author: Raj\n---\n'
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def link_target(root, page, value):
    if value.startswith(("https://", "http://", "#")):
        return None
    path = value.split("#")[0]
    require(not Path(path).is_absolute(), f"{page}: absolute link {value}")
    target = (page.parent / path).resolve()
    require(target.is_relative_to(root) and target.is_file(),
            f"{page}: missing or external local reference {value}")
    return target


def validate(root=ROOT):
    base = root / "skills"
    names = []
    for folder in sorted(base.iterdir()):
        if folder.name == ".DS_Store":
            continue
        name = folder.name
        require(folder.is_dir() and not folder.is_symlink() and NAME.fullmatch(name)
                and len(name) <= 64, f"Invalid skill directory {folder}")
        page = folder / "SKILL.md"
        require(page.is_file() and not page.is_symlink(), f"Missing regular file {page}")
        body = page.read_text(encoding="utf-8")
        header = HEADER.match(body)
        require(header and header[1] == name, f"{page}: invalid header or name mismatch")
        desc = json.loads(header[2])
        require(0 < len(desc.strip()) <= 1024 and not re.search(r"[<>\r\n]", desc),
                f"{page}: invalid description")
        require("## Procedure" in body and "## Evidence" in body and
                "../../workflows/delivery.md" in body and "../../guidelines/" in body,
                f"{page}: missing procedure, evidence or references")
        names.append(name)
    require(names, "No skills found")
    graph = {}
    for page in root.rglob("*.md"):
        if ".git" in page.parts:
            continue
        require(not page.is_symlink(), f"Unexpected symlink {page}")
        targets = [link_target(root, page, s) for s in LINK.findall(page.read_text())]
        if page.relative_to(root).parts[0] in ("skills", "guidelines", "workflows"):
            graph[page] = [t for t in targets if t]
            for t in graph[page]:
                require(t.relative_to(root).parts[0] in ("guidelines", "workflows"),
                        f"{page}: runtime references must target portable guidance: {t}")
    done = set()

    def visit(page, active):
        require(page not in active, f"Required link cycle at {page}")
        if page in done:
            return
        require(page in graph, f"Missing portable Markdown reference {page}")
        for target in graph[page]:
            visit(target, active | {page})
        done.add(page)

    for page in graph:
        visit(page, set())
    cases = json.loads((root / "evals/cases.json").read_text())
    require({case["skill"] for case in cases} == set(names), "Evaluation coverage mismatch")
    for case in cases:
        require(all(case[k].strip() for k in ("task", "expect", "control")), "Empty case")
    return names


def export(name, destination):
    target = destination.resolve()
    require(not target.is_relative_to(ROOT) and not target.exists(),
            "Choose a new directory outside this checkout")
    require(target.name == name, f"Final directory must be named {name}")
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        stage = Path(tmp) / name
        seen = set()

        def copy(page, out):
            if page in seen:
                return
            seen.add(page)
            out.parent.mkdir(parents=True, exist_ok=True)

            def rewrite(match):
                ref = link_target(ROOT, page, match[1])
                if not ref:
                    return match[0]
                new = stage / "references" / ref.relative_to(ROOT)
                copy(ref, new)
                prefix = match.string[match.start():match.start(1)]
                suffix = match.string[match.end(1):match.end()]
                return prefix + os.path.relpath(new, out.parent) + suffix

            out.write_text(LINK.sub(rewrite, page.read_text()))

        copy(ROOT / "skills" / name / "SKILL.md", stage / "SKILL.md")
        for filename in ("LICENSE", "THIRD_PARTY_NOTICES.md"):
            shutil.copyfile(ROOT / filename, stage / filename)
        for page in stage.rglob("*.md"):
            for ref in LINK.findall(page.read_text()):
                link_target(stage, page, ref)
        stage.rename(target)
    print(f"Exported {name} to {target}")


def owned(link, source):
    return link.is_symlink() and Path(os.readlink(link)) == source


def links(action, names, instructions, apply):
    home = Path.home()
    base = home / ".agents" / "skills"
    codex = Path(os.environ.get("CODEX_HOME") or home / ".codex")
    pairs = [(base / n, ROOT / "skills" / n) for n in names]
    if instructions:
        pairs.append((codex / "AGENTS.md", ROOT / "adapters/codex/AGENTS.md"))
    pending = []
    conflicts = []
    for link, source in pairs:
        if owned(link, source):
            if action == "uninstall":
                pending.append((link, source))
        elif link.is_symlink() or link.exists():
            if action == "install":
                conflicts.append(str(link))
            else:
                print("Preserve", link)
        elif action == "install":
            pending.append((link, source))
    require(not conflicts, "Conflicts, no changes made: " + ", ".join(conflicts))
    for link, source in pending:
        print(action if apply else "Would " + action, link, "->", source)
    if not pending:
        print("No changes needed")
    if not apply:
        return
    changed = []
    try:
        for link, source in pending:
            if action == "install":
                link.parent.mkdir(parents=True, exist_ok=True)
                link.symlink_to(source)
            else:
                require(owned(link, source), f"Link changed: {link}")
                link.unlink()
            changed.append((link, source))
    except (OSError, ValueError):
        for link, source in reversed(changed):
            if action == "install" and owned(link, source):
                link.unlink()
            elif action == "uninstall" and not link.exists() and not link.is_symlink():
                link.symlink_to(source)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("check")
    for action in ("install", "uninstall"):
        cmd = sub.add_parser(action)
        cmd.add_argument("names", nargs="*", help="Default: all current skills")
        cmd.add_argument("--instructions", action="store_true", help="Include Codex AGENTS.md")
        cmd.add_argument("--apply", action="store_true", help="Perform changes after preflight")
    cmd = sub.add_parser("export")
    cmd.add_argument("name")
    cmd.add_argument("destination", type=Path)
    args = parser.parse_args()
    if args.action == "uninstall":
        # Accept renamed or removed sources. Never remove anything except an
        # exact link to this checkout, even if its target is now missing.
        base = Path.home() / ".agents" / "skills"
        names = sorted(set(args.names)) if args.names else []
        if not names and base.is_dir():
            names = sorted(p.name for p in base.iterdir()
                           if NAME.fullmatch(p.name) and owned(p, ROOT / "skills" / p.name))
        require(all(NAME.fullmatch(n) for n in names), "Invalid skill name")
        links("uninstall", names, args.instructions, args.apply)
        return
    names = validate()
    if args.action == "check":
        print(f"Validated {len(names)} skills, local links and evaluation coverage")
    elif args.action == "export":
        require(args.name in names, "Unknown skill")
        export(args.name, args.destination)
    else:
        selected = sorted(set(args.names or names))
        require(set(selected) <= set(names), f"Unknown skills: {set(selected) - set(names)}")
        links(args.action, selected, args.instructions, args.apply)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as error:
        sys.exit(f"Error: {error}")
