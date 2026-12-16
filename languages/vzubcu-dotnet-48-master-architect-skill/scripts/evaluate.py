"""Prepare isolated evaluation fixtures and validate evidence-based human scores.
No AI client is invoked automatically; scores are not inferred from keywords.
"""
import argparse
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
def load_cases():
    return json.loads((ROOT/"evals"/"cases.json").read_text(encoding="utf-8"))["cases"]

def write_json(path,data):
    path.write_text(json.dumps(data,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")

def prepare(out,agents):
    out.mkdir(parents=True,exist_ok=False)
    for agent in agents:
        if not re.fullmatch(r"[a-zA-Z0-9_-]+",agent):
            raise ValueError("Invalid agent label")
        for case in load_cases():
            d=out/agent/case["id"]
            w=d/"workspace"
            w.mkdir(parents=True)
            for name,content in case["files"].items():
                p=(w/name).resolve()
                if w.resolve() not in p.parents:
                    raise ValueError("Fixture path escapes workspace")
                p.parent.mkdir(parents=True,exist_ok=True)
                p.write_text(content+"\n",encoding="utf-8")
            (d/"prompt.txt").write_text(case["prompt"]+"\n",encoding="utf-8")
            write_json(d/"score.json",{"agent":agent,"agent_version":"","case_id":case["id"],"status":"not_run",
                "transcript":"","criteria":[{"id":c["id"],"status":"not_run","evidence":""} for c in case["criteria"]]})
    return len(agents)*len(load_cases())

def summarize(out):
    cases={c["id"]:{x["id"] for x in c["criteria"]} for c in load_cases()}
    results={}
    seen=set()
    for p in sorted(out.glob("*/*/score.json")):
        d=json.loads(p.read_text(encoding="utf-8"))
        key=(d["agent"],d["case_id"])
        if key in seen or key[0]!=p.parent.parent.name or key[1]!=p.parent.name or key[1] not in cases:
            raise ValueError("Invalid or duplicate case identity: "+str(p))
        seen.add(key)
        entries=d["criteria"]
        if len(entries)!=len(cases[key[1]]) or {x["id"] for x in entries}!=cases[key[1]]:
            raise ValueError("Invalid criteria: "+str(p))
        statuses=[x["status"] for x in entries]
        if any(x not in {"pass","fail","not_run"} for x in statuses):
            raise ValueError("Invalid criterion status: "+str(p))
        derived="fail" if "fail" in statuses else ("not_run" if "not_run" in statuses else "pass")
        if d["status"]!=derived:
            raise ValueError("Case status does not match criteria: "+str(p))
        if any(x["status"]!="not_run" and not x.get("evidence","").strip() for x in entries):
            raise ValueError("Missing criterion evidence: "+str(p))
        if any(x!="not_run" for x in statuses):
            transcript=d.get("transcript","")
            tp=(p.parent/transcript).resolve()
            if not d.get("agent_version","").strip() or not transcript or p.parent.resolve() not in tp.parents or not tp.is_file() or tp.stat().st_size==0:
                raise ValueError("Missing local transcript or version: "+str(p))
        stats=results.setdefault(key[0],{"pass":0,"fail":0,"not_run":0})
        stats[derived]+=1
    if not results:
        raise ValueError("No prepared scores")
    for agent,stats in results.items():
        if sum(stats.values())!=len(cases):
            raise ValueError("Incomplete case set: "+agent)
    return {"schema_version":1,"method":"manual evidence review","results":results}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    prep=sub.add_parser("prepare");prep.add_argument("out",type=Path);prep.add_argument("--agents",nargs="+",default=["codex","claude","gemini","copilot"])
    summary=sub.add_parser("summarize");summary.add_argument("out",type=Path)
    a=p.parse_args()
    if a.command=="prepare":
        if len(set(a.agents))!=len(a.agents) or any(not re.fullmatch(r"[a-zA-Z0-9_-]+",x) for x in a.agents):
            p.error("Agent labels must be unique and alphanumeric, underscore or hyphen")
        print("Prepared",prepare(a.out,a.agents),"NOT RUN evaluations")
    else:
        print(json.dumps(summarize(a.out),indent=2))
if __name__=="__main__":
    main()
