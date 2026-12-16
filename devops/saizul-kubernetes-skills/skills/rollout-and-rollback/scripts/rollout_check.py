#!/usr/bin/env python3
"""Review rollout safety of workloads and read rollout status, offline.

  spec    review Deployment/StatefulSet/DaemonSet manifests (YAML or kubectl JSON) for
          settings that cause downtime or block rollbacks: single replica, Recreate,
          maxUnavailable that takes everything down, no readinessProbe, revisionHistoryLimit
          0, mutable image tags, missing or blocking PodDisruptionBudgets, minReadySeconds.
  status  read `kubectl get deploy,sts,ds -o json` (with .status) and report each
          workload as complete, progressing, stalled or degraded, with the read-only
          commands to inspect it and the rollback command to propose (never run here).

Examples:
  rollout_check.py spec k8s/
  kubectl get deploy -n shop -o json | rollout_check.py status -
  rollout_check.py status deploy.json --json

Exit codes: spec 0/1 = no findings / findings at or above --fail-on;
status 0 = every workload complete, 1 = something is not complete; 2 = input error.
"""

from __future__ import annotations

import argparse
import json
import shlex
import sys
from pathlib import Path

# --- begin mini-yaml (keep identical in every script; tests/test_mini_yaml.py checks) ---
# A small YAML subset parser for Kubernetes manifests, standard library only.
# Supports: multiple documents (---), block maps and sequences (including "- key: v"
# items and sequences at the same indent as their key), quoted and plain scalars,
# int/float/bool/null, flow [..] and {..} collections, | and > block scalars, comments.
# Not supported: anchors/aliases, tags, multi-line plain or quoted scalars, complex keys.
# JSON input (for example `kubectl get ... -o json`) is detected and parsed with json.


class YamlError(ValueError):
    pass


def _strip_comment(s):
    quote = None
    for i, ch in enumerate(s):
        if quote:
            if ch == quote:
                quote = None
        elif ch in "\"'" and (i == 0 or s[i - 1] in " \t[{,:-"):
            quote = ch
        elif ch == "#" and (i == 0 or s[i - 1] in " \t"):
            return s[:i].rstrip()
    return s.rstrip()


def _split_key(s):
    """Return (key, rest) when s is 'key: value' or 'key:', else None."""
    if s[:1] in "\"'":
        end = s.find(s[0], 1)
        while end != -1 and s[0] == "'" and s[end + 1 : end + 2] == "'":
            end = s.find("'", end + 2)
        if end == -1:
            return None
        after = s[end + 1 :]
        if after.startswith(":") and (len(after) == 1 or after[1] in " \t"):
            return _scalar(s[: end + 1]), after[1:].strip()
        return None
    if s[:1] in "[{":
        return None
    i = 0
    while True:
        i = s.find(":", i)
        if i == -1:
            return None
        if i + 1 == len(s) or s[i + 1] in " \t":
            key = s[:i].strip()
            return (key, s[i + 1 :].strip()) if key else None
        i += 1


def _split_flow(s):
    parts, depth, quote, cur = [], 0, None, ""
    for ch in s:
        if quote:
            cur += ch
            if ch == quote:
                quote = None
            continue
        if ch in "\"'":
            quote = ch
        elif ch in "[{":
            depth += 1
        elif ch in "]}":
            depth -= 1
        elif ch == "," and depth == 0:
            parts.append(cur.strip())
            cur = ""
            continue
        cur += ch
    if cur.strip():
        parts.append(cur.strip())
    return parts


def _scalar(s):
    s = s.strip()
    if not s:
        return None
    if s[0] == '"' and s.endswith('"') and len(s) >= 2:
        body = s[1:-1]
        for a, b in (("\\\\", "\0"), ('\\"', '"'), ("\\n", "\n"), ("\\t", "\t"), ("\0", "\\")):
            body = body.replace(a, b)
        return body
    if s[0] == "'" and s.endswith("'") and len(s) >= 2:
        return s[1:-1].replace("''", "'")
    if s[0] == "[" and s.endswith("]"):
        return [_scalar(p) for p in _split_flow(s[1:-1])]
    if s[0] == "{" and s.endswith("}"):
        out = {}
        for p in _split_flow(s[1:-1]):
            kv = _split_key(p)
            if kv is None:
                out[_scalar(p)] = None
            else:
                out[kv[0]] = _scalar(kv[1])
        return out
    if s[0] in "&*!":
        raise YamlError(f"anchors, aliases and tags are not supported: {s[:30]!r}")
    low = s.lower()
    if low in ("true", "false"):
        return low == "true"
    if low in ("null", "~"):
        return None
    try:
        if s.lstrip("+-").isdigit():
            return int(s)
        if any(c.isdigit() for c in s) and s.replace(".", "", 1).replace("e", "", 1).lstrip("+-").isdigit():
            return float(s)
    except ValueError:
        pass
    return s


class _Parser:
    def __init__(self, raw_lines, first_lineno=1):
        self.raw = raw_lines
        self.base = first_lineno
        self.items = []  # [indent, content, raw_index]
        for idx, line in enumerate(raw_lines):
            if "\t" in line[: len(line) - len(line.lstrip())]:
                raise YamlError(f"line {first_lineno + idx}: tab indentation")
            content = _strip_comment(line.strip())
            if content:
                self.items.append([len(line) - len(line.lstrip(" ")), content, idx])
        self.pos = 0

    def err(self, msg):
        lineno = self.base + self.items[min(self.pos, len(self.items) - 1)][2] if self.items else self.base
        raise YamlError(f"line {lineno}: {msg}")

    def parse(self):
        if not self.items:
            return None
        try:
            value = self.block(self.items[0][0])
        except YamlError as exc:
            if str(exc).startswith("line "):
                raise
            # scalar errors: the offending item was consumed just before the error
            raise YamlError(f"line {self.base + self.items[max(self.pos - 1, 0)][2]}: {exc}") from None
        if self.pos < len(self.items):
            self.err(f"unexpected content {self.items[self.pos][1]!r}")
        return value

    def block(self, indent):
        content = self.items[self.pos][1]
        if content == "-" or content.startswith("- "):
            return self.seq(indent)
        if _split_key(content) is not None:
            return self.mapping(indent)
        self.pos += 1
        return _scalar(content)

    def child(self, parent_indent, allow_seq_same_indent):
        if self.pos >= len(self.items):
            return None
        ind, content, _ = self.items[self.pos]
        if ind > parent_indent:
            return self.block(ind)
        if allow_seq_same_indent and ind == parent_indent and (content == "-" or content.startswith("- ")):
            return self.seq(ind)
        return None

    def block_scalar(self, indicator, parent_indent):
        raw_idx = self.items[self.pos - 1][2] + 1
        lines = []
        while raw_idx < len(self.raw):
            line = self.raw[raw_idx]
            if line.strip() and len(line) - len(line.lstrip(" ")) <= parent_indent:
                break
            lines.append(line)
            raw_idx += 1
        while self.pos < len(self.items) and self.items[self.pos][2] < raw_idx:
            self.pos += 1
        nonblank = [ln for ln in lines if ln.strip()]
        cut = min((len(ln) - len(ln.lstrip(" ")) for ln in nonblank), default=0)
        body = [ln[cut:] if ln.strip() else "" for ln in lines]
        while body and not body[-1]:
            body.pop()
        if indicator.startswith(">"):
            text, prev = "", None
            for ln in body:
                if prev is None:
                    text = ln
                elif not ln or not prev or ln.startswith(" ") or prev.startswith(" "):
                    text += "\n" + ln
                else:
                    text += " " + ln
                prev = ln
        else:
            text = "\n".join(body)
        if body and not indicator.endswith("-"):
            text += "\n"
        return text

    def value_after_key(self, rest, indent):
        if rest in ("|", ">", "|-", ">-", "|+", ">+"):
            return self.block_scalar(rest, indent)
        if rest == "":
            return self.child(indent, True)
        return _scalar(rest)

    def mapping(self, indent):
        out = {}
        while self.pos < len(self.items):
            ind, content, _ = self.items[self.pos]
            if ind < indent:
                break
            if ind > indent:
                self.err("bad indentation")
            if content == "-" or content.startswith("- "):
                break
            kv = _split_key(content)
            if kv is None:
                self.err(f"expected 'key: value', got {content!r}")
            key, rest = kv
            self.pos += 1
            if key == "<<":
                self.err("merge keys are not supported")
            out[key] = self.value_after_key(rest, indent)
        return out

    def seq(self, indent):
        out = []
        while self.pos < len(self.items):
            ind, content, raw_idx = self.items[self.pos]
            if ind != indent or not (content == "-" or content.startswith("- ")):
                if ind > indent:
                    self.err("bad indentation in sequence")
                break
            rest = content[1:].lstrip(" ")
            if not rest:
                self.pos += 1
                out.append(self.child(indent, False))
                continue
            if rest in ("|", ">", "|-", ">-", "|+", ">+"):
                self.pos += 1
                out.append(self.block_scalar(rest, indent))
                continue
            offset = indent + len(content) - len(rest)
            if _split_key(rest) is not None or rest == "-" or rest.startswith("- "):
                self.items[self.pos] = [offset, rest, raw_idx]
                out.append(self.block(offset))
            else:
                self.pos += 1
                out.append(_scalar(rest))
        return out


def parse_yaml_documents(text):
    """Parse YAML (or JSON) text into a list of documents; empty documents are dropped."""
    stripped = text.lstrip()
    if stripped[:1] in "[{":
        try:
            return [json.loads(text)]
        except ValueError:
            pass
    docs, cur, start = [], [], 1
    lines = text.splitlines()
    for n, line in enumerate(lines, 1):
        if line.startswith("---") and (len(line) == 3 or line[3] in " \t"):
            docs.append((start, cur))
            rest = line[3:].strip()
            cur, start = ([rest] if rest and not rest.startswith("#") else []), n + (0 if rest else 1)
        elif line.rstrip() == "...":
            docs.append((start, cur))
            cur, start = [], n + 1
        elif not cur and line.startswith("%"):
            start = n + 1
        else:
            cur.append(line)
    docs.append((start, cur))
    out = []
    for first, raw in docs:
        value = _Parser(raw, first).parse()
        if value is not None:
            out.append(value)
    return out


def iter_k8s_objects(doc):
    """Yield Kubernetes objects from a document, unwrapping kind: List / *List items."""
    if isinstance(doc, list):
        for d in doc:
            yield from iter_k8s_objects(d)
    elif isinstance(doc, dict):
        if isinstance(doc.get("items"), list) and str(doc.get("kind", "List")).endswith("List"):
            for d in doc["items"]:
                yield from iter_k8s_objects(d)
        elif doc:
            yield doc


def load_k8s_objects(paths, stdin=None):
    """Load objects from files, directories (*.yaml, *.yml, *.json) or '-' (stdin).

    Returns (objects, errors); each object is (source, obj)."""
    objects, errors = [], []
    files = []
    for p in paths:
        if p == "-":
            files.append(("<stdin>", None))
            continue
        path = Path(p)
        if path.is_dir():
            for f in sorted(path.rglob("*")):
                if f.suffix in (".yaml", ".yml", ".json") and f.is_file():
                    files.append((str(f), f))
        elif path.is_file():
            files.append((str(path), path))
        else:
            errors.append(f"{p}: no such file or directory")
    for name, f in files:
        try:
            text = (stdin if stdin is not None else sys.stdin).read() if f is None else f.read_text(encoding="utf-8")
            for doc in parse_yaml_documents(text):
                for obj in iter_k8s_objects(doc):
                    objects.append((name, obj))
        except (YamlError, ValueError, UnicodeDecodeError) as exc:
            errors.append(f"{name}: {exc}")
    return objects, errors


# --- end mini-yaml ---

SEVERITIES = ["info", "low", "medium", "high", "critical"]
KINDS = {"Deployment", "StatefulSet", "DaemonSet"}


def _q(x) -> str:
    return shlex.quote(str(x))


def _int_or_percent(value, total: int, round_up: bool) -> int:
    if value is None:
        return 0
    s = str(value)
    if s.endswith("%"):
        frac = float(s[:-1]) / 100 * total
        return int(-(-frac // 1)) if round_up else int(frac)
    return int(s)


def _ref(obj) -> str:
    meta = obj.get("metadata") or {}
    return f"{obj.get('kind')}/{meta.get('namespace') or 'default'}/{meta.get('name')}"


def _selector_matches(selector: dict, labels: dict) -> bool:
    if not selector:
        return False
    for k, v in (selector.get("matchLabels") or {}).items():
        if labels.get(k) != v:
            return False
    for expr in selector.get("matchExpressions") or []:
        key, op, vals = expr.get("key"), expr.get("operator"), expr.get("values") or []
        if op == "In" and labels.get(key) not in vals:
            return False
        if op == "NotIn" and labels.get(key) in vals:
            return False
        if op == "Exists" and key not in labels:
            return False
        if op == "DoesNotExist" and key in labels:
            return False
    return bool(selector.get("matchLabels") or selector.get("matchExpressions"))


def review_spec(objects) -> list:
    findings = []
    pdbs = [o for _s, o in objects if o.get("kind") == "PodDisruptionBudget"]

    for source, obj in objects:
        kind = obj.get("kind")
        if kind not in KINDS:
            continue
        spec = obj.get("spec") or {}
        meta = obj.get("metadata") or {}
        tpl = spec.get("template") or {}
        pod = tpl.get("spec") or {}
        labels = (tpl.get("metadata") or {}).get("labels") or {}
        replicas = spec.get("replicas", 1) if kind != "DaemonSet" else None
        ref = _ref(obj)

        def add(rule, sev, msg, fix, ref=ref, source=source):
            findings.append(
                {"rule": rule, "severity": sev, "object": ref, "source": source, "message": msg, "fix": fix}
            )

        if (
            kind != "DaemonSet"
            and isinstance(replicas, int)
            and replicas < 2
            and not meta.get("annotations", {}).get("kubernetes-skills/single-replica-ok")
        ):
            add(
                "single-replica",
                "medium",
                f"replicas: {replicas} - every rollout, eviction or node drain causes downtime",
                "replicas: 2+ (or an HPA with minReplicas: 2) and a PodDisruptionBudget",
            )
        containers = pod.get("containers") or []
        no_ready = [c.get("name") for c in containers if not c.get("readinessProbe")]
        if no_ready:
            add(
                "readiness-probe-missing",
                "high",
                f"containers without readinessProbe: {', '.join(map(str, no_ready))} - the rollout marks broken pods ready",
                "add a readinessProbe; without it maxUnavailable/maxSurge cannot protect you",
            )
        for c in containers:
            image = str(c.get("image", ""))
            last = image.rsplit("/", 1)[-1]
            if image and "@sha256:" not in image and (":" not in last or last.endswith(":latest")):
                add(
                    "mutable-image-tag",
                    "medium",
                    f"container {c.get('name')} uses {image} - `rollout undo` restores the same tag, not the old image",
                    "deploy immutable version tags or digests",
                )
        rhl = spec.get("revisionHistoryLimit")
        if kind == "Deployment" and rhl == 0:
            add(
                "no-revision-history",
                "high",
                "revisionHistoryLimit: 0 - old ReplicaSets are deleted, `kubectl rollout undo` has nothing to go back to",
                "revisionHistoryLimit: 5 (default 10)",
            )
        mrs = spec.get("minReadySeconds", 0) or 0
        if kind == "Deployment" and mrs == 0 and containers:
            add(
                "min-ready-seconds",
                "low",
                "minReadySeconds: 0 - a pod that crashes seconds after becoming ready still counts as available",
                "minReadySeconds: 10 (longer than your crash-on-start window)",
            )
        pds = spec.get("progressDeadlineSeconds")
        if kind == "Deployment" and isinstance(pds, int) and pds > 1800:
            add(
                "progress-deadline-long",
                "low",
                f"progressDeadlineSeconds: {pds} - a stuck rollout is reported very late",
                "keep it near the default 600 unless startup really takes longer",
            )

        if kind == "Deployment":
            strat = spec.get("strategy") or {}
            stype = strat.get("type", "RollingUpdate")
            if stype == "Recreate":
                add(
                    "recreate-strategy",
                    "medium",
                    "strategy Recreate - all pods stop before new ones start (downtime on every deploy)",
                    "use RollingUpdate unless the app cannot run two versions at once (then document it)",
                )
            else:
                ru = strat.get("rollingUpdate") or {}
                total = replicas if isinstance(replicas, int) else 1
                try:
                    mu = _int_or_percent(ru.get("maxUnavailable", "25%"), total, False)
                    ms = _int_or_percent(ru.get("maxSurge", "25%"), total, True)
                except ValueError:
                    mu, ms = 0, 1
                if mu == 0 and ms == 0:
                    add(
                        "rolling-update-invalid",
                        "high",
                        "maxUnavailable and maxSurge are both 0 - the API rejects this",
                        "maxSurge: 1, maxUnavailable: 0",
                    )
                elif total > 1 and mu >= total:
                    add(
                        "rolling-update-all-unavailable",
                        "high",
                        f"maxUnavailable resolves to {mu} of {total} replicas - all pods can go down at once",
                        "maxUnavailable: 0 and maxSurge: 1 (or 25%)",
                    )
        elif kind == "StatefulSet":
            us = spec.get("updateStrategy") or {}
            if us.get("type") == "OnDelete":
                add(
                    "ondelete-strategy",
                    "info",
                    "updateStrategy OnDelete - pods update only when deleted by hand",
                    "RollingUpdate (with partition for canaries) unless manual control is intended",
                )
            if spec.get("podManagementPolicy") == "Parallel":
                add(
                    "parallel-pod-management",
                    "info",
                    "podManagementPolicy Parallel - pods start and stop together",
                    "OrderedReady for quorum-based systems",
                )
        elif kind == "DaemonSet":
            us = spec.get("updateStrategy") or {}
            if us.get("type") == "OnDelete":
                add(
                    "ondelete-strategy",
                    "info",
                    "updateStrategy OnDelete - nodes keep the old pod until it is deleted",
                    "RollingUpdate with maxUnavailable: 1",
                )

        if kind != "DaemonSet" and isinstance(replicas, int) and replicas >= 2:
            ns = meta.get("namespace") or "default"
            matching = [
                p
                for p in pdbs
                if ((p.get("metadata") or {}).get("namespace") or "default") == ns
                and _selector_matches((p.get("spec") or {}).get("selector") or {}, labels)
            ]
            if not matching:
                add(
                    "pdb-missing",
                    "low",
                    "no PodDisruptionBudget selects these pods (in the given files) - a node drain can evict all",
                    "PodDisruptionBudget with maxUnavailable: 1 and the same selector",
                )
            for p in matching:
                ps = p.get("spec") or {}
                pref = _ref(p)
                try:
                    if "minAvailable" in ps and _int_or_percent(ps["minAvailable"], replicas, True) >= replicas:
                        add(
                            "pdb-blocks-drain",
                            "medium",
                            f"{pref} minAvailable {ps['minAvailable']} with {replicas} replicas - node drains hang",
                            "maxUnavailable: 1 (or minAvailable below replicas)",
                        )
                    if "maxUnavailable" in ps and _int_or_percent(ps["maxUnavailable"], replicas, False) == 0:
                        add(
                            "pdb-blocks-drain",
                            "medium",
                            f"{pref} maxUnavailable 0 - voluntary evictions are never allowed",
                            "maxUnavailable: 1",
                        )
                except ValueError:
                    pass
    findings.sort(key=lambda f: (-SEVERITIES.index(f["severity"]), f["object"], f["rule"]))
    return findings


def _cond(status, ctype):
    for c in status.get("conditions") or []:
        if c.get("type") == ctype:
            return c
    return None


def rollout_status(obj) -> dict:
    kind = obj.get("kind")
    meta = obj.get("metadata") or {}
    spec = obj.get("spec") or {}
    st = obj.get("status") or {}
    ns, name = meta.get("namespace") or "default", meta.get("name")
    res = {"object": _ref(obj), "state": "complete", "details": [], "next": [], "rollback": None}
    target = f"{kind.lower()}/{name}"
    n = f"-n {_q(ns)}"
    gen, obs = meta.get("generation"), st.get("observedGeneration")
    if kind == "DaemonSet":
        want = st.get("desiredNumberScheduled", 0)
        updated = st.get("updatedNumberScheduled", 0)
        avail = st.get("numberAvailable", 0)
        unavailable = st.get("numberUnavailable", 0)
    else:
        want = spec.get("replicas", 1)
        updated = st.get("updatedReplicas", 0)
        avail = st.get("availableReplicas", 0) if kind == "Deployment" else st.get("readyReplicas", 0)
        unavailable = st.get("unavailableReplicas", max(0, want - (avail or 0)))
        if kind == "StatefulSet" and st.get("currentRevision") != st.get("updateRevision"):
            res["details"].append(
                f"currentRevision {st.get('currentRevision')} != updateRevision {st.get('updateRevision')}"
            )
    res["details"].append(f"desired {want}, updated {updated}, available {avail}, unavailable {unavailable or 0}")
    progressing = _cond(st, "Progressing")
    available = _cond(st, "Available")
    if spec.get("paused"):
        res["state"] = "paused"
        res["details"].append("rollout is paused")
        res["next"].append(f"kubectl rollout resume {target} {n}   # only when you intend to continue")
    elif gen is not None and obs is not None and obs < gen:
        res["state"] = "progressing"
        res["details"].append(f"controller has not observed generation {gen} yet (observed {obs})")
    elif (
        progressing and progressing.get("status") == "False" and progressing.get("reason") == "ProgressDeadlineExceeded"
    ):
        res["state"] = "stalled"
        res["details"].append(f"Progressing=False ProgressDeadlineExceeded: {progressing.get('message', '')}".strip())
    elif available and available.get("status") == "False" and (updated or 0) >= want:
        res["state"] = "degraded"
        res["details"].append(f"Available=False: {available.get('message', '')}".strip())
    elif (updated or 0) < want or (avail or 0) < want:
        res["state"] = "progressing"
    if res["state"] != "complete":
        sel = (spec.get("selector") or {}).get("matchLabels") or {}
        selector = ",".join(f"{k}={v}" for k, v in sel.items())
        res["next"] += [
            f"kubectl rollout status {target} {n} --timeout=60s",
            f"kubectl describe {target} {n}",
            f"kubectl rollout history {target} {n}",
        ]
        if selector:
            res["next"].append(f"kubectl get pods {n} -l {_q(selector)} -o wide")
        res["next"].append(f"kubectl get events {n} --sort-by=.lastTimestamp | tail -30")
        if res["state"] in ("stalled", "degraded"):
            res["rollback"] = f"kubectl rollout undo {target} {n}"
    return res


def check_status(objects) -> list:
    return [rollout_status(o) for _s, o in objects if o.get("kind") in KINDS]


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Rollout safety review and rollout status reader (offline).")
    sub = p.add_subparsers(dest="cmd", required=True)
    sp = sub.add_parser("spec", help="review manifests for rollout and rollback safety")
    sp.add_argument("paths", nargs="+", help="files, directories or '-'")
    sp.add_argument("--fail-on", default="high", choices=SEVERITIES)
    sp.add_argument("--ignore", action="append", default=[], metavar="RULE")
    sp.add_argument("--json", action="store_true")
    st = sub.add_parser("status", help="read kubectl get deploy,sts,ds -o json with status")
    st.add_argument("paths", nargs="+", help="files or '-'")
    st.add_argument("--json", action="store_true")
    args = p.parse_args(argv)

    objects, errors = load_k8s_objects(args.paths)
    for e in errors:
        print(f"error: {e}", file=sys.stderr)
    if errors:
        return 2
    if args.cmd == "spec":
        findings = [f for f in review_spec(objects) if f["rule"] not in args.ignore]
        if args.json:
            print(json.dumps({"findings": findings}, indent=2))
        else:
            n = sum(1 for _s, o in objects if o.get("kind") in KINDS)
            print(f"Rollout review: {n} workloads - {len(findings)} finding(s)")
            for f in findings:
                print(f"{f['severity'].upper():8} {f['rule']:30} {f['object']}")
                print(f"         {f['message']}")
                print(f"         fix: {f['fix']}")
        th = SEVERITIES.index(args.fail_on)
        return 1 if any(SEVERITIES.index(f["severity"]) >= th for f in findings) else 0

    results = check_status(objects)
    if not results:
        print("error: no Deployment, StatefulSet or DaemonSet found", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps({"workloads": results}, indent=2))
    else:
        for r in results:
            print(f"{r['state'].upper():12} {r['object']}")
            for d in r["details"]:
                print(f"             {d}")
            if r["next"]:
                print("             inspect:")
                for c in r["next"]:
                    print(f"               {c}")
            if r["rollback"]:
                print(f"             rollback (ask first): {r['rollback']}")
    return 0 if all(r["state"] == "complete" for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
