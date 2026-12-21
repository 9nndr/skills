"""Optional offline Codex discovery probe. Always uses a disposable profile."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    env = dict(os.environ, HOME=tmp, CODEX_HOME=tmp + "/.codex")
    Path(env["CODEX_HOME"]).mkdir()
    subprocess.run([sys.executable, "-B", str(root / "scripts/toolkit.py"),
                    "install", "--apply"], env=env, check=True, stdout=subprocess.DEVNULL)
    calls = [
        {"method": "initialize", "id": 1,
         "params": {"clientInfo": {"name": "discovery", "version": "1"}}},
        {"method": "initialized", "params": {}},
        {"method": "skills/list", "id": 2, "params": {"cwds": [tmp], "forceReload": True}},
    ]
    proc = subprocess.Popen(["codex", "app-server"], cwd=tmp, env=env,
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    try:
        import signal
        signal.signal(signal.SIGALRM, lambda *_: sys.exit("Discovery timeout"))
        signal.alarm(30)
        for call in calls:
            print(json.dumps(call), file=proc.stdin, flush=True)
        for line in proc.stdout:
            msg = json.loads(line)
            if msg.get("id") != 2:
                continue
            if "error" in msg:
                sys.exit(str(msg["error"]))
            row = msg["result"]["data"][0]
            found = {s["name"] for s in row["skills"] if s.get("enabled", True)
                     and Path(s["path"]).resolve().is_relative_to(root / "skills")}
            expected = {p.parent.name for p in (root / "skills").glob("*/SKILL.md")}
            if found != expected or row.get("errors"):
                sys.exit(str((expected - found, row.get("errors"))))
            print("Codex discovered", len(found), "enabled skills")
            break
        else:
            sys.exit("Codex exited before discovery")
    finally:
        signal.alarm(0)
        proc.terminate()
        proc.wait(timeout=5)
