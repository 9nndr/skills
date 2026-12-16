#!/usr/bin/env python3
"""Lint Kubernetes manifests for security and reliability problems, offline.

Reads YAML manifests (files, directories, '-' for stdin) or JSON from
`kubectl get ... -o json`. Never contacts a cluster. Secret values are never printed.

Examples:
  lint_manifests.py k8s/
  helm template ./chart | lint_manifests.py - --fail-on medium
  kubectl get deploy,sts,ds -A -o json | lint_manifests.py - --json
  lint_manifests.py deploy.yaml --ignore readonly-rootfs --min-severity medium

Per-object opt-out: annotate the object with
  kubernetes-skills/ignore: "rule-a,rule-b"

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
IGNORE_ANNOTATION = "kubernetes-skills/ignore"

RULES = {
    "privileged": ("critical", "privileged: true gives the container full access to the node"),
    "host-namespace": ("high", "hostNetwork/hostPID/hostIPC shares the node's namespaces"),
    "host-path": ("high", "hostPath volume mounts a node directory into the pod"),
    "host-path-sensitive": ("critical", "hostPath mounts a sensitive node path (/, /etc, runtime socket, kubelet)"),
    "host-port": ("medium", "hostPort binds a port on the node and limits scheduling"),
    "dangerous-capability": ("critical", "capabilities.add includes a capability that allows node takeover"),
    "added-capability": ("medium", "capabilities.add includes a capability most apps do not need"),
    "capabilities-not-dropped": ("medium", "capabilities.drop does not include ALL"),
    "privilege-escalation": ("medium", "allowPrivilegeEscalation is not set to false"),
    "run-as-root": ("high", "runAsUser is 0 (root)"),
    "run-as-non-root-missing": ("medium", "runAsNonRoot is not true at pod or container level"),
    "readonly-rootfs": ("low", "readOnlyRootFilesystem is not true"),
    "seccomp-missing": ("medium", "no seccompProfile (RuntimeDefault or Localhost) at pod or container level"),
    "seccomp-unconfined": ("high", "seccompProfile type Unconfined disables syscall filtering"),
    "image-mutable-tag": ("medium", "image uses :latest or no tag (not reproducible, rollbacks do not revert it)"),
    "image-pull-policy-never": ("low", "imagePullPolicy Never only works if the image is pre-loaded on every node"),
    "requests-missing": ("medium", "no cpu/memory requests (BestEffort QoS, evicted first, scheduler is blind)"),
    "memory-limit-missing": ("medium", "no memory limit (one leak can starve the node)"),
    "readiness-probe-missing": ("medium", "no readinessProbe (traffic and rollouts reach pods that are not ready)"),
    "liveness-probe-missing": ("low", "no livenessProbe (a hung process is never restarted)"),
    "env-secret-literal": ("high", "secret-looking env var has a literal value in the manifest"),
    "sa-token-automount": ("low", "service account token is mounted but most apps never call the API"),
    "default-service-account": ("low", "pod runs as the namespace's default service account"),
    "secret-in-manifest": ("high", "Secret object with data in the manifest (committed secret)"),
    "service-exposed": ("low", "Service of type LoadBalancer/NodePort is reachable from outside the cluster"),
    "deprecated-api": ("high", "apiVersion was removed from Kubernetes"),
    "recommended-labels": ("info", "missing app.kubernetes.io/name label"),
    "namespace-default": ("low", "object is placed in the default namespace"),
}

DANGEROUS_CAPS = {"ALL", "SYS_ADMIN", "SYS_MODULE", "SYS_PTRACE", "SYS_RAWIO", "SYS_BOOT", "DAC_READ_SEARCH", "BPF"}
SENSITIVE_HOST_PATHS = (
    "/",
    "/etc",
    "/root",
    "/proc",
    "/sys",
    "/boot",
    "/dev",
    "/var/run",
    "/run",
    "/var/run/docker.sock",
    "/run/containerd",
    "/var/run/containerd",
    "/var/run/crio",
    "/var/lib/kubelet",
    "/var/lib/docker",
    "/var/lib/containerd",
    "/var/log",
    "/home",
)
SENSITIVE_PREFIXES = ("/etc/", "/root/", "/proc/", "/sys/", "/boot/", "/var/lib/kubelet/", "/var/run/secrets")
SECRET_NAME_RE = re.compile(r"(PASSW(OR)?D|SECRET|TOKEN|API_?KEY|PRIVATE_?KEY|CREDENTIAL|ACCESS_?KEY|AUTH)", re.I)
WORKLOAD_KINDS = {"Deployment", "StatefulSet", "DaemonSet", "ReplicaSet", "ReplicationController", "Job", "CronJob"}
# apiVersion -> (kind or None for every kind, removed in, replacement)
REMOVED_APIS = {
    ("extensions/v1beta1", "Ingress"): ("1.22", "networking.k8s.io/v1"),
    ("extensions/v1beta1", "NetworkPolicy"): ("1.16", "networking.k8s.io/v1"),
    ("extensions/v1beta1", None): ("1.16", "apps/v1"),
    ("apps/v1beta1", None): ("1.16", "apps/v1"),
    ("apps/v1beta2", None): ("1.16", "apps/v1"),
    ("networking.k8s.io/v1beta1", None): ("1.22", "networking.k8s.io/v1"),
    ("batch/v1beta1", "CronJob"): ("1.25", "batch/v1"),
    ("policy/v1beta1", "PodDisruptionBudget"): ("1.25", "policy/v1"),
    ("policy/v1beta1", "PodSecurityPolicy"): ("1.25", "Pod Security Admission"),
    ("autoscaling/v2beta1", None): ("1.25", "autoscaling/v2"),
    ("autoscaling/v2beta2", None): ("1.26", "autoscaling/v2"),
    ("rbac.authorization.k8s.io/v1beta1", None): ("1.22", "rbac.authorization.k8s.io/v1"),
    ("admissionregistration.k8s.io/v1beta1", None): ("1.22", "admissionregistration.k8s.io/v1"),
    ("apiextensions.k8s.io/v1beta1", None): ("1.22", "apiextensions.k8s.io/v1"),
    ("storage.k8s.io/v1beta1", "CSIStorageCapacity"): ("1.27", "storage.k8s.io/v1"),
    ("flowcontrol.apiserver.k8s.io/v1beta2", None): ("1.29", "flowcontrol.apiserver.k8s.io/v1"),
    ("discovery.k8s.io/v1beta1", None): ("1.25", "discovery.k8s.io/v1"),
    ("events.k8s.io/v1beta1", None): ("1.25", "events.k8s.io/v1"),
}

FIXES = {
    "privileged": "remove privileged; add only the specific capability or device the app needs",
    "host-namespace": "remove hostNetwork/hostPID/hostIPC; use a Service or NodePort for reachability",
    "host-path": "use a PVC, emptyDir, configMap or CSI volume; if unavoidable mount readOnly and type: Directory",
    "host-path-sensitive": "remove the mount; for runtime APIs use a dedicated agent with a narrow API",
    "host-port": "remove hostPort and expose the port through a Service",
    "dangerous-capability": "remove from capabilities.add; drop ALL and add back only what is proven necessary",
    "added-capability": "check the app really needs it (NET_BIND_SERVICE is only needed for ports < 1024)",
    "capabilities-not-dropped": "securityContext.capabilities.drop: [ALL]",
    "privilege-escalation": "securityContext.allowPrivilegeEscalation: false",
    "run-as-root": "runAsUser: 10001 (an image-supported non-root uid) and runAsNonRoot: true",
    "run-as-non-root-missing": "pod securityContext.runAsNonRoot: true (plus runAsUser if the image has no numeric USER)",
    "readonly-rootfs": "readOnlyRootFilesystem: true and emptyDir mounts for /tmp and cache paths",
    "seccomp-missing": "pod securityContext.seccompProfile.type: RuntimeDefault",
    "seccomp-unconfined": "seccompProfile.type: RuntimeDefault (or a Localhost profile)",
    "image-mutable-tag": "pin a version tag, ideally with a digest: repo/app:1.4.2@sha256:...",
    "image-pull-policy-never": "use IfNotPresent with a pinned tag",
    "requests-missing": "set resources.requests.cpu and memory from observed usage (see resource-sizing)",
    "memory-limit-missing": "set resources.limits.memory (often equal to the memory request)",
    "readiness-probe-missing": "add a readinessProbe on the serving port or health endpoint",
    "liveness-probe-missing": "add a livenessProbe that checks the process only (not dependencies)",
    "env-secret-literal": "move the value to a Secret and use valueFrom.secretKeyRef; rotate the exposed value",
    "sa-token-automount": "automountServiceAccountToken: false unless the pod calls the Kubernetes API",
    "default-service-account": "create a dedicated ServiceAccount and set serviceAccountName",
    "secret-in-manifest": "use Sealed Secrets, External Secrets or SOPS; rotate values that were committed",
    "service-exposed": "use ClusterIP behind an Ingress/Gateway, or restrict loadBalancerSourceRanges",
    "deprecated-api": "migrate to the replacement apiVersion (kubectl convert or edit by hand)",
    "recommended-labels": "add app.kubernetes.io/name (and instance, version, component, part-of)",
    "namespace-default": "deploy into a dedicated namespace",
}


def pod_spec_of(obj: dict):
    kind = obj.get("kind")
    spec = obj.get("spec") or {}
    if kind == "Pod":
        return spec
    if kind == "CronJob":
        return (((spec.get("jobTemplate") or {}).get("spec") or {}).get("template") or {}).get("spec")
    if kind in WORKLOAD_KINDS or kind == "PodTemplate":
        if kind == "PodTemplate":
            return (obj.get("template") or {}).get("spec")
        return (spec.get("template") or {}).get("spec")
    return None


def _ref(obj: dict) -> str:
    meta = obj.get("metadata") or {}
    ns = meta.get("namespace")
    name = meta.get("name", "?")
    return f"{obj.get('kind', '?')}/{ns + '/' if ns else ''}{name}"


def _sc(d) -> dict:
    return d if isinstance(d, dict) else {}


def check_object(obj: dict) -> list:
    findings = []

    def add(rule, message=None, container=None):
        sev, default = RULES[rule]
        findings.append(
            {
                "rule": rule,
                "severity": sev,
                "object": _ref(obj),
                "container": container,
                "message": message or default,
                "fix": FIXES[rule],
            }
        )

    kind = obj.get("kind", "")
    api = str(obj.get("apiVersion", ""))
    meta = _sc(obj.get("metadata"))
    for (gv, k), (removed, repl) in REMOVED_APIS.items():
        if api == gv and (k is None or k == kind):
            add("deprecated-api", f"{api} {kind} was removed in Kubernetes {removed}; use {repl}")
            break
    if meta.get("namespace") == "default":
        add("namespace-default")

    if kind == "Secret" and (obj.get("data") or obj.get("stringData")):
        keys = sorted(set(_sc(obj.get("data"))) | set(_sc(obj.get("stringData"))))
        add("secret-in-manifest", f"Secret has values for keys {', '.join(keys)} (values not shown)")
    if kind == "Service":
        stype = (_sc(obj.get("spec"))).get("type", "ClusterIP")
        if stype in ("LoadBalancer", "NodePort"):
            src = (_sc(obj.get("spec"))).get("loadBalancerSourceRanges")
            if not (stype == "LoadBalancer" and src):
                add("service-exposed", f"Service type {stype} without source ranges")

    pod = pod_spec_of(obj)
    if not isinstance(pod, dict):
        return findings
    labels = _sc(meta.get("labels"))
    if kind in WORKLOAD_KINDS and "app.kubernetes.io/name" not in labels:
        add("recommended-labels")

    for flag in ("hostNetwork", "hostPID", "hostIPC"):
        if pod.get(flag) is True:
            add("host-namespace", f"{flag}: true")
    for vol in pod.get("volumes") or []:
        hp = _sc(vol).get("hostPath")
        if isinstance(hp, dict):
            path = str(hp.get("path", "")).rstrip("/") or "/"
            if path in SENSITIVE_HOST_PATHS or path.endswith(".sock") or path.startswith(SENSITIVE_PREFIXES):
                add("host-path-sensitive", f"volume {vol.get('name')} mounts hostPath {path}")
            else:
                add("host-path", f"volume {vol.get('name')} mounts hostPath {path}")
    if pod.get("automountServiceAccountToken") is not False:
        add("sa-token-automount")
    if pod.get("serviceAccountName") in (None, "", "default") and pod.get("serviceAccount") in (None, "", "default"):
        add("default-service-account")

    psc = _sc(pod.get("securityContext"))
    is_job = kind in ("Job", "CronJob") or (kind == "Pod" and pod.get("restartPolicy") in ("Never", "OnFailure"))
    groups = [
        ("containers", pod.get("containers") or []),
        ("initContainers", pod.get("initContainers") or []),
        ("ephemeralContainers", pod.get("ephemeralContainers") or []),
    ]
    pod_seccomp = _sc(psc.get("seccompProfile")).get("type")
    if pod_seccomp == "Unconfined":
        add("seccomp-unconfined", "pod seccompProfile type Unconfined")
    for group, containers in groups:
        for c in containers:
            if not isinstance(c, dict):
                continue
            cname = c.get("name", "?")
            if group != "containers":
                cname = f"{cname} ({group[:-1]})"
            csc = _sc(c.get("securityContext"))
            if csc.get("privileged") is True:
                add("privileged", container=cname)
            caps = _sc(csc.get("capabilities"))
            added = [str(x).upper().replace("CAP_", "") for x in caps.get("add") or []]
            for cap in added:
                if cap in DANGEROUS_CAPS:
                    add("dangerous-capability", f"capabilities.add {cap}", cname)
                elif cap != "NET_BIND_SERVICE":
                    add("added-capability", f"capabilities.add {cap}", cname)
            dropped = [str(x).upper() for x in caps.get("drop") or []]
            if "ALL" not in dropped:
                add("capabilities-not-dropped", container=cname)
            if csc.get("allowPrivilegeEscalation") is not False and csc.get("privileged") is not True:
                add("privilege-escalation", container=cname)
            uid = csc.get("runAsUser", psc.get("runAsUser"))
            non_root = csc.get("runAsNonRoot", psc.get("runAsNonRoot"))
            if uid == 0:
                add("run-as-root", container=cname)
            elif non_root is not True and not (isinstance(uid, int) and uid > 0):
                add("run-as-non-root-missing", container=cname)
            if csc.get("readOnlyRootFilesystem") is not True:
                add("readonly-rootfs", container=cname)
            c_seccomp = _sc(csc.get("seccompProfile")).get("type")
            if c_seccomp == "Unconfined":
                add("seccomp-unconfined", container=cname)
            elif not c_seccomp and not pod_seccomp:
                add("seccomp-missing", container=cname)

            image = str(c.get("image", ""))
            if image and "@sha256:" not in image:
                last = image.rsplit("/", 1)[-1]
                if ":" not in last or last.endswith(":latest"):
                    add("image-mutable-tag", f"image {image}", cname)
            if c.get("imagePullPolicy") == "Never":
                add("image-pull-policy-never", container=cname)
            for port in c.get("ports") or []:
                if isinstance(port, dict) and port.get("hostPort"):
                    add("host-port", f"hostPort {port.get('hostPort')}", cname)
            for env in c.get("env") or []:
                if not isinstance(env, dict):
                    continue
                name = str(env.get("name", ""))
                if SECRET_NAME_RE.search(name) and env.get("value") not in (None, "") and "valueFrom" not in env:
                    add("env-secret-literal", f"env {name} has a literal value (not shown)", cname)

            if group == "ephemeralContainers":
                continue
            res = _sc(c.get("resources"))
            req = _sc(res.get("requests"))
            lim = _sc(res.get("limits"))
            if not ((req.get("cpu") or lim.get("cpu")) and (req.get("memory") or lim.get("memory"))):
                missing = [r for r in ("cpu", "memory") if not (req.get(r) or lim.get(r))]
                add("requests-missing", f"no requests for {', '.join(missing)}", cname)
            if not lim.get("memory"):
                add("memory-limit-missing", container=cname)
            if group == "containers" and not is_job:
                if not c.get("readinessProbe"):
                    add("readiness-probe-missing", container=cname)
                if not c.get("livenessProbe"):
                    add("liveness-probe-missing", container=cname)
    return findings


def ignored_rules(obj: dict) -> set:
    ann = _sc(_sc(obj.get("metadata")).get("annotations"))
    raw = str(ann.get(IGNORE_ANNOTATION, ""))
    return {r.strip() for r in raw.split(",") if r.strip()}


def lint(objects, ignore=(), min_severity="info") -> list:
    out = []
    floor = SEVERITIES.index(min_severity)
    for source, obj in objects:
        skip = set(ignore) | ignored_rules(obj)
        for f in check_object(obj):
            if f["rule"] in skip or SEVERITIES.index(f["severity"]) < floor:
                continue
            f["source"] = source
            out.append(f)
    out.sort(key=lambda f: (-SEVERITIES.index(f["severity"]), f["object"], f["container"] or "", f["rule"]))
    return out


def summary(findings) -> dict:
    counts = {s: 0 for s in reversed(SEVERITIES)}
    for f in findings:
        counts[f["severity"]] += 1
    return counts


def render_text(findings, n_objects: int) -> str:
    counts = summary(findings)
    head = ", ".join(f"{n} {s}" for s, n in counts.items() if n) or "no findings"
    lines = [f"Manifest lint: {n_objects} objects - {head}", ""]
    for f in findings:
        where = f["object"] + (f"[{f['container']}]" if f["container"] else "")
        lines.append(f"{f['severity'].upper():8} {f['rule']:26} {where}")
        lines.append(f"         {f['message']}  ({f['source']})")
        lines.append(f"         fix: {f['fix']}")
    return "\n".join(lines).rstrip() + "\n"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        description="Offline security and best-practice lint for Kubernetes manifests (YAML or kubectl JSON).",
        epilog="Per-object opt-out: metadata.annotations['kubernetes-skills/ignore'] = 'rule-a,rule-b'.",
    )
    p.add_argument("paths", nargs="*", help="manifest files or directories, or '-' for stdin")
    p.add_argument("--json", action="store_true", help="print JSON")
    p.add_argument("--fail-on", default="high", choices=SEVERITIES, help="exit 1 at or above (default high)")
    p.add_argument("--min-severity", default="info", choices=SEVERITIES, help="hide findings below this")
    p.add_argument("--ignore", action="append", default=[], metavar="RULE", help="skip a rule (repeatable)")
    p.add_argument("--list-rules", action="store_true", help="print the rules and exit")
    args = p.parse_args(argv)

    if args.list_rules:
        for rule, (sev, desc) in RULES.items():
            print(f"{rule:26} {sev:8} {desc}")
        return 0
    if not args.paths:
        p.error("give at least one path or '-'")
    unknown = [r for r in args.ignore if r not in RULES]
    if unknown:
        print(f"error: unknown rule(s): {', '.join(unknown)}", file=sys.stderr)
        return 2
    objects, errors = load_k8s_objects(args.paths)
    for e in errors:
        print(f"error: {e}", file=sys.stderr)
    if errors and not objects:
        return 2
    findings = lint(objects, args.ignore, args.min_severity)
    if args.json:
        print(json.dumps({"objects": len(objects), "summary": summary(findings), "findings": findings}, indent=2))
    else:
        sys.stdout.write(render_text(findings, len(objects)))
    threshold = SEVERITIES.index(args.fail_on)
    if errors:
        return 2
    return 1 if any(SEVERITIES.index(f["severity"]) >= threshold for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
