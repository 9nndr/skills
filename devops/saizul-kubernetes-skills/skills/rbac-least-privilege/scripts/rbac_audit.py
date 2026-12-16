#!/usr/bin/env python3
"""Least-privilege review of Kubernetes RBAC, offline.

Reads Roles, ClusterRoles, RoleBindings and ClusterRoleBindings from YAML manifests or
`kubectl get roles,clusterroles,rolebindings,clusterrolebindings -A -o json`, and flags
wildcards, secret access, exec/attach, escalate/bind/impersonate, pod/workload creation,
token minting, nodes/proxy, webhook edits, bindings to cluster-admin and to broad groups
(system:authenticated, system:anonymous), and default service account bindings. Each
finding lists who is bound to the role. Built-in system: roles are skipped by default.

Examples:
  rbac_audit.py k8s/rbac/
  kubectl get roles,clusterroles,rolebindings,clusterrolebindings -A -o json > rbac.json
  rbac_audit.py rbac.json --subject ServiceAccount:ci/deployer
  rbac_audit.py rbac.json --json --fail-on critical

Exit codes: 0 = no findings at or above --fail-on, 1 = findings, 2 = input error.
"""

from __future__ import annotations

import argparse
import json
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
READ = {"get", "list", "watch"}
WRITE = {"create", "update", "patch", "delete", "deletecollection"}
WORKLOAD_RESOURCES = {
    "pods",
    "deployments",
    "statefulsets",
    "daemonsets",
    "replicasets",
    "jobs",
    "cronjobs",
    "replicationcontrollers",
}
BROAD_GROUPS = {"system:authenticated", "system:unauthenticated", "system:serviceaccounts"}
BROAD_USERS = {"system:anonymous"}
ESCALATION_TARGETS = {"roles", "clusterroles", "users", "groups", "serviceaccounts", "userextras/scopes", "uids"}
POWER_ROLES = {"cluster-admin": "critical", "admin": "high", "edit": "high"}


def _norm_rule(rule: dict) -> tuple:
    verbs = {str(v).lower() for v in rule.get("verbs") or []}
    resources = {str(r).lower() for r in rule.get("resources") or []}
    groups = {str(g) for g in rule.get("apiGroups") or [""]}
    names = rule.get("resourceNames") or []
    return verbs, resources, groups, names


def rule_findings(rules, cluster_scope: bool) -> list:
    """Return [(rule_id, severity, message)] for a role's rules."""
    out = []

    def add(rid, sev, msg):
        if (rid, msg) not in {(r, m) for r, _s, m in out}:
            out.append((rid, sev, msg))

    for rule in rules or []:
        if not isinstance(rule, dict):
            continue
        if rule.get("nonResourceURLs"):
            urls = rule.get("nonResourceURLs") or []
            if "*" in urls:
                add("wildcard-nonresource", "medium", "nonResourceURLs: ['*']")
            continue
        verbs, resources, groups, names = _norm_rule(rule)
        any_verb = "*" in verbs
        any_res = "*" in resources
        scope = "cluster-wide" if cluster_scope else "in the namespace"

        def has(verbset, res, _verbs=verbs, _resources=resources, _any_verb=any_verb, _any_res=any_res):
            vs = _any_verb or bool(_verbs & verbset)
            rs = _any_res or res in _resources
            return vs and rs

        if any_verb and any_res and "*" in groups:
            add("full-wildcard", "critical", f"verbs/resources/apiGroups all '*' {scope} (cluster-admin equivalent)")
            continue
        if any_verb:
            add("wildcard-verbs", "high", f"verbs: ['*'] on {', '.join(sorted(resources)) or '?'}")
        if any_res:
            add("wildcard-resources", "high", f"resources: ['*'] with verbs {', '.join(sorted(verbs))}")
        if "*" in groups and not any_res:
            add("wildcard-api-groups", "medium", "apiGroups: ['*'] (also matches CRDs added later)")
        limited = bool(names) and not any_res
        if has(READ, "secrets") and not limited:
            sev = "high" if cluster_scope else "medium"
            what = "list/watch" if (any_verb or verbs & {"list", "watch"}) else "get"
            add("secrets-read", sev, f"{what} secrets {scope} (reads every token and password)")
        for sub in ("pods/exec", "pods/attach"):
            if has({"create", "get"}, sub):
                add("pods-exec", "high", f"{sub} {scope} (run commands in any pod, read its secrets)")
        if has({"create", "get"}, "pods/portforward"):
            add("pods-portforward", "medium", f"pods/portforward {scope}")
        for verb in ("escalate", "bind", "impersonate"):
            if verb in verbs or (any_verb and (any_res or resources & ESCALATION_TARGETS)):
                targets = {"*"} if any_res else resources
                add("privilege-escalation-verb", "critical", f"verb {verb} on {', '.join(sorted(targets))}")
        if any_res or resources & WORKLOAD_RESOURCES:
            if any_verb or "create" in verbs or "update" in verbs or "patch" in verbs:
                res = "*" if any_res else ", ".join(sorted(resources & WORKLOAD_RESOURCES))
                add(
                    "workload-write",
                    "high" if cluster_scope else "medium",
                    f"create/update {res} {scope} (can run pods as any service account in scope)",
                )
        if has({"create"}, "serviceaccounts/token"):
            add("token-create", "high", f"create serviceaccounts/token {scope} (mint tokens for other identities)")
        if has(READ | WRITE, "nodes/proxy"):
            add("nodes-proxy", "critical", "nodes/proxy (kubelet API: exec in any pod on the node)")
        if has(WRITE, "mutatingwebhookconfigurations") or has(WRITE, "validatingwebhookconfigurations"):
            add("webhook-write", "high", "write admission webhook configurations (intercept or bypass admission)")
        if has({"update", "patch", "approve"}, "certificatesigningrequests/approval") or (
            "approve" in verbs and "signers" in resources
        ):
            add("csr-approve", "high", "approve CertificateSigningRequests (issue client certificates)")
        if has({"create", "update", "patch"}, "persistentvolumes"):
            add("pv-write", "medium", "create persistentvolumes (hostPath volumes on nodes)")
        if (
            has(WRITE, "roles")
            or has(WRITE, "clusterroles")
            or has(WRITE, "rolebindings")
            or has(WRITE, "clusterrolebindings")
        ):
            add("rbac-write", "high", f"write RBAC objects {scope}")
        if has(WRITE, "namespaces") and cluster_scope:
            add("namespace-write", "medium", "create/delete namespaces")
    return out


def subject_str(s: dict, binding_ns=None) -> str:
    kind = s.get("kind", "?")
    if kind == "ServiceAccount":
        return f"ServiceAccount:{s.get('namespace') or binding_ns or 'default'}/{s.get('name')}"
    return f"{kind}:{s.get('name')}"


def audit(objects, include_system=False, subject=None) -> dict:
    roles = {}
    bindings = []
    for _src, o in objects:
        kind = o.get("kind")
        meta = o.get("metadata") or {}
        if kind in ("Role", "ClusterRole"):
            key = (kind, meta.get("namespace") if kind == "Role" else None, meta.get("name"))
            roles[key] = o
        elif kind in ("RoleBinding", "ClusterRoleBinding"):
            bindings.append(o)

    bound = {}  # role key -> list of (subject, binding ref, scope)
    findings = []

    def add(rule, sev, obj_ref, msg, subjects=(), fix=""):
        findings.append(
            {"rule": rule, "severity": sev, "object": obj_ref, "message": msg, "subjects": list(subjects), "fix": fix}
        )

    for b in bindings:
        bmeta = b.get("metadata") or {}
        bname = bmeta.get("name", "?")
        if not include_system and str(bname).startswith("system:"):
            continue
        bns = bmeta.get("namespace")
        ref = b.get("roleRef") or {}
        rkind, rname = ref.get("kind"), ref.get("name")
        bref = f"{b.get('kind')}/{(bns + '/') if bns else ''}{bname}"
        subs = [subject_str(s, bns) for s in b.get("subjects") or [] if isinstance(s, dict)]
        rkey = (rkind, bns if rkind == "Role" else None, rname)
        scope = "cluster" if b.get("kind") == "ClusterRoleBinding" else f"namespace {bns or 'default'}"
        bound.setdefault(rkey, []).append({"subjects": subs, "binding": bref, "scope": scope})
        if rkind == "ClusterRole" and rname in POWER_ROLES:
            sev = POWER_ROLES[rname]
            if b.get("kind") != "ClusterRoleBinding" and rname != "cluster-admin":
                sev = "medium"
            add(
                "binds-powerful-role",
                sev,
                bref,
                f"binds built-in ClusterRole {rname} ({scope})",
                subs,
                "bind a custom Role with only the verbs and resources needed",
            )
        for s in b.get("subjects") or []:
            if not isinstance(s, dict):
                continue
            if (s.get("kind") == "Group" and s.get("name") in BROAD_GROUPS) or (
                s.get("kind") == "User" and s.get("name") in BROAD_USERS
            ):
                add(
                    "broad-subject",
                    "critical" if s.get("name") in ("system:unauthenticated", "system:anonymous") else "high",
                    bref,
                    f"grants {rkind}/{rname} to {s.get('name')} ({scope})",
                    [subject_str(s, bns)],
                    "bind specific users, groups or service accounts instead",
                )
            if s.get("kind") == "ServiceAccount" and s.get("name") == "default":
                add(
                    "default-sa-bound",
                    "medium",
                    bref,
                    f"grants {rkind}/{rname} to the default service account (every pod without serviceAccountName)",
                    [subject_str(s, bns)],
                    "create a dedicated ServiceAccount for the workload and bind that",
                )
        if b.get("kind") == "ClusterRoleBinding" and any(s.startswith("ServiceAccount:") for s in subs):
            role = roles.get(rkey)
            if role is not None and rule_findings(role.get("rules"), True):
                add(
                    "cluster-binding-for-sa",
                    "low",
                    bref,
                    f"service account gets {rname} in every namespace",
                    [s for s in subs if s.startswith("ServiceAccount:")],
                    "use a RoleBinding in the namespaces it needs (a RoleBinding can reference a ClusterRole)",
                )

    for rkey, role in sorted(roles.items(), key=lambda kv: tuple(str(x) for x in kv[0])):
        rkind, rns, rname = rkey
        if not include_system and str(rname).startswith("system:"):
            continue
        if "aggregationRule" in role:  # rules are filled in by the controller from other roles
            continue
        rref = f"{rkind}/{(rns + '/') if rns else ''}{rname}"
        who = bound.get(rkey, [])
        cluster_bound = rkind == "ClusterRole" and any(w["scope"] == "cluster" for w in who)
        cluster_scope = rkind == "ClusterRole" and (cluster_bound or not who)
        subs = sorted({s for w in who for s in w["subjects"]})
        for rid, sev, msg in rule_findings(role.get("rules"), cluster_scope):
            add(rid, sev, rref, msg, subs, FIXES.get(rid, ""))

    if subject:
        findings = [f for f in findings if subject in f["subjects"]]
    findings.sort(key=lambda f: (-SEVERITIES.index(f["severity"]), f["object"], f["rule"]))
    unused = [
        f"{k[0]}/{(k[1] + '/') if k[1] else ''}{k[2]}"
        for k in roles
        if k not in bound and not (str(k[2]).startswith("system:") and not include_system)
    ]
    return {"roles": len(roles), "bindings": len(bindings), "findings": findings, "unbound_roles": sorted(unused)}


FIXES = {
    "full-wildcard": "list the exact apiGroups, resources and verbs the subject uses (audit logs show them)",
    "wildcard-verbs": "replace '*' with the verbs actually needed, usually get, list, watch",
    "wildcard-resources": "list resources explicitly",
    "wildcard-api-groups": "list apiGroups explicitly",
    "wildcard-nonresource": "list the URLs needed (e.g. /healthz, /metrics)",
    "secrets-read": "use resourceNames for the specific secrets, or mount them instead of reading via the API",
    "pods-exec": "remove from automation roles; grant to humans via a break-glass group only",
    "pods-portforward": "grant only to humans who need it, in specific namespaces",
    "privilege-escalation-verb": "remove escalate/bind/impersonate; they bypass RBAC's own escalation checks",
    "workload-write": "scope to one namespace with a RoleBinding; enforce Pod Security Admission there",
    "token-create": "remove unless this is a token broker; restrict with resourceNames",
    "nodes-proxy": "remove; use metrics endpoints or kubectl debug with audited access instead",
    "webhook-write": "restrict to the controller that owns the webhook with resourceNames",
    "csr-approve": "restrict to the signer controller with resourceNames on signers",
    "pv-write": "let a CSI provisioner create PVs; users create PVCs",
    "rbac-write": "only cluster administrators and RBAC controllers should write RBAC",
    "namespace-write": "restrict to platform automation",
}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Least-privilege review of Kubernetes RBAC objects (offline).")
    p.add_argument("paths", nargs="+", help="files, directories or '-'")
    p.add_argument("--subject", help="only findings that affect this subject, e.g. ServiceAccount:ci/deployer")
    p.add_argument("--include-system", action="store_true", help="also audit system: roles and bindings")
    p.add_argument("--fail-on", default="high", choices=SEVERITIES)
    p.add_argument("--min-severity", default="info", choices=SEVERITIES)
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)
    objects, errors = load_k8s_objects(args.paths)
    for e in errors:
        print(f"error: {e}", file=sys.stderr)
    if errors:
        return 2
    report = audit(objects, args.include_system, args.subject)
    floor = SEVERITIES.index(args.min_severity)
    report["findings"] = [f for f in report["findings"] if SEVERITIES.index(f["severity"]) >= floor]
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(
            f"RBAC audit: {report['roles']} roles, {report['bindings']} bindings - {len(report['findings'])} finding(s)"
        )
        for f in report["findings"]:
            print(f"{f['severity'].upper():8} {f['rule']:26} {f['object']}")
            print(f"         {f['message']}")
            if f["subjects"]:
                print(f"         bound to: {', '.join(f['subjects'])}")
            if f["fix"]:
                print(f"         fix: {f['fix']}")
        if report["unbound_roles"]:
            print(f"\nRoles with no binding in the input: {', '.join(report['unbound_roles'])}")
    th = SEVERITIES.index(args.fail_on)
    return 1 if any(SEVERITIES.index(f["severity"]) >= th for f in report["findings"]) else 0


if __name__ == "__main__":
    sys.exit(main())
