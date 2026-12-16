#!/usr/bin/env python3
"""Diagnose unhealthy pods from saved `kubectl get pods -o json` output, offline.

Classifies CrashLoopBackOff (with exit code meaning), OOMKilled, ImagePullBackOff,
CreateContainerConfigError, Pending/Unschedulable (resources, taints, affinity, PVCs),
failing readiness, evictions and stuck Terminating pods, and prints the next read-only
kubectl commands for each. Optional events (`kubectl get events -o json`) add evidence.

Examples:
  kubectl get pods -n shop -o json > pods.json
  kubectl get events -n shop -o json > events.json
  diagnose_pods.py pods.json --events events.json
  kubectl get pods -A -o json | diagnose_pods.py - --json

Exit codes: 0 = all pods healthy, 1 = problems found, 2 = input error.
"""

from __future__ import annotations

import argparse
import json
import re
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

EXIT_CODES = {
    0: "exited successfully (a long-running container must not exit; check command/args)",
    1: "application error (read the previous logs)",
    2: "misuse of shell builtin / bad arguments",
    126: "command found but not executable (permissions, wrong architecture binary)",
    127: "command not found (wrong command/args, missing binary in image, PATH)",
    128: "invalid exit argument",
    134: "SIGABRT (abort, often an assertion or native crash)",
    137: "SIGKILL (OOM kill or liveness probe kill or forced termination)",
    139: "SIGSEGV (segmentation fault, native code or wrong architecture)",
    143: "SIGTERM (stopped by kubelet; normal on shutdown, suspicious in a loop)",
}

SCHED_PATTERNS = [
    (r"Insufficient (cpu|memory|nvidia\.com/gpu|ephemeral-storage|[\w./-]+)", "insufficient-resources"),
    (r"untolerated taint|had taint|didn't tolerate", "taints"),
    (r"didn't match Pod's node affinity|node\(s\) didn't match node selector|node affinity/selector", "node-affinity"),
    (
        r"unbound immediate PersistentVolumeClaims|persistentvolumeclaim .* not found|didn't find available persistent volumes",
        "pvc",
    ),
    (r"volume node affinity conflict", "pv-zone"),
    (r"Too many pods", "pod-limit"),
    (r"didn't have free ports|free ports", "host-port"),
    (r"didn't match pod (anti-)?affinity rules|pod affinity", "pod-affinity"),
    (r"didn't satisfy existing pods anti-affinity", "pod-affinity"),
    (r"topology spread constraints", "topology-spread"),
    (r"node\(s\) were unschedulable|unschedulable", "cordoned"),
]

ADVICE = {
    "crashloop": "Read the previous container's logs; fix the crash, not the restart policy.",
    "oomkilled": "Memory limit too low or a leak: compare usage to limits (resource-sizing), raise the limit or fix the leak.",
    "image-pull": "Check image name/tag exists, registry auth (imagePullSecrets) and node network/platform.",
    "config-error": "A referenced ConfigMap/Secret or key is missing; create it or fix the reference.",
    "create-error": "The runtime could not create the container; read the message (bad mount, securityContext, command).",
    "insufficient-resources": "No node has enough free allocatable; lower requests, add nodes or let the autoscaler scale.",
    "taints": "Nodes are tainted; add a matching toleration only if the pod belongs on those nodes.",
    "node-affinity": "nodeSelector/affinity matches no node; check node labels.",
    "pvc": "The PVC is not bound; check StorageClass, provisioner and the PVC's events.",
    "pv-zone": "The volume is in another zone than the schedulable nodes; use WaitForFirstConsumer binding.",
    "pod-limit": "Nodes reached max pods; add nodes or raise max-pods.",
    "host-port": "hostPort already taken on every candidate node; remove hostPort or spread pods.",
    "pod-affinity": "Pod (anti-)affinity cannot be satisfied with the current nodes/replicas.",
    "topology-spread": "Topology spread constraints cannot be satisfied; relax whenUnsatisfiable or maxSkew.",
    "cordoned": "Nodes are cordoned; uncordon or wait for new nodes.",
    "unschedulable": "Read the scheduler message in the pod's events.",
    "not-ready": "Readiness probe is failing; check the probe path/port and app startup time (startupProbe).",
    "evicted": "Node pressure eviction; set requests close to real usage and check node disk/memory pressure.",
    "terminating": "Pod stuck Terminating: check finalizers and the node's status; force delete only as a last resort.",
    "restarts": "Frequent restarts: check previous logs and liveness probe timing.",
    "init": "An init container is failing or waiting; read its logs (-c <init-container>).",
    "container-creating": "Stuck creating: usually volume mount/attach or CNI problems; read the pod events.",
    "failed": "Pod failed; read the container termination reason and logs.",
}


def _q(x: str) -> str:
    return shlex.quote(str(x))


def _short(text, n=220) -> str:
    text = " ".join(str(text or "").split())
    return text if len(text) <= n else text[: n - 3] + "..."


def explain_exit(code) -> str:
    if code is None:
        return ""
    try:
        code = int(code)
    except (TypeError, ValueError):
        return ""
    if code in EXIT_CODES:
        return EXIT_CODES[code]
    if code > 128:
        return f"killed by signal {code - 128}"
    return "application-specific exit code"


def events_for(events, ns, name):
    out = []
    for ev in events:
        inv = ev.get("involvedObject") or ev.get("regarding") or {}
        if inv.get("name") == name and (inv.get("namespace") or ev.get("metadata", {}).get("namespace")) in (ns, None):
            out.append(ev)
    out.sort(key=lambda e: str(e.get("lastTimestamp") or e.get("eventTime") or ""))
    return out


def classify_sched(message: str) -> list:
    cats = []
    for pattern, cat in SCHED_PATTERNS:
        if re.search(pattern, message or "", re.I) and cat not in cats:
            cats.append(cat)
    return cats or ["unschedulable"]


# Categories where the container ran, so its logs are worth reading.
LOG_CATEGORIES = {"crashloop", "oomkilled", "init", "restarts", "not-ready", "failed", "create-error"}


def commands(ns, pod, container=None, previous=False, extra=(), logs=True):
    n = f"-n {_q(ns)}"
    cmds = [f"kubectl describe pod {_q(pod)} {n}"]
    if container and logs:
        cname = container[: -len(" (init)")] if container.endswith(" (init)") else container
        cmds.append(
            f"kubectl logs {_q(pod)} {n} -c {_q(cname)}" + (" --previous --tail=200" if previous else " --tail=200")
        )
    cmds.append(f"kubectl get events {n} --field-selector involvedObject.name={_q(pod)} --sort-by=.lastTimestamp")
    cmds.extend(extra)
    return cmds


def diagnose_pod(pod: dict, events=(), restart_threshold=5) -> list:
    meta = pod.get("metadata") or {}
    status = pod.get("status") or {}
    ns = meta.get("namespace") or "default"
    name = meta.get("name", "?")
    owner = ((meta.get("ownerReferences") or [{}])[0]).get("kind")
    phase = status.get("phase", "Unknown")
    evs = events_for(events, ns, name)
    problems = []

    def add(kind, problem, cause, container=None, evidence=None, previous=False, extra=(), advice=None):
        problems.append(
            {
                "pod": f"{ns}/{name}",
                "owner": owner,
                "phase": phase,
                "container": container,
                "category": kind,
                "problem": problem,
                "cause": cause,
                "evidence": [e for e in (evidence or []) if e],
                "advice": advice or ADVICE[kind],
                "next": commands(ns, name, container, previous, extra, kind in LOG_CATEGORIES),
            }
        )

    if meta.get("deletionTimestamp"):
        fin = meta.get("finalizers") or []
        add(
            "terminating",
            "stuck Terminating",
            f"deletion requested at {meta['deletionTimestamp']}" + (f"; finalizers: {', '.join(fin)}" if fin else ""),
            extra=[f"kubectl get pod {_q(name)} -n {_q(ns)} -o jsonpath='{{.metadata.finalizers}}'"],
        )
        return problems

    if status.get("reason") == "Evicted":
        add("evicted", "Evicted", _short(status.get("message")))
        return problems

    if phase == "Pending":
        for cond in status.get("conditions") or []:
            if cond.get("type") == "PodScheduled" and cond.get("status") == "False":
                msg = cond.get("message") or ""
                cats = classify_sched(msg)
                add(
                    cats[0],
                    f"Pending: {cond.get('reason', 'Unschedulable')} ({', '.join(cats)})",
                    _short(msg, 400),
                    advice=" ".join(ADVICE[c] for c in cats),
                    extra=["kubectl describe nodes | grep -A 8 'Allocated resources'"]
                    if "insufficient-resources" in cats
                    else (),
                )
                return problems

    statuses = [("init", s) for s in status.get("initContainerStatuses") or []]
    statuses += [("main", s) for s in status.get("containerStatuses") or []]
    for group, cs in statuses:
        cname = cs.get("name")
        state = cs.get("state") or {}
        last = (cs.get("lastState") or {}).get("terminated") or {}
        waiting = state.get("waiting") or {}
        term = state.get("terminated") or {}
        reason = waiting.get("reason") or term.get("reason")
        restarts = cs.get("restartCount", 0) or 0
        label = f"{cname} (init)" if group == "init" else cname
        if group == "init" and term and term.get("exitCode") == 0:
            continue
        if reason == "CrashLoopBackOff":
            code = last.get("exitCode")
            if last.get("reason") == "OOMKilled":
                add(
                    "oomkilled",
                    "CrashLoopBackOff (OOMKilled)",
                    f"container exceeded its memory limit; {restarts} restarts",
                    label,
                    [f"lastState: OOMKilled exitCode={code}"],
                    previous=True,
                )
            else:
                cause = f"exit code {code}: {explain_exit(code)}" if code is not None else "container keeps exiting"
                add(
                    "init" if group == "init" else "crashloop",
                    "CrashLoopBackOff",
                    f"{cause}; {restarts} restarts",
                    label,
                    [f"lastState: {last.get('reason')} exitCode={code}" if last else None],
                    previous=True,
                )
        elif reason in ("ImagePullBackOff", "ErrImagePull", "InvalidImageName", "ErrImageNeverPull"):
            msg = waiting.get("message") or ""
            hint = "image or tag does not exist"
            if re.search(r"unauthorized|authentication required|denied|403|401", msg, re.I):
                hint = "registry denied access (missing or wrong imagePullSecrets)"
            elif re.search(r"no match for platform|exec format", msg, re.I):
                hint = "image has no variant for the node's CPU architecture"
            elif re.search(r"timeout|i/o timeout|no such host|connection refused|TLS", msg, re.I):
                hint = "node cannot reach the registry (DNS, egress, proxy, TLS)"
            elif reason == "InvalidImageName":
                hint = "image reference is malformed"
            elif reason == "ErrImageNeverPull":
                hint = "imagePullPolicy Never and the image is not on the node"
            add("image-pull", reason, hint, label, [f"image: {cs.get('image')}", _short(msg)])
        elif reason in ("CreateContainerConfigError",):
            add("config-error", reason, _short(waiting.get("message")), label)
        elif reason in ("CreateContainerError", "RunContainerError", "ContainerCannotRun"):
            add("create-error", reason, _short(waiting.get("message") or term.get("message")), label)
        elif reason == "OOMKilled" or (last.get("reason") == "OOMKilled" and restarts):
            add("oomkilled", "OOMKilled", f"memory limit exceeded; {restarts} restarts", label, previous=True)
        elif reason == "ContainerCreating" or (reason == "PodInitializing" and group == "main"):
            mount = [
                e for e in evs if e.get("reason") in ("FailedMount", "FailedAttachVolume", "FailedCreatePodSandBox")
            ]
            if mount:
                add(
                    "container-creating",
                    reason,
                    _short(mount[-1].get("message")),
                    label,
                    [f"event {mount[-1].get('reason')}"],
                )
            elif reason == "ContainerCreating":
                add(
                    "container-creating",
                    reason,
                    "still creating; normal for a few seconds, otherwise read the events (pass --events)",
                    label,
                )
        elif term and group == "main" and phase == "Failed":
            code = term.get("exitCode")
            add("failed", f"terminated: {term.get('reason')}", f"exit code {code}: {explain_exit(code)}", label)
        elif group == "init" and waiting and reason not in (None, "PodInitializing"):
            add("init", f"init container waiting: {reason}", _short(waiting.get("message")), label)
        elif restarts >= restart_threshold and state.get("running"):
            code = last.get("exitCode")
            add(
                "oomkilled" if last.get("reason") == "OOMKilled" else "restarts",
                f"{restarts} restarts",
                f"last termination: {last.get('reason')} exit code {code}: {explain_exit(code)}",
                label,
                previous=True,
            )
        elif group == "main" and state.get("running") and cs.get("ready") is False and phase == "Running":
            probe = [e for e in evs if "Readiness probe failed" in str(e.get("message", ""))]
            add(
                "not-ready",
                "Running but not Ready",
                _short(probe[-1]["message"]) if probe else "readiness probe failing or still starting",
                label,
            )
    if phase == "Failed" and not problems:
        add("failed", f"Failed: {status.get('reason') or 'unknown'}", _short(status.get("message")))
    return problems


def load_json_or_yaml(path: str):
    text = sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")
    objs = []
    for doc in parse_yaml_documents(text):
        objs.extend(iter_k8s_objects(doc))
    return objs


def diagnose(pods, events=(), namespace=None, restart_threshold=5):
    report = {"pods": 0, "healthy": 0, "problems": []}
    for pod in pods:
        if pod.get("kind", "Pod") != "Pod":
            continue
        ns = (pod.get("metadata") or {}).get("namespace") or "default"
        if namespace and ns != namespace:
            continue
        report["pods"] += 1
        found = diagnose_pod(pod, events, restart_threshold)
        if not found and (pod.get("status") or {}).get("phase") == "Succeeded":
            report["healthy"] += 1
            continue
        if found:
            report["problems"].extend(found)
        else:
            report["healthy"] += 1
    return report


def render(report) -> str:
    probs = report["problems"]
    pods = len({p["pod"] for p in probs})
    lines = [f"Pods: {report['pods']} checked, {report['healthy']} healthy, {pods} with problems", ""]
    for p in probs:
        where = p["pod"] + (f" [{p['container']}]" if p["container"] else "")
        lines.append(f"{where}: {p['problem']}")
        lines.append(f"  cause:  {p['cause']}")
        for e in p["evidence"]:
            lines.append(f"  seen:   {e}")
        lines.append(f"  advice: {p['advice']}")
        lines.append("  next:")
        lines.extend(f"    {c}" for c in p["next"])
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Diagnose unhealthy pods from kubectl get pods -o json (offline).")
    p.add_argument("pods", help="file with `kubectl get pods -o json` (or -o yaml) output, or '-' for stdin")
    p.add_argument("--events", help="file with `kubectl get events -o json` output")
    p.add_argument("--namespace", "-n", help="only pods in this namespace")
    p.add_argument("--restart-threshold", type=int, default=5, help="flag running pods with this many restarts")
    p.add_argument("--json", action="store_true", help="print JSON")
    args = p.parse_args(argv)
    try:
        pods = load_json_or_yaml(args.pods)
        events = load_json_or_yaml(args.events) if args.events else []
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    report = diagnose(pods, events, args.namespace, args.restart_threshold)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        sys.stdout.write(render(report))
    return 1 if report["problems"] else 0


if __name__ == "__main__":
    sys.exit(main())
