"""Run actual Skills CLI installs in isolated disposable project/home directories."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from sync_bundles import ROOT, NAME, CANONICAL, bundle_files

SOURCE="vzubcu/dotnet-48-master-architect-skill"
AGENTS={
    "codex":(".agents/skills",".codex/skills"),
    "claude-code":(".claude/skills",),
    "cursor":(".agents/skills",".cursor/skills"),
    "github-copilot":(".agents/skills",".github/skills"),
    "gemini-cli":(".agents/skills",".gemini/skills"),
    "junie":(".junie/skills",),
    "cline":(".agents/skills",".cline/skills"),
}
def verify(path, expected):
    actual=bundle_files(path)
    if actual.keys()!=expected.keys():
        raise AssertionError("Payload mismatch: "+str(path)+" missing="+str(expected.keys()-actual.keys())+" extra="+str(actual.keys()-expected.keys()))
    for rel,p in actual.items():
        if p.read_bytes()!=expected[rel].read_bytes():
            raise AssertionError("Content mismatch: "+str(rel))

def run(remote=False):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8",errors="backslashreplace")
    npx=shutil.which("npx.cmd" if os.name=="nt" else "npx")
    if not npx:
        raise RuntimeError("npx not installed")
    version=(ROOT/"SKILLS_CLI_VERSION").read_text().strip()
    with tempfile.TemporaryDirectory(prefix="framework-skill-cli-") as d:
        tmp=Path(d)
        home=tmp/"home"
        home.mkdir()
        env=os.environ.copy()
        for key in ("GH_TOKEN","GITHUB_TOKEN","CLAUDE_CONFIG_DIR","CODEX_HOME","GEMINI_CLI_HOME","SKILLS_HOME"):
            env.pop(key,None)
        env.update(HOME=str(home),USERPROFILE=str(home),XDG_CONFIG_HOME=str(home/".config"),
                   XDG_DATA_HOME=str(home/".local/share"),XDG_STATE_HOME=str(home/".local/state"),
                   DISABLE_TELEMETRY="1",DO_NOT_TRACK="1",CI="true",NO_COLOR="1",PYTHONIOENCODING="utf-8",
                   GIT_CONFIG_GLOBAL=str(home/".gitconfig"),GIT_CONFIG_NOSYSTEM="1",
                   GIT_TERMINAL_PROMPT="0")
        def call(cwd,*args,allowed=(0,)):
            cmd=[npx,"--yes","skills@"+version,*map(str,args)]
            print("RUN:", " ".join(map(str,args)),flush=True)
            proc=subprocess.run(cmd,cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                                text=True,encoding="utf-8",errors="replace",timeout=240)
            print(proc.stdout,flush=True)
            if proc.returncode not in allowed:
                raise RuntimeError("CLI exit "+str(proc.returncode))
            return proc.stdout
        def project(name):
            p=tmp/name
            p.mkdir()
            subprocess.run(["git","init","-q",str(p)],env=env,check=True)
            return p
        local=project("project")
        expected=bundle_files(CANONICAL)
        listing=call(local,"add",ROOT.as_posix(),"--list")
        if NAME not in listing:
            raise AssertionError("Skill not discovered")
        for agent,locations in AGENTS.items():
            client=project("agent-"+agent)
            call(client,"add",ROOT.as_posix(),"--skill",NAME,"-a",agent,"--copy","-y")
            installed=[client/rel/NAME for rel in locations if (client/rel/NAME/"SKILL.md").is_file()]
            if not installed:
                raise AssertionError("No destination for "+agent)
            for path in installed:
                verify(path,expected)
            print("PASS: project installation",agent)
        local=tmp/"agent-codex"
        canonical=local/".agents/skills"/NAME
        subprocess.run([sys.executable,str(canonical/"scripts/inspect_framework.py"),str(ROOT/"tests"),"--no-source"],
                       cwd=local,env=env,check=True,stdout=subprocess.DEVNULL)
        if NAME not in call(local,"list"):
            raise AssertionError("Installed skill not listed")
        glob=project("global-test")
        call(glob,"add",CANONICAL.as_posix(),"--skill",NAME,"-g","-a","codex","--copy","-y")
        installed=[home/rel/NAME for rel in (".agents/skills",".codex/skills") if (home/rel/NAME/"SKILL.md").is_file()]
        if not installed:
            raise AssertionError("Global Codex destination missing")
        for path in installed:
            verify(path,expected)
        if NAME not in call(glob,"list","-g"):
            raise AssertionError("Global skill not listed")
        print("PASS: global Codex installation")
        # A private, disposable Git fixture exercises an actual changed-version update.
        # Git rewrites the .invalid URL to a local repo; no external write or telemetry.
        fixture=project("update-fixture")
        subprocess.run(["git","-C",str(fixture),"config","user.name","CI Fixture"],env=env,check=True)
        subprocess.run(["git","-C",str(fixture),"config","user.email","ci@example.invalid"],env=env,check=True)
        source=fixture/"skills"/NAME
        source.parent.mkdir()
        shutil.copytree(CANONICAL,source)
        def commit_fixture(message):
            subprocess.run(["git","-C",str(fixture),"add","."],env=env,check=True)
            subprocess.run(["git","-C",str(fixture),"commit","-qm",message],env=env,check=True)
        commit_fixture("fixture v1")
        url="https://skill-update-fixture.invalid/fixture.git"
        subprocess.run(["git","config","--global","url."+fixture.as_uri()+".insteadOf",url],env=env,check=True)
        update_project=project("update-project")
        call(update_project,"add",url,"--skill",NAME,"-a","codex","--copy","-y")
        update_target=update_project/".agents/skills"/NAME
        verify(update_target,bundle_files(source))
        changed=source/"references"/"documentation-engineer.md"
        with changed.open("ab") as stream:
            stream.write(b"\nCI fixture version two.\n")
        commit_fixture("fixture v2")
        if (update_target/changed.relative_to(source)).read_bytes()==changed.read_bytes():
            raise AssertionError("Fixture update was not isolated")
        call(update_project,"check",allowed=(0,1))
        call(update_project,"update",NAME,"-p","-y")
        verify(update_target,bundle_files(source))
        print("PASS: changed-version update from disposable Git source")
        if remote:
            # Public main may differ from a PR checkout: compare with its own public snapshot.
            clone=tmp/"public-source"
            subprocess.run(["git","clone","--depth","1","https://github.com/"+SOURCE+".git",str(clone)],
                           env=env,check=True,timeout=120)
            public=bundle_files(clone/".agents/skills"/NAME)
            p=project("remote")
            if NAME not in call(p,"add",SOURCE,"--list"):
                raise AssertionError("Public discovery failed")
            call(p,"add",SOURCE,"--skill",NAME,"-a","codex","--copy","-y")
            target=p/".agents/skills"/NAME
            verify(target,public)
            call(p,"check")
            call(p,"update",NAME,"-p","-y")
            verify(target,public)
            print("PASS: public source install, check and no-op update")
    print("PASS: Skills CLI",version)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--remote",action="store_true")
    run(p.parse_args().remote)
