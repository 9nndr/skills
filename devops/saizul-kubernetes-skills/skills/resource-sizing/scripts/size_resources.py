#!/usr/bin/env python3
"""Right-size Kubernetes CPU/memory requests and limits from observed usage, offline.

Inputs:
  * manifests (YAML or `kubectl get deploy,sts,ds -o json`) with the current resources
  * usage samples: one or more saved `kubectl top pod --containers` outputs (with or
    without the NAMESPACE column from -A), concatenated in one file, or a CSV with
    columns namespace,pod,container,cpu,memory

Recommends requests from the p95 CPU and peak memory plus headroom, a memory limit
(default equal to the memory request), and flags under-provisioned containers, OOM risk,
missing requests and heavily over-provisioned requests. Prints a resources: patch.

Examples:
  for i in $(seq 1 30); do kubectl top pod -n shop --containers --no-headers; sleep 60; done > top.txt
  size_resources.py --usage top.txt k8s/
  size_resources.py k8s/ --check           # QoS and missing values only, no usage
  size_resources.py --usage top.txt k8s/ --headroom 0.3 --cpu-limit none --json

Exit codes: 0 = no risks, 1 = risks found (under-provisioned, OOM risk, missing
requests; --strict adds over-provisioned), 2 = input error.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import math
import re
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

MEM_UNITS = {
    "": 1,
    "k": 1000,
    "M": 1000**2,
    "G": 1000**3,
    "T": 1000**4,
    "Ki": 1024,
    "Mi": 1024**2,
    "Gi": 1024**3,
    "Ti": 1024**4,
}
WORKLOAD_KINDS = {"Deployment", "StatefulSet", "DaemonSet", "ReplicaSet", "Job", "CronJob", "Pod"}
# Kubernetes generates name suffixes from this alphabet (no vowels, no 0/1/3).
_SAFE = "[bcdfghjklmnpqrstvwxz2456789]"
POD_HASH_RE = re.compile(rf"^(?P<base>.+?)-(?P<rs>{_SAFE}{{6,10}})-(?P<pod>{_SAFE}{{5}})$")
STS_RE = re.compile(r"^(?P<base>.+)-(?P<ord>\d+)$")
DS_RE = re.compile(rf"^(?P<base>.+)-(?P<pod>{_SAFE}{{5}})$")


def parse_cpu(value) -> float:
    """Return cores."""
    if value is None or value == "":
        raise ValueError("empty cpu quantity")
    s = str(value).strip()
    if s.endswith("n"):
        return float(s[:-1]) / 1e9
    if s.endswith("u"):
        return float(s[:-1]) / 1e6
    if s.endswith("m"):
        return float(s[:-1]) / 1000
    return float(s)


def parse_mem(value) -> float:
    """Return bytes."""
    if value is None or value == "":
        raise ValueError("empty memory quantity")
    s = str(value).strip()
    m = re.match(r"^([0-9.]+(?:[eE][0-9]+)?)([KMGT]i?|k|m)?$", s)
    if not m:
        raise ValueError(f"bad memory quantity {value!r}")
    num, unit = float(m.group(1)), m.group(2) or ""
    if unit == "m":
        return num / 1000
    return num * MEM_UNITS[unit]


def fmt_cpu(cores: float) -> str:
    milli = max(10, int(math.ceil(round(cores * 1000, 6) / 10.0)) * 10)
    return f"{milli // 1000}" if milli % 1000 == 0 else f"{milli}m"


def fmt_mem(nbytes: float) -> str:
    mi = max(16, int(math.ceil(round(nbytes / 1024**2, 6) / 16.0)) * 16)
    return f"{mi // 1024}Gi" if mi % 1024 == 0 else f"{mi}Mi"


def percentile(values, pct: float) -> float:
    vals = sorted(values)
    if not vals:
        return 0.0
    k = (len(vals) - 1) * pct
    lo, hi = math.floor(k), math.ceil(k)
    return vals[lo] if lo == hi else vals[lo] + (vals[hi] - vals[lo]) * (k - lo)


def workload_of(pod: str, known=()) -> str:
    """Map a pod name to its workload: a known workload name prefix wins, else name patterns."""
    matches = [k for k in known if pod.startswith(k + "-")]
    if matches:
        return max(matches, key=len)
    for rx in (POD_HASH_RE, STS_RE, DS_RE):
        m = rx.match(pod)
        if m:
            return m.group("base")
    return pod


def parse_usage(text: str, default_ns: str = "default") -> list:
    """Parse kubectl top pod --containers output(s) or CSV into samples."""
    samples = []
    first = next((ln for ln in text.splitlines() if ln.strip()), "")
    if "," in first and "cpu" in first.lower():
        for row in csv.DictReader(io.StringIO(text)):
            row = {k.strip().lower(): (v or "").strip() for k, v in row.items() if k}
            samples.append(
                {
                    "namespace": row.get("namespace") or default_ns,
                    "pod": row["pod"],
                    "container": row["container"],
                    "cpu": parse_cpu(row["cpu"]),
                    "memory": parse_mem(row["memory"]),
                }
            )
        return samples
    for line in text.splitlines():
        parts = line.split()
        if not parts or parts[0] in ("POD", "NAMESPACE") or parts[-1].startswith("MEMORY"):
            continue
        if len(parts) == 4:
            ns, (pod, container, cpu, mem) = default_ns, parts
        elif len(parts) == 5:
            ns, pod, container, cpu, mem = parts
        else:
            continue
        try:
            samples.append(
                {"namespace": ns, "pod": pod, "container": container, "cpu": parse_cpu(cpu), "memory": parse_mem(mem)}
            )
        except ValueError:
            continue
    return samples


def pod_spec_of(obj: dict):
    kind = obj.get("kind")
    spec = obj.get("spec") or {}
    if kind == "Pod":
        return spec
    if kind == "CronJob":
        return (((spec.get("jobTemplate") or {}).get("spec") or {}).get("template") or {}).get("spec")
    return (spec.get("template") or {}).get("spec")


def current_resources(objects) -> dict:
    """(namespace, workload, container) -> {'kind', 'replicas', 'requests', 'limits'}."""
    out = {}
    for _source, obj in objects:
        if obj.get("kind") not in WORKLOAD_KINDS:
            continue
        pod = pod_spec_of(obj) or {}
        meta = obj.get("metadata") or {}
        ns = meta.get("namespace") or "default"
        for c in pod.get("containers") or []:
            res = c.get("resources") or {}
            out[(ns, meta.get("name"), c.get("name"))] = {
                "kind": obj.get("kind"),
                "replicas": (obj.get("spec") or {}).get("replicas", 1),
                "requests": dict(res.get("requests") or {}),
                "limits": dict(res.get("limits") or {}),
            }
    return out


def qos_class(containers) -> str:
    """containers: list of (requests, limits) dicts."""
    any_set = False
    guaranteed = True
    for req, lim in containers:
        for r in ("cpu", "memory"):
            rq, lm = req.get(r), lim.get(r)
            if rq or lm:
                any_set = True
            if not lm or (rq and _norm(r, rq) != _norm(r, lm)):
                guaranteed = False
    if not any_set:
        return "BestEffort"
    return "Guaranteed" if guaranteed else "Burstable"


def _norm(resource: str, value) -> float:
    return parse_cpu(value) if resource == "cpu" else parse_mem(value)


def recommend(samples, current, headroom=0.2, cpu_pct=0.95, mem_limit_ratio=1.0, cpu_limit="none", min_samples=10):
    groups = {}
    known = {}
    for ns, wl, _c in current:
        known.setdefault(ns, set()).add(wl)
    for s in samples:
        key = (s["namespace"], workload_of(s["pod"], known.get(s["namespace"], ())), s["container"])
        g = groups.setdefault(key, {"cpu": [], "memory": [], "pods": set()})
        g["cpu"].append(s["cpu"])
        g["memory"].append(s["memory"])
        g["pods"].add(s["pod"])
    rows = []
    for key in sorted(set(groups) | set(current)):
        ns, wl, cname = key
        cur = current.get(key, {"requests": {}, "limits": {}, "kind": None})
        g = groups.get(key)
        row = {
            "namespace": ns,
            "workload": wl,
            "container": cname,
            "kind": cur.get("kind"),
            "current": {"requests": cur["requests"], "limits": cur["limits"]},
            "flags": [],
        }
        req, lim = cur["requests"], cur["limits"]
        if not req.get("cpu") and not lim.get("cpu"):
            row["flags"].append("missing-cpu-request")
        if not req.get("memory") and not lim.get("memory"):
            row["flags"].append("missing-memory-request")
        if not lim.get("memory"):
            row["flags"].append("missing-memory-limit")
        try:
            if req.get("cpu") and lim.get("cpu") and parse_cpu(lim["cpu"]) / parse_cpu(req["cpu"]) > 4:
                row["flags"].append("cpu-limit-ratio-high")
        except (ValueError, ZeroDivisionError):
            pass
        if g:
            n = len(g["cpu"])
            cpu_p = percentile(g["cpu"], cpu_pct)
            cpu_max = max(g["cpu"])
            mem_max = max(g["memory"])
            rec_cpu = cpu_p * (1 + headroom)
            rec_mem = mem_max * (1 + headroom)
            recommended = {"requests": {"cpu": fmt_cpu(rec_cpu), "memory": fmt_mem(rec_mem)}, "limits": {}}
            recommended["limits"]["memory"] = fmt_mem(parse_mem(recommended["requests"]["memory"]) * mem_limit_ratio)
            if cpu_limit != "none":
                recommended["limits"]["cpu"] = fmt_cpu(parse_cpu(recommended["requests"]["cpu"]) * float(cpu_limit))
            row["usage"] = {
                "samples": n,
                "pods": len(g["pods"]),
                f"cpu_p{int(cpu_pct * 100)}": fmt_cpu(cpu_p),
                "cpu_max": fmt_cpu(cpu_max),
                "memory_max": fmt_mem(mem_max),
            }
            row["recommended"] = recommended
            if n < min_samples:
                row["flags"].append("few-samples")
            try:
                if req.get("cpu") and cpu_p > parse_cpu(req["cpu"]):
                    row["flags"].append("cpu-under-provisioned")
                if req.get("memory") and mem_max > parse_mem(req["memory"]):
                    row["flags"].append("memory-under-provisioned")
                if lim.get("memory") and mem_max > 0.9 * parse_mem(lim["memory"]):
                    row["flags"].append("oom-risk")
                if req.get("cpu") and parse_cpu(req["cpu"]) > 2 * max(rec_cpu, 0.01) and parse_cpu(req["cpu"]) >= 0.1:
                    row["flags"].append("cpu-over-provisioned")
                if (
                    req.get("memory")
                    and parse_mem(req["memory"]) > 2 * rec_mem
                    and parse_mem(req["memory"]) >= 64 * 1024**2
                ):
                    row["flags"].append("memory-over-provisioned")
            except ValueError:
                row["flags"].append("unparseable-quantity")
        elif samples:
            row["flags"].append("no-usage-samples")
        rows.append(row)
    return rows


RISK_FLAGS = {
    "cpu-under-provisioned",
    "memory-under-provisioned",
    "oom-risk",
    "missing-cpu-request",
    "missing-memory-request",
}
WASTE_FLAGS = {"cpu-over-provisioned", "memory-over-provisioned"}


def patch_yaml(row) -> str:
    rec = row["recommended"]
    lines = [f"# {row['namespace']}/{row['workload']} container {row['container']}", "resources:", "  requests:"]
    lines += [f"    {k}: {v}" for k, v in rec["requests"].items()]
    if rec["limits"]:
        lines.append("  limits:")
        lines += [f"    {k}: {v}" for k, v in rec["limits"].items()]
    return "\n".join(lines)


def render(rows, qos) -> str:
    out = []
    for r in rows:
        cur = r["current"]
        cur_s = (
            f"req cpu={cur['requests'].get('cpu', '-')} mem={cur['requests'].get('memory', '-')}"
            f" / lim cpu={cur['limits'].get('cpu', '-')} mem={cur['limits'].get('memory', '-')}"
        )
        out.append(f"{r['namespace']}/{r['workload']} [{r['container']}]")
        out.append(f"  current:     {cur_s}")
        if "usage" in r:
            u = r["usage"]
            pkey = next(k for k in u if k.startswith("cpu_p"))
            out.append(
                f"  observed:    cpu {pkey[4:]}={u[pkey]} max={u['cpu_max']}, memory max={u['memory_max']}"
                f" ({u['samples']} samples, {u['pods']} pods)"
            )
            rec = r["recommended"]
            lim = ", ".join(f"{k}={v}" for k, v in rec["limits"].items()) or "none"
            out.append(f"  recommended: req cpu={rec['requests']['cpu']} mem={rec['requests']['memory']} / lim {lim}")
        if r["flags"]:
            out.append(f"  flags:       {', '.join(r['flags'])}")
        out.append("")
    if qos:
        out.append("QoS classes (current):")
        out.extend(f"  {k}: {v}" for k, v in sorted(qos.items()))
        out.append("")
    patches = [patch_yaml(r) for r in rows if "recommended" in r]
    if patches:
        out.append("Suggested patches (review before applying):")
        out.append("")
        out.append("\n\n".join(patches))
    return "\n".join(out).rstrip() + "\n"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Recommend Kubernetes requests/limits from kubectl top samples (offline).")
    p.add_argument("paths", nargs="*", help="manifests (files/dirs) or '-' with current resources")
    p.add_argument("--usage", help="saved `kubectl top pod --containers` output(s) or CSV")
    p.add_argument("--namespace", default="default", help="namespace for usage lines without one (default: default)")
    p.add_argument("--headroom", type=float, default=0.2, help="fraction added to observed usage (default 0.2)")
    p.add_argument("--cpu-percentile", type=float, default=0.95, help="CPU percentile for requests (default 0.95)")
    p.add_argument("--mem-limit-ratio", type=float, default=1.0, help="memory limit = request x ratio (default 1.0)")
    p.add_argument("--cpu-limit", default="none", help="'none' (default) or a ratio of the CPU request, e.g. 2")
    p.add_argument("--min-samples", type=int, default=10, help="flag containers with fewer samples")
    p.add_argument("--check", action="store_true", help="manifests only: QoS and missing values, no usage needed")
    p.add_argument("--strict", action="store_true", help="also exit 1 on over-provisioned requests")
    p.add_argument("--json", action="store_true", help="print JSON")
    args = p.parse_args(argv)
    if args.cpu_limit != "none":
        try:
            float(args.cpu_limit)
        except ValueError:
            p.error("--cpu-limit must be 'none' or a number")
    if not args.usage and not args.check:
        p.error("give --usage FILE, or --check to review manifests only")
    if not 0 < args.cpu_percentile <= 1:
        p.error("--cpu-percentile must be in (0, 1]")

    objects, errors = load_k8s_objects(args.paths) if args.paths else ([], [])
    for e in errors:
        print(f"error: {e}", file=sys.stderr)
    if errors:
        return 2
    current = current_resources(objects)
    samples = []
    if args.usage and not args.check:
        try:
            text = Path(args.usage).read_text(encoding="utf-8")
            samples = parse_usage(text, args.namespace)
        except (OSError, KeyError, ValueError) as exc:
            print(f"error: cannot read usage: {exc}", file=sys.stderr)
            return 2
        if not samples:
            print("error: no usage samples found (expected kubectl top pod --containers output)", file=sys.stderr)
            return 2
    rows = recommend(
        samples, current, args.headroom, args.cpu_percentile, args.mem_limit_ratio, args.cpu_limit, args.min_samples
    )
    qos = {}
    for _source, obj in objects:
        if obj.get("kind") in WORKLOAD_KINDS:
            pod = pod_spec_of(obj) or {}
            meta = obj.get("metadata") or {}
            cs = [
                ((c.get("resources") or {}).get("requests") or {}, (c.get("resources") or {}).get("limits") or {})
                for c in pod.get("containers") or []
            ]
            try:
                qos[f"{meta.get('namespace') or 'default'}/{meta.get('name')}"] = qos_class(cs)
            except ValueError:
                qos[f"{meta.get('namespace') or 'default'}/{meta.get('name')}"] = "unknown"
    if args.json:
        print(json.dumps({"containers": rows, "qos": qos}, indent=2))
    else:
        sys.stdout.write(render(rows, qos))
    risky = RISK_FLAGS | (WASTE_FLAGS if args.strict else set())
    return 1 if any(set(r["flags"]) & risky for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
