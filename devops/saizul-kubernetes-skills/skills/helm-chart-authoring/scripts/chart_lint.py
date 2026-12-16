#!/usr/bin/env python3
"""Offline authoring checks for a Helm chart directory (complements `helm lint`).

Checks Chart.yaml (apiVersion v2, SemVer version, quoted appVersion, dependencies and
Chart.lock), values.yaml (parses, no default secrets), values.schema.json (valid JSON),
templates (.Values references missing from values.yaml, unused top-level values,
hard-coded namespaces and images, toYaml without nindent, removed apiVersions, lookup),
and _helpers.tpl (fullname truncated to 63 chars, standard labels). Secret values are
never printed. Does not run helm or contact a cluster.

Examples:
  chart_lint.py charts/web
  chart_lint.py charts/web --json --fail-on medium

Exit codes: 0 = no findings at or above --fail-on, 1 = findings, 2 = input error.
"""

from __future__ import annotations

import argparse
import json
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

SEVERITIES = ["info", "low", "medium", "high", "critical"]
SEMVER_RE = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$")
CHART_NAME_RE = re.compile(r"^[a-z0-9]([a-z0-9-]*[a-z0-9])?$")
VALUES_REF_RE = re.compile(r"\.Values((?:\.[A-Za-z_][A-Za-z0-9_]*)+)")
SECRET_KEY_RE = re.compile(r"(passw(or)?d|secret|token|api_?key|private_?key|credential)", re.I)
# Keys that name a Secret or a key inside one, not a secret value.
REFERENCE_SUFFIXES = (
    "secretname",
    "secretref",
    "keyref",
    "secretkey",
    "passwordkey",
    "tokenkey",
    "name",
    "file",
    "path",
)
REMOVED_APIS = {
    "extensions/v1beta1": "apps/v1 / networking.k8s.io/v1",
    "apps/v1beta1": "apps/v1",
    "apps/v1beta2": "apps/v1",
    "networking.k8s.io/v1beta1": "networking.k8s.io/v1",
    "batch/v1beta1": "batch/v1",
    "policy/v1beta1": "policy/v1",
    "autoscaling/v2beta1": "autoscaling/v2",
    "autoscaling/v2beta2": "autoscaling/v2",
    "rbac.authorization.k8s.io/v1beta1": "rbac.authorization.k8s.io/v1",
}
WORKLOAD_RE = re.compile(r"^kind:\s*(Deployment|StatefulSet|DaemonSet|Job|CronJob)\s*$", re.M)


def finding(rule, severity, file, message, fix, line=None):
    return {"rule": rule, "severity": severity, "file": file, "line": line, "message": message, "fix": fix}


def flatten_keys(values, prefix=""):
    """Yield dotted paths for every key in nested dicts."""
    if isinstance(values, dict):
        for k, v in values.items():
            path = f"{prefix}.{k}" if prefix else str(k)
            yield path, v
            yield from flatten_keys(v, path)


def lookup(values, dotted: str):
    """Return (found, value) following a dotted path; stops at non-dict leaves."""
    cur = values
    for part in dotted.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        elif isinstance(cur, dict):
            return False, None
        else:
            return True, cur  # path goes below a scalar/list; helm templates may index lists
    return True, cur


def check_chart(chart: Path) -> tuple:
    out = []
    rel = lambda p: str(p.relative_to(chart))  # noqa: E731
    chart_yaml = chart / "Chart.yaml"
    if not chart_yaml.is_file():
        return [], [f"{chart}: no Chart.yaml (not a Helm chart directory)"]
    chart_text = chart_yaml.read_text(encoding="utf-8")

    def raw(key):
        m = re.search(rf"^{key}:\s*([^#\n]*?)\s*(#.*)?$", chart_text, re.M)
        return m.group(1).strip("\"'") if m else None

    try:
        docs = parse_yaml_documents(chart_text)
        meta = docs[0] if docs and isinstance(docs[0], dict) else {}
    except YamlError as exc:
        return [], [f"Chart.yaml: {exc}"]

    api = meta.get("apiVersion")
    if api != "v2":
        out.append(
            finding(
                "chart-api-version",
                "medium",
                "Chart.yaml",
                f"apiVersion is {api!r}; Helm 3 charts use v2",
                "apiVersion: v2 (move requirements.yaml into Chart.yaml dependencies)",
            )
        )
    name = meta.get("name")
    if not name:
        out.append(finding("chart-name", "high", "Chart.yaml", "name is missing", "name: <chart-name>"))
    else:
        if not CHART_NAME_RE.match(str(name)):
            out.append(
                finding(
                    "chart-name",
                    "medium",
                    "Chart.yaml",
                    f"name {name!r} should be lowercase letters, digits and dashes",
                    "rename the chart (and its folder)",
                )
            )
        if str(name) != chart.resolve().name:
            out.append(
                finding(
                    "chart-dir-name",
                    "low",
                    "Chart.yaml",
                    f"chart name {name!r} differs from folder {chart.resolve().name!r}",
                    "keep the folder named after the chart (helm package uses the name)",
                )
            )
    version = meta.get("version")
    if version is not None and not isinstance(version, str):
        version = raw("version")
    if version is None or not SEMVER_RE.match(str(version)):
        out.append(
            finding(
                "chart-version",
                "high",
                "Chart.yaml",
                f"version {version!r} is not SemVer 2 (MAJOR.MINOR.PATCH)",
                'version: "0.1.0" and bump it on every chart change',
            )
        )
    app_version = meta.get("appVersion")
    if app_version is None:
        out.append(
            finding(
                "app-version-missing",
                "low",
                "Chart.yaml",
                "appVersion is missing",
                'appVersion: "1.4.2" (used as the default image tag)',
            )
        )
    elif not isinstance(app_version, str):
        out.append(
            finding(
                "app-version-unquoted",
                "medium",
                "Chart.yaml",
                f"appVersion {raw('appVersion')} is unquoted and parses as a number (1.10 becomes 1.1)",
                f'quote it: appVersion: "{raw("appVersion")}"',
            )
        )
    if not meta.get("description"):
        out.append(
            finding("chart-description", "low", "Chart.yaml", "description is missing", "add a one-line description")
        )
    if meta.get("type") not in (None, "application", "library"):
        out.append(
            finding(
                "chart-type", "medium", "Chart.yaml", f"type {meta.get('type')!r} is invalid", "application or library"
            )
        )
    deps = meta.get("dependencies") or []
    if deps and not (chart / "Chart.lock").is_file():
        out.append(
            finding(
                "chart-lock-missing",
                "medium",
                "Chart.yaml",
                f"{len(deps)} dependencies but no Chart.lock",
                "run `helm dependency update` and commit Chart.lock",
            )
        )
    for dep in deps:
        if isinstance(dep, dict) and str(dep.get("version", "")).strip() in ("", "*", "x", ">=0.0.0"):
            out.append(
                finding(
                    "dependency-unpinned",
                    "medium",
                    "Chart.yaml",
                    f"dependency {dep.get('name')} has no version constraint",
                    'pin a range such as version: "~12.5.0"',
                )
            )

    values = {}
    values_file = chart / "values.yaml"
    if not values_file.is_file():
        out.append(
            finding("values-missing", "medium", "values.yaml", "no values.yaml", "add values.yaml with defaults")
        )
    else:
        try:
            vdocs = parse_yaml_documents(values_file.read_text(encoding="utf-8"))
            values = vdocs[0] if vdocs and isinstance(vdocs[0], dict) else {}
        except YamlError as exc:
            out.append(
                finding(
                    "values-unparsed",
                    "info",
                    "values.yaml",
                    f"not checked (mini YAML parser: {exc})",
                    "run `helm lint` for a full parse",
                )
            )
            values = None
        for path, v in flatten_keys(values or {}):
            leaf = path.rsplit(".", 1)[-1]
            if SECRET_KEY_RE.search(leaf) and isinstance(v, (str, int)) and str(v).strip() not in ("", "changeme"):
                low = leaf.lower()
                if low.startswith("existing") or low.endswith(REFERENCE_SUFFIXES):
                    continue
                out.append(
                    finding(
                        "values-default-secret",
                        "high",
                        "values.yaml",
                        f"{path} has a non-empty default (value not shown)",
                        "default to empty and require it or reference an existing Secret (existingSecret)",
                    )
                )
    schema = chart / "values.schema.json"
    if schema.is_file():
        try:
            json.loads(schema.read_text(encoding="utf-8"))
        except ValueError as exc:
            out.append(
                finding("schema-invalid", "high", "values.schema.json", f"invalid JSON: {exc}", "fix the schema")
            )
    else:
        out.append(
            finding(
                "schema-missing",
                "info",
                "values.schema.json",
                "no values.schema.json",
                "add a JSON schema so `helm install` rejects typos and wrong types",
            )
        )

    templates = chart / "templates"
    if not templates.is_dir():
        if meta.get("type") != "library":
            out.append(finding("templates-missing", "high", "templates/", "no templates/ folder", "add templates"))
        return out, []
    helpers = templates / "_helpers.tpl"
    tpl_files = sorted(p for p in templates.rglob("*") if p.is_file() and p.suffix in (".yaml", ".yml", ".tpl", ".txt"))
    all_text = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in tpl_files)
    if not helpers.is_file():
        out.append(
            finding(
                "helpers-missing",
                "low",
                "templates/_helpers.tpl",
                "no _helpers.tpl",
                "define <chart>.fullname, <chart>.labels and <chart>.selectorLabels helpers",
            )
        )
    else:
        h = helpers.read_text(encoding="utf-8", errors="replace")
        if "fullname" in h and "trunc 63" not in h:
            out.append(
                finding(
                    "fullname-not-truncated",
                    "low",
                    "templates/_helpers.tpl",
                    "fullname helper does not truncate to 63 characters",
                    '| trunc 63 | trimSuffix "-" (names are DNS labels)',
                )
            )
    if meta.get("type") != "library" and not (templates / "NOTES.txt").is_file():
        out.append(
            finding("notes-missing", "info", "templates/NOTES.txt", "no NOTES.txt", "print how to reach the release")
        )

    whole_values = re.search(r"(toYaml|toJson|include \S+)\s+\.Values\s*(\||\)|}})", all_text) is not None
    referenced = set()
    for p in tpl_files:
        text = p.read_text(encoding="utf-8", errors="replace")
        is_helper = p.name.startswith("_")
        for n, line in enumerate(text.splitlines(), 1):
            for m in VALUES_REF_RE.finditer(line):
                dotted = m.group(1)[1:]
                referenced.add(dotted.split(".")[0])
                if values is None:
                    continue
                found, _ = lookup(values, dotted)
                guarded = "default" in line or "if " in line or "with " in line or "required" in line
                if not found and not guarded:
                    out.append(
                        finding(
                            "values-undefined",
                            "medium",
                            rel(p),
                            f".Values.{dotted} is not defined in values.yaml",
                            "add a default to values.yaml (document it) or use `default`/`required`",
                            n,
                        )
                    )
            stripped = line.strip()
            if is_helper:
                continue
            m = re.match(r"^namespace:\s*(\S.*)$", stripped)
            if m and "{{" not in m.group(1):
                out.append(
                    finding(
                        "hardcoded-namespace",
                        "medium",
                        rel(p),
                        f"namespace hard-coded to {m.group(1)}",
                        "namespace: {{ .Release.Namespace }} (or omit it)",
                        n,
                    )
                )
            m = re.match(r"^-?\s*image:\s*(\S.*)$", stripped)
            if m and "{{" not in m.group(1):
                out.append(
                    finding(
                        "hardcoded-image",
                        "medium",
                        rel(p),
                        f"image hard-coded: {m.group(1)}",
                        'image: "{{ .Values.image.repository }}:{{ .Values.image.tag | default .Chart.AppVersion }}"',
                        n,
                    )
                )
            if "toYaml" in line and "indent" not in line:
                out.append(
                    finding(
                        "toyaml-without-indent",
                        "medium",
                        rel(p),
                        "toYaml without nindent/indent produces broken YAML for nested values",
                        "{{- toYaml .Values.resources | nindent 12 }}",
                        n,
                    )
                )
            if re.search(r"\blookup\s+\"", line):
                out.append(
                    finding(
                        "lookup-used",
                        "info",
                        rel(p),
                        "lookup returns empty during helm template / --dry-run",
                        "make the template work when lookup returns nothing",
                        n,
                    )
                )
            m = re.match(r"^apiVersion:\s*(\S+)\s*$", stripped)
            if m and m.group(1) in REMOVED_APIS:
                out.append(
                    finding(
                        "deprecated-api",
                        "high",
                        rel(p),
                        f"apiVersion {m.group(1)} is removed in current Kubernetes",
                        f"use {REMOVED_APIS[m.group(1)]} (gate on .Capabilities.APIVersions.Has if you must support old clusters)",
                        n,
                    )
                )
        if not is_helper and WORKLOAD_RE.search(text):
            if "app.kubernetes.io/name" not in text and not re.search(r"include \"[^\"]*labels\"", text):
                out.append(
                    finding(
                        "labels-missing",
                        "low",
                        rel(p),
                        "workload template sets no app.kubernetes.io labels or labels helper",
                        '{{- include "<chart>.labels" . | nindent 4 }}',
                    )
                )
            if "resources" not in text:
                out.append(
                    finding(
                        "resources-not-configurable",
                        "medium",
                        rel(p),
                        "workload template has no resources block",
                        "resources: {{- toYaml .Values.resources | nindent 12 }}",
                    )
                )
    if values and not whole_values:
        for key in sorted(values):
            if key not in referenced and key not in ("global", "nameOverride", "fullnameOverride"):
                if not any(isinstance(d, dict) and d.get("name") == key for d in deps):
                    out.append(
                        finding(
                            "values-unused",
                            "info",
                            "values.yaml",
                            f"top-level value {key!r} is never referenced in templates",
                            "remove it or wire it into a template",
                        )
                    )
    return out, []


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Offline authoring checks for a Helm chart directory.")
    p.add_argument("chart", help="path to the chart directory (contains Chart.yaml)")
    p.add_argument("--json", action="store_true", help="print JSON")
    p.add_argument("--fail-on", default="high", choices=SEVERITIES, help="exit 1 at or above (default high)")
    p.add_argument("--min-severity", default="info", choices=SEVERITIES)
    p.add_argument("--ignore", action="append", default=[], metavar="RULE", help="skip a rule (repeatable)")
    args = p.parse_args(argv)
    chart = Path(args.chart)
    if not chart.is_dir():
        print(f"error: {chart} is not a directory", file=sys.stderr)
        return 2
    findings, errors = check_chart(chart)
    if errors:
        for e in errors:
            print(f"error: {e}", file=sys.stderr)
        return 2
    floor = SEVERITIES.index(args.min_severity)
    findings = [f for f in findings if f["rule"] not in args.ignore and SEVERITIES.index(f["severity"]) >= floor]
    findings.sort(key=lambda f: (-SEVERITIES.index(f["severity"]), f["file"], f["line"] or 0))
    if args.json:
        print(json.dumps({"chart": str(chart), "findings": findings}, indent=2))
    else:
        print(f"Chart lint: {chart} - {len(findings)} finding(s)")
        for f in findings:
            loc = f["file"] + (f":{f['line']}" if f["line"] else "")
            print(f"{f['severity'].upper():8} {f['rule']:26} {loc}")
            print(f"         {f['message']}")
            print(f"         fix: {f['fix']}")
    threshold = SEVERITIES.index(args.fail_on)
    return 1 if any(SEVERITIES.index(f["severity"]) >= threshold for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
