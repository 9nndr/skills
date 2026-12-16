#!/usr/bin/env python3
"""Read-only, conservative .NET Framework inventory. Does not execute MSBuild or restore."""
import argparse
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

SKIP = {".git", ".vs", "bin", "obj", "packages", "node_modules", ".venv", "TestResults"}
FRAMEWORKS = {"net11", "net20", "net30", "net35", "net40", "net403", "net45", "net451",
              "net452", "net46", "net461", "net462", "net47", "net471", "net472", "net48", "net481"}
WATCH_PACKAGES = ("microsoft.entityframeworkcore", "microsoft.aspnetcore", "corewcf")
WATCH_APIS = {
    "EF.CompileQuery": r"\bEF\s*\.\s*Compile(?:Async)?Query\s*\(",
    "HashCode.Combine": r"\bHashCode\s*\.\s*Combine\s*\(",
    "WaitAsync (symbol-dependent)": r"\.\s*WaitAsync\s*\(",
    "DateOnly/TimeOnly": r"\b(?:DateOnly|TimeOnly)\b",
    "Minimal API host": r"\bWebApplication\s*\.\s*CreateBuilder\s*\(",
    "Span/Memory (package-dependent)": r"\b(?:ReadOnlySpan|Span|ReadOnlyMemory|Memory)\s*<",
}
def tag(node):
    return node.tag.rsplit("}", 1)[-1]

def parse_xml(path):
    # ElementTree does not resolve external entities; prohibit DTD/entity input.
    if path.is_symlink():
        raise ValueError("Symlink XML is not supported")
    with path.open("rb") as stream:
        data = stream.read(8_000_001)
    if len(data) > 8_000_000:
        raise ValueError("XML exceeds scan limit")
    if re.search(rb"<!\s*(?:DOCTYPE|ENTITY)", data.replace(b"\x00", b""), re.I):
        raise ValueError("DTD/entity declarations are not supported")
    return ET.fromstring(data)

def relative(path, root):
    return path.relative_to(root).as_posix()

def walk(root):
    for dirpath, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in SKIP and not (Path(dirpath)/d).is_symlink())
        for name in sorted(files):
            p = Path(dirpath)/name
            if not p.is_symlink():
                yield p

def framework_id(raw, classic=False):
    raw = raw.strip().lower()
    if "$(" in raw or "@" in raw or "%" in raw or not raw:
        return "unresolved", raw
    if classic:
        raw = "net" + raw.lstrip("v").replace(".", "")
    if raw in FRAMEWORKS:
        return "framework", raw
    if re.fullmatch(r"net\d{2,4}", raw):
        return "unknown", raw
    if re.fullmatch(r"net(?:coreapp|standard)?\d+\.\d+(?:-[\w.-]+)?", raw):
        return "non-framework", raw
    return "unknown", raw

def inspect(root, scan_source=True):
    root = root.resolve()
    if not root.is_dir():
        raise ValueError("root must be a directory")
    files = list(walk(root))
    findings, projects = [], []
    def emit(level, code, path, message, line=None):
        item = {"level":level,"code":code,"path":relative(path, root),"message":message}
        if line is not None:
            item["line"] = line
        findings.append(item)
    def xml(path):
        try:
            return parse_xml(path)
        except (ET.ParseError, OSError, ValueError):
            emit("warning","XML_UNREADABLE",path,"Could not parse safely; inspect manually.")
            return None
    for path in files:
        if path.suffix.lower() not in {".csproj",".vbproj",".fsproj"}:
            continue
        doc = xml(path)
        if doc is None:
            continue
        values = {}
        for group in doc:
            if tag(group) != "PropertyGroup":
                continue
            for n in group:
                key = tag(n)
                if key in {"TargetFramework","TargetFrameworks","TargetFrameworkVersion","LangVersion",
                           "PlatformTarget","Prefer32Bit","OutputType","TargetFrameworkProfile"}:
                    values.setdefault(key, []).append({"value":(n.text or "").strip(),
                         "conditioned":bool(group.get("Condition") or n.get("Condition"))})
        targets = []
        for key in ("TargetFramework","TargetFrameworks","TargetFrameworkVersion"):
            for entry in values.get(key, []):
                for raw in entry["value"].split(";"):
                    kind, normalized = framework_id(raw, key == "TargetFrameworkVersion")
                    targets.append({"raw":raw,"id":normalized,"kind":kind,"conditioned":entry["conditioned"]})
        # Ancestor props/targets can override literals. Never claim evaluated values.
        ancestors = [path.parent, *path.parent.parents]
        inherited = [relative(d/n,root) for d in ancestors if d == root or root in d.parents
                     for n in ("Directory.Build.props","Directory.Build.targets","Directory.Packages.props")
                     if (d/n).is_file()]
        imports = [n.get("Project","") for n in doc.iter() if tag(n)=="Import"]
        literal = [x for x in targets if not x["conditioned"] and x["kind"] != "unresolved"]
        uncertain = bool(inherited or imports or any(x["conditioned"] for x in targets)
                         or any(x["kind"] in {"unknown","unresolved"} for x in targets))
        if not targets or uncertain:
            emit("warning","TARGET_UNEVALUATED",path,"Target is missing, conditional, imported, or unresolved; evaluate with the real MSBuild toolchain.")
        if literal and all(x["kind"]=="non-framework" for x in literal) and not uncertain:
            emit("error","OUT_OF_SCOPE",path,"Declared targets are not .NET Framework; do not apply Framework-only edits.")
        elif any(x["kind"]=="non-framework" for x in targets):
            emit("warning","MIXED_TARGETS",path,"Non-Framework target declared; isolate target-specific changes.")
        if any(x["kind"]=="framework" and x["id"] not in {"net48","net481"} for x in targets):
            emit("warning","OLDER_TARGET",path,"Verify exact APIs, compiler and OS lifecycle; never silently retarget.")
        for v in values.get("LangVersion",[]):
            lang = v["value"].lower()
            if lang in {"latest","latestmajor","preview"} or (re.fullmatch(r"\d+(?:\.\d+)?",lang) and float(lang)>7.3):
                emit("warning","LANGUAGE_POLICY",path,"Language declaration exceeds the supported Framework default; preserve existing settings and verify explicitly.")
        packages = []
        for n in doc.iter():
            if tag(n) == "PackageReference":
                version = n.get("Version") or next(((c.text or "").strip() for c in n if tag(c)=="Version"),None)
                packages.append({"id":n.get("Include") or n.get("Update") or "", "version":version,"source":"PackageReference"})
        pc = path.parent/"packages.config"
        if pc.is_file():
            pdoc = xml(pc)
            if pdoc is not None:
                for n in pdoc:
                    if tag(n)=="package":
                        packages.append({"id":n.get("id",""),"version":n.get("version"),"source":"packages.config",
                                         "targetFramework":n.get("targetFramework")})
        for p in packages:
            if p["id"].lower().startswith(WATCH_PACKAGES):
                emit("warning","PACKAGE_REVIEW",path,"Review exact resolved assets for " + p["id"] + "; package name alone does not establish compatibility.")
            if not p["version"] or "$(" in p["version"]:
                emit("warning","PACKAGE_VERSION_UNRESOLVED",path,"Resolve package version for " + p["id"] + " via actual restore/central properties.")
        assets = path.parent/"obj"/"project.assets.json"
        asset_targets = []
        resolved_packages = []
        if assets.is_file() and not assets.is_symlink() and not assets.parent.is_symlink():
            try:
                if assets.stat().st_size > 32_000_000:
                    raise ValueError("asset limit")
                a = json.loads(assets.read_text(encoding="utf-8-sig"))
                targets_data = a.get("targets",{})
                asset_targets = sorted(targets_data)
                for target, libraries in sorted(targets_data.items()):
                    if not isinstance(libraries, dict):
                        raise ValueError("Invalid assets target")
                    framework_target = target.split("/",1)[0].lower()
                    is_framework = framework_target.startswith(".netframework,version=v") or framework_target in FRAMEWORKS
                    for lib, info in sorted(libraries.items()):
                        if not isinstance(info,dict) or info.get("type")!="package":
                            continue
                        compile_assets = sorted(info.get("compile",{}))
                        runtime_assets = sorted(info.get("runtime",{}))
                        resolved_packages.append({"target":target,"library":lib,"compile_assets":compile_assets,"runtime_assets":runtime_assets})
                        if is_framework:
                            for asset in compile_assets+runtime_assets:
                                match = re.search(r"(?:^|/)(?:lib|ref)/([^/]+)/",asset,re.I)
                                if match and re.fullmatch(r"(?:netstandard2\.1|netcoreapp\d+\.\d+|net[5-9]\d*\.\d+(?:-[\w.-]+)?|net1\d+\.\d+(?:-[\w.-]+)?)",match.group(1),re.I):
                                    emit("warning","RESOLVED_ASSET_REVIEW",path,"Unexpected modern asset in Framework restore target: "+lib+" / "+asset+"; verify actual compiler references.")
            except (OSError, ValueError, TypeError, AttributeError):
                emit("warning","ASSETS_UNREADABLE",path,"Could not read restore assets.")
        projects.append({"path":relative(path,root),"format":"sdk" if doc.get("Sdk") or any(tag(n)=="Sdk" for n in doc) else "classic-or-custom",
                         "declared_targets":targets,"evaluated":False,"properties":values,"ancestor_files":inherited,
                         "imports":imports,"packages":packages,"restore_asset_targets":asset_targets,
                         "resolved_package_assets":resolved_packages,
                         "configuration_files":[relative(p,root) for p in files if p.parent==path.parent and p.name.lower() in {"app.config","web.config","nuget.config","packages.config"}],
                         "com_references":sum(tag(n)=="COMReference" for n in doc.iter())})
    if scan_source:
        # Heuristics only: comments, strings, aliases and custom types may match.
        for p in files:
            if p.suffix.lower() != ".cs":
                continue
            try:
                if p.stat().st_size > 2_000_000:
                    emit("warning","SOURCE_SKIPPED",p,"Source exceeds scan limit.")
                    continue
                lines=p.read_text(encoding="utf-8-sig",errors="replace").splitlines()
            except OSError:
                emit("warning","SOURCE_UNREADABLE",p,"Source could not be read.")
                continue
            for i,line in enumerate(lines,1):
                if line.lstrip().startswith("//"):
                    continue
                for name,pattern in WATCH_APIS.items():
                    if re.search(pattern,line):
                        emit("warning","API_REVIEW",p,name+" candidate; confirm symbols, target and resolved assemblies.",i)
    if not projects:
        findings.append({"level":"warning","code":"NO_PROJECTS","path":".","message":"No supported project files parsed."})
    findings.sort(key=lambda x:(x["path"],x.get("line",0),x["code"],x["message"]))
    return {"schema_version":1,"mode":"static-inventory","evaluated":False,
            "limitations":["No MSBuild evaluation, restore, compiler, semantic symbol resolution, or runtime check.",
                           "Source matches are heuristic; project membership and conditional compilation are not evaluated.",
                           "Existing assets may be stale; no package compatibility certification."],
            "projects":projects,"findings":findings}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path)
    p.add_argument("--no-source",action="store_true")
    p.add_argument("--fail-on",choices=["error","warning","never"],default="error")
    args=p.parse_args(argv)
    try:
        report=inspect(args.root,not args.no_source)
    except (OSError,ValueError) as e:
        print(str(e),file=sys.stderr)
        return 2
    print(json.dumps(report,indent=2,ensure_ascii=True))
    return int(any(args.fail_on=="warning" or (args.fail_on=="error" and f["level"]=="error")
                   for f in report["findings"])) if args.fail_on!="never" else 0

if __name__=="__main__":
    sys.exit(main())
