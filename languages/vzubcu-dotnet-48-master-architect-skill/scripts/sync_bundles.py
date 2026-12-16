"""Synchronize known generated skill mirrors from the canonical bundle."""
import argparse
from pathlib import Path
import shutil

ROOT=Path(__file__).resolve().parents[1]
NAME="dotnet-48-master-architect"
PLATFORMS=(".agents",".claude",".codex",".gemini",".cline",".github")
CANONICAL=ROOT/".agents"/"skills"/NAME
def bundle_files(path):
    return {p.relative_to(path):p for p in path.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts and p.suffix!=".pyc"}
def sync(root=ROOT,check=False):
    canonical=root/".agents"/"skills"/NAME
    sources={p.relative_to(root/"agents"):p for p in (root/"agents").glob("dotnet-48-*-agent.md")}
    for rel,p in sources.items():
        dest=canonical/"references"/rel
        if check:
            if not dest.is_file() or dest.read_bytes()!=p.read_bytes():
                raise ValueError("Canonical specialist drift: "+str(rel))
        else:
            dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
    inventory=root/"scripts"/"inspect_framework.py"
    dest=canonical/"scripts"/inventory.name
    if check:
        if not dest.is_file() or dest.read_bytes()!=inventory.read_bytes():
            raise ValueError("Canonical scanner drift")
    else:
        dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(inventory,dest)
    files=bundle_files(canonical)
    for platform in PLATFORMS[1:]:
        mirror=root/platform/"skills"/NAME
        current=bundle_files(mirror)
        extra=current.keys()-files.keys()
        if extra:
            raise ValueError("Unexpected files in mirror "+platform+": "+", ".join(str(p) for p in sorted(extra)))
        for rel,p in files.items():
            target=mirror/rel
            if check:
                if rel not in current or target.read_bytes()!=p.read_bytes():
                    raise ValueError("Mirror drift: "+platform+"/"+str(rel))
            else:
                target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target)
    return len(files)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    a=p.parse_args()
    print("PASS:",sync(check=a.check),"files in each of six bundles")
if __name__=="__main__":
    main()
