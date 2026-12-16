---
name: manifest-security-lint
description: Review Kubernetes YAML manifests (or kubectl get -o json, helm template and kustomize build output) for security and reliability problems with an offline, standard-library linter. Flags privileged containers, host network/PID/IPC, hostPath and container runtime socket mounts, dangerous capabilities, missing drop ALL, allowPrivilegeEscalation, root users, missing seccomp, writable root filesystems, latest or untagged images, missing requests, memory limits and probes, secret-looking env vars with literal values, committed Secret objects, exposed LoadBalancer/NodePort Services and removed apiVersions. Gives a fix for every finding, JSON output and CI exit codes. Use when the user asks to review, lint, audit or harden Kubernetes manifests, a Deployment, a Helm chart's rendered output or a Kustomize overlay, mentions Pod Security Standards (restricted/baseline), securityContext, or wants a manifest check in CI.
license: MIT
compatibility: Python 3.8+ standard library only. Reads files or stdin; never contacts a cluster.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Manifest security lint

Catch the settings that turn an application bug into a node compromise or an outage
before they reach a cluster. Lint first, then fix one workload at a time and re-lint.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Review these manifests", "is this Deployment secure", "harden our securityContext"
- Before a first deploy, in a pull request that touches `k8s/`, `deploy/`, `charts/`
- Checking rendered output: `helm template ...`, `kustomize build ...`
- Preparing namespaces for Pod Security Admission `restricted`

## When not to use

- Pods that are already failing (CrashLoopBackOff, Pending): `pod-troubleshooting`
- RBAC Roles and bindings: `rbac-least-privilege`
- Choosing request/limit numbers: `resource-sizing` (this skill only says they are missing)
- Rollout strategy, PDBs and rollback safety: `rollout-and-rollback`
- Image CVEs: use a scanner (Trivy, Grype); admission enforcement: Kyverno, Gatekeeper, PSA

## Workflow

1. **Collect the manifests as they will be applied.** Lint rendered output, not templates:
   ```bash
   helm template my-release ./chart -f values-prod.yaml > /tmp/rendered.yaml
   kustomize build overlays/prod > /tmp/rendered.yaml      # or: kubectl kustomize overlays/prod
   kubectl get deploy,sts,ds,cronjob -n shop -o json > /tmp/live.json   # what is running now
   ```
2. **Run the linter.**
   ```bash
   python3 scripts/lint_manifests.py k8s/                       # files and directories
   python3 scripts/lint_manifests.py /tmp/rendered.yaml --min-severity medium
   helm template r ./chart | python3 scripts/lint_manifests.py - --fail-on high --json
   python3 scripts/lint_manifests.py --list-rules
   ```
   Exit 1 = findings at or above `--fail-on` (default `high`), 2 = unreadable input. The
   parser handles normal manifests; anchors/aliases are rejected with a clear error (convert
   with `kubectl apply --dry-run=client -o json` or `yq -o json` first).
3. **Triage by severity.**
   - `critical`: privileged, SYS_ADMIN/ALL capabilities, hostPath to `/`, `/etc`, the runtime
     socket or kubelet dirs. These equal root on the node. Fix or get an explicit, documented
     exception (node agents such as CNI or log shippers sometimes need them).
   - `high`: host namespaces, root user, Unconfined seccomp, secret literals, committed
     Secrets, removed apiVersions (these fail to apply on current clusters).
   - `medium`/`low`: restricted-profile gaps, probes, requests/limits, mutable tags.
   Rule meanings, why they matter and safe exceptions: [references/rules.md](references/rules.md).
4. **Propose fixes as a diff.** Use the hardened snippet in
   [references/hardened-pod.md](references/hardened-pod.md). Call out what each change can
   break: `readOnlyRootFilesystem` needs `emptyDir` for `/tmp` and caches, `runAsNonRoot`
   needs an image with a numeric non-root USER, dropping ALL breaks binding to ports < 1024.
5. **Accepted exceptions.** For a reviewed exception, annotate the object instead of
   disabling a rule globally, and write the reason in the PR:
   ```yaml
   metadata:
     annotations:
       kubernetes-skills/ignore: "host-path,host-namespace"   # node-exporter needs /proc and hostPID
   ```
6. **Secrets.** If `env-secret-literal` or `secret-in-manifest` fires, the value is in git
   history: tell the user to rotate it, then move it to a Secret manager (External Secrets,
   Sealed Secrets, SOPS). The linter never prints values; do not print them either.
7. **Verify** by re-running the linter, then a server-side dry run that the user runs:
   ```bash
   python3 scripts/lint_manifests.py k8s/ --fail-on medium
   kubectl apply --dry-run=server -f k8s/      # admission + PSA warnings, changes nothing
   ```
8. **CI.** Add `helm template ... | python3 scripts/lint_manifests.py - --fail-on high` as
   a required check; tighten to `medium` once the backlog is clean.

## Output

```
Manifest lint: 12 objects - 2 critical, 4 high, 9 medium, 6 low

CRITICAL privileged            Deployment/shop/legacy[app]    -> remove; needs only /dev/ttyUSB0
CRITICAL host-path-sensitive   Deployment/shop/legacy         -> /var/run/docker.sock: remove
HIGH     env-secret-literal    Deployment/shop/api[api]       -> secretKeyRef; rotate API_TOKEN
HIGH     deprecated-api        Ingress/legacy                 -> networking.k8s.io/v1
MEDIUM   run-as-non-root-missing / capabilities-not-dropped / seccomp-missing (5 workloads)

Patch for Deployment/shop/api: <yaml diff>
Exceptions to confirm: node-exporter hostPID + /proc mount (annotation added)
```
