#!/usr/bin/env python3
"""Check a Kustomize base/overlay tree, or scaffold one, offline.

  check     find every kustomization.yaml under DIR and report missing resources,
            files outside the kustomization root (load restrictor), deprecated fields
            (bases, patchesStrategicMerge, patchesJson6902, commonLabels, vars, imageTags),
            unpinned remote resources, latest image tags, secretGenerator literals,
            disableNameSuffixHash, duplicate resources and overlays without a namespace.
  scaffold  print (default) or --write a base + overlays layout for an app.

Examples:
  kustomize_check.py check deploy/
  kustomize_check.py check deploy/ --json --fail-on medium
  kustomize_check.py scaffold --app web --image ghcr.io/example/web --envs dev,staging,prod
  kustomize_check.py scaffold --app web --image ghcr.io/example/web --out deploy --write

Exit codes: check 0/1 = no findings / findings at or above --fail-on;
scaffold 0 = printed or written, 1 = would overwrite files; 2 = input error.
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
KUSTOMIZATION_NAMES = ("kustomization.yaml", "kustomization.yml", "Kustomization")
DEPRECATED = {
    "bases": ("medium", "move entries to resources:"),
    "patchesStrategicMerge": ("medium", "use patches: with path: (kustomize edit fix converts it)"),
    "patchesJson6902": ("medium", "use patches: with path: and target:"),
    "commonLabels": ("low", "use labels: with includeSelectors (commonLabels also changes selectors)"),
    "vars": ("medium", "use replacements:"),
    "imageTags": ("medium", "use images:"),
}
REMOTE_RE = re.compile(r"^(https?://|git@|ssh://|github\.com/|gitlab\.com/|bitbucket\.org/)")
PINNED_REF_RE = re.compile(r"[?&](ref|version)=(v?\d+\.\d+[\w.-]*|[0-9a-f]{7,40})\b")
PROD_RE = re.compile(r"(^|[-_/])(prod|production|live)($|[-_/])")


def kustomization_file(d: Path):
    for n in KUSTOMIZATION_NAMES:
        if (d / n).is_file():
            return d / n
    return None


def finding(rule, severity, file, message, fix):
    return {"rule": rule, "severity": severity, "file": file, "message": message, "fix": fix}


def check_tree(root: Path) -> tuple:
    files = sorted(p for p in root.rglob("*") if p.name in KUSTOMIZATION_NAMES and p.is_file())
    out, errors = [], []
    referenced_dirs = set()
    parsed = {}
    for kf in files:
        try:
            docs = parse_yaml_documents(kf.read_text(encoding="utf-8"))
            parsed[kf] = docs[0] if docs and isinstance(docs[0], dict) else {}
        except YamlError as exc:
            errors.append(f"{kf}: {exc}")
    for kf, k in parsed.items():
        d = kf.parent
        rel = str(kf.relative_to(root))
        add = lambda *a, rel=rel: out.append(finding(a[0], a[1], rel, a[2], a[3]))  # noqa: E731
        if k.get("kind") not in (None, "Kustomization", "Component"):
            add("kind", "medium", f"kind is {k.get('kind')!r}", "kind: Kustomization (or Component)")
        if "apiVersion" not in k:
            add(
                "api-version-missing",
                "info",
                "no apiVersion/kind header",
                "apiVersion: kustomize.config.k8s.io/v1beta1 and kind: Kustomization",
            )
        for field, (sev, fix) in DEPRECATED.items():
            if field in k:
                add("deprecated-field", sev, f"{field} is deprecated", fix)
        entries = []
        for field in ("resources", "bases", "components"):
            for e in k.get(field) or []:
                entries.append((field, str(e)))
        seen = set()
        for field, e in entries:
            if e in seen:
                add("duplicate-resource", "medium", f"{e} is listed twice", "remove the duplicate entry")
            seen.add(e)
            if REMOTE_RE.match(e):
                if not PINNED_REF_RE.search(e):
                    add(
                        "remote-unpinned",
                        "high",
                        f"remote {field} entry {e} is not pinned to a tag or commit",
                        "append ?ref=v1.2.3 (a tag) or a commit SHA",
                    )
                continue
            target = (d / e).resolve()
            if not target.exists():
                add("missing-resource", "high", f"{field} entry {e} does not exist", "fix the path or remove the entry")
                continue
            if target.is_dir():
                if kustomization_file(target) is None:
                    add(
                        "dir-without-kustomization",
                        "high",
                        f"{e} is a directory without a kustomization.yaml",
                        "add a kustomization.yaml there or list the files",
                    )
                referenced_dirs.add(target)
            else:
                try:
                    target.relative_to(d.resolve())
                except ValueError:
                    add(
                        "file-outside-root",
                        "high",
                        f"file {e} is outside this kustomization's directory (load restrictor rejects it)",
                        "reference the directory that contains it as a base, or move the file",
                    )
        patch_entries = list(k.get("patches") or [])
        patch_entries += [{"path": p} for p in k.get("patchesStrategicMerge") or [] if isinstance(p, str)]
        patch_entries += [p for p in k.get("patchesJson6902") or [] if isinstance(p, dict)]
        for pe in patch_entries:
            if isinstance(pe, dict) and pe.get("path"):
                pth = str(pe["path"])
                if not (d / pth).is_file():
                    add("missing-patch", "high", f"patch file {pth} does not exist", "fix the path")
            elif isinstance(pe, dict) and not pe.get("patch"):
                add("empty-patch", "medium", "patch entry has neither path nor patch", "add path: or patch:")
        for img in k.get("images") or []:
            if not isinstance(img, dict):
                continue
            tag = str(img.get("newTag", "")) if img.get("newTag") is not None else ""
            if tag == "latest":
                add("image-latest", "medium", f"image {img.get('name')} newTag latest", "pin a version tag or digest")
            if PROD_RE.search(str(d.relative_to(root)).lower()) and not img.get("digest"):
                add(
                    "prod-image-no-digest",
                    "low",
                    f"production overlay sets image {img.get('name')} without a digest",
                    "set digest: sha256:... (kustomize edit set image name=repo@sha256:...)",
                )
        for gen in k.get("secretGenerator") or []:
            if isinstance(gen, dict) and gen.get("literals"):
                keys = [str(x).split("=", 1)[0] for x in gen["literals"]]
                add(
                    "secret-literals",
                    "high",
                    f"secretGenerator {gen.get('name')} has literal values for {', '.join(keys)} (values not shown)",
                    "generate from an untracked env file, or use Sealed Secrets / External Secrets / SOPS",
                )
            if isinstance(gen, dict):
                for f in (gen.get("envs") or []) + (gen.get("files") or []):
                    fpath = str(f).split("=", 1)[-1]
                    if (d / fpath).is_file():
                        add(
                            "secret-file-in-tree",
                            "medium",
                            f"secretGenerator {gen.get('name')} reads {fpath}; make sure it is git-ignored",
                            "add the file to .gitignore and keep a .example copy",
                        )
        opts = k.get("generatorOptions") or {}
        if isinstance(opts, dict) and opts.get("disableNameSuffixHash") is True:
            add(
                "name-suffix-hash-disabled",
                "low",
                "disableNameSuffixHash: true - config changes no longer trigger a rolling restart",
                "keep the hash suffix unless something outside kustomize references the name",
            )
    for kf, k in parsed.items():
        d = kf.parent
        parts = [x.lower() for x in d.relative_to(root).parts]
        is_overlay = "overlays" in parts[:-1] or (len(parts) >= 1 and parts[0] == "overlays" and len(parts) > 1)
        if is_overlay and not k.get("namespace") and k.get("kind") != "Component":
            out.append(
                finding(
                    "overlay-no-namespace",
                    "low",
                    str(kf.relative_to(root)),
                    "overlay does not set namespace:",
                    "namespace: <app>-<env> so environments cannot collide",
                )
            )
    out.sort(key=lambda f: (-SEVERITIES.index(f["severity"]), f["file"], f["rule"]))
    return files, out, errors


BASE_DEPLOYMENT = """apiVersion: apps/v1
kind: Deployment
metadata:
  name: {app}
  labels:
    app.kubernetes.io/name: {app}
spec:
  replicas: 2
  revisionHistoryLimit: 5
  selector:
    matchLabels:
      app.kubernetes.io/name: {app}
  template:
    metadata:
      labels:
        app.kubernetes.io/name: {app}
    spec:
      serviceAccountName: {app}
      automountServiceAccountToken: false
      securityContext:
        runAsNonRoot: true
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: {app}
          image: {image}:{tag}
          ports:
            - name: http
              containerPort: {port}
          readinessProbe:
            httpGet:
              path: /healthz
              port: http
          livenessProbe:
            httpGet:
              path: /healthz
              port: http
          resources:
            requests:
              cpu: 100m
              memory: 128Mi
            limits:
              memory: 128Mi
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities:
              drop: [ALL]
"""
BASE_SERVICE_ACCOUNT = """apiVersion: v1
kind: ServiceAccount
metadata:
  name: {app}
automountServiceAccountToken: false
"""
BASE_SERVICE = """apiVersion: v1
kind: Service
metadata:
  name: {app}
spec:
  selector:
    app.kubernetes.io/name: {app}
  ports:
    - name: http
      port: 80
      targetPort: http
"""
BASE_KUSTOMIZATION = """apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
labels:
  - pairs:
      app.kubernetes.io/name: {app}
    includeSelectors: false
resources:
  - serviceaccount.yaml
  - deployment.yaml
  - service.yaml
"""
OVERLAY_KUSTOMIZATION = """apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization
namespace: {app}-{env}
resources:
  - ../../base
labels:
  - pairs:
      app.kubernetes.io/instance: {app}-{env}
    includeSelectors: false
images:
  - name: {image}
    newTag: "{tag}"
patches:
  - path: replicas.yaml
"""
OVERLAY_REPLICAS = """apiVersion: apps/v1
kind: Deployment
metadata:
  name: {app}
spec:
  replicas: {replicas}
"""


def scaffold(app, image, envs, port=8080, tag="1.0.0") -> dict:
    files = {
        "base/serviceaccount.yaml": BASE_SERVICE_ACCOUNT.format(app=app),
        "base/deployment.yaml": BASE_DEPLOYMENT.format(app=app, image=image, port=port, tag=tag),
        "base/service.yaml": BASE_SERVICE.format(app=app),
        "base/kustomization.yaml": BASE_KUSTOMIZATION.format(app=app),
    }
    for env in envs:
        replicas = 3 if PROD_RE.search(env) else (2 if env.startswith("stag") else 1)
        files[f"overlays/{env}/kustomization.yaml"] = OVERLAY_KUSTOMIZATION.format(
            app=app, env=env, image=image, tag=tag
        )
        files[f"overlays/{env}/replicas.yaml"] = OVERLAY_REPLICAS.format(app=app, replicas=replicas)
    return files


NAME_RE = re.compile(r"^[a-z0-9]([-a-z0-9]*[a-z0-9])?$")
IMAGE_RE = re.compile(r"^[a-z0-9][a-z0-9._/:-]*[a-z0-9]$")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Check or scaffold Kustomize base/overlay trees (offline).")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="check every kustomization under DIR")
    c.add_argument("dir")
    c.add_argument("--fail-on", default="high", choices=SEVERITIES)
    c.add_argument("--ignore", action="append", default=[], metavar="RULE")
    c.add_argument("--json", action="store_true")
    s = sub.add_parser("scaffold", help="print or write a base + overlays layout")
    s.add_argument("--app", required=True, help="app name (DNS label)")
    s.add_argument("--image", required=True, help="image repository without tag, e.g. ghcr.io/example/web")
    s.add_argument("--envs", default="dev,staging,prod", help="comma list of overlays (default dev,staging,prod)")
    s.add_argument("--port", type=int, default=8080)
    s.add_argument("--tag", default="1.0.0", help="image tag written to base and overlays (default 1.0.0)")
    s.add_argument("--out", default=".", help="target directory for --write (default .)")
    s.add_argument("--write", action="store_true", help="write files (default: print only)")
    s.add_argument("--force", action="store_true", help="overwrite existing files")
    s.add_argument("--json", action="store_true")
    args = p.parse_args(argv)

    if args.cmd == "check":
        root = Path(args.dir)
        if not root.is_dir():
            print(f"error: {root} is not a directory", file=sys.stderr)
            return 2
        files, findings, errors = check_tree(root)
        for e in errors:
            print(f"error: {e}", file=sys.stderr)
        if not files:
            print(f"error: no kustomization.yaml under {root}", file=sys.stderr)
            return 2
        findings = [f for f in findings if f["rule"] not in args.ignore]
        if args.json:
            print(json.dumps({"kustomizations": len(files), "findings": findings, "errors": errors}, indent=2))
        else:
            print(f"Kustomize check: {len(files)} kustomizations - {len(findings)} finding(s)")
            for f in findings:
                print(f"{f['severity'].upper():8} {f['rule']:26} {f['file']}")
                print(f"         {f['message']}")
                print(f"         fix: {f['fix']}")
        if errors:
            return 2
        th = SEVERITIES.index(args.fail_on)
        return 1 if any(SEVERITIES.index(f["severity"]) >= th for f in findings) else 0

    envs = [e.strip() for e in args.envs.split(",") if e.strip()]
    for value in [args.app, *envs]:
        if not NAME_RE.match(value):
            print(f"error: {value!r} is not a valid DNS label", file=sys.stderr)
            return 2
    if not IMAGE_RE.match(args.image) or "@" in args.image:
        print("error: --image must be a repository such as ghcr.io/example/web", file=sys.stderr)
        return 2
    if not re.match(r"^[A-Za-z0-9_][A-Za-z0-9_.-]{0,127}$", args.tag):
        print("error: --tag is not a valid image tag", file=sys.stderr)
        return 2
    files = scaffold(args.app, args.image, envs, args.port, args.tag)
    out = Path(args.out)
    if args.json:
        print(json.dumps({"files": files, "written": bool(args.write)}, indent=2))
    elif not args.write:
        for rel, content in files.items():
            print(f"# --- {rel}")
            print(content)
        print("# dry run: nothing written; add --write (and --out DIR) to create these files")
    if args.write:
        existing = [rel for rel in files if (out / rel).exists()]
        if existing and not args.force:
            print(f"error: would overwrite {', '.join(existing)} (use --force)", file=sys.stderr)
            return 1
        for rel, content in files.items():
            (out / rel).parent.mkdir(parents=True, exist_ok=True)
            (out / rel).write_text(content, encoding="utf-8")
        if not args.json:
            print(f"wrote {len(files)} files under {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
