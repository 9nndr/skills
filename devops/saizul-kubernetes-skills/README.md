# kubernetes-skills

[![CI](https://github.com/saizul/kubernetes-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/saizul/kubernetes-skills/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/saizul/kubernetes-skills?sort=semver)](https://github.com/saizul/kubernetes-skills/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/saizul/kubernetes-skills?style=social)](https://github.com/saizul/kubernetes-skills/stargazers)

**Agent Skills that help Claude Code and Codex write, review, debug and operate Kubernetes workloads - with tested offline scripts that read your manifests and saved `kubectl -o json` output instead of guessing.**

Eight skills for the Kubernetes work developers and ops people do every week: reviewing
manifests before they ship, figuring out why a pod is in CrashLoopBackOff or Pending,
picking requests and limits from real usage, writing a Helm chart that upgrades cleanly,
rolling out (and back) without downtime, cutting RBAC down to what is needed, handing
someone the right kubectl commands, and keeping Kustomize overlays tidy.

- **Deterministic checks.** Linters and auditors report findings with rule ids, fixes,
  JSON output and CI-friendly exit codes. A small standard-library YAML parser is built
  into each script, so there is nothing to install: no PyYAML, no kubectl plugins.
- **Offline and safe by default.** Scripts never contact a cluster. They read files or
  stdin (`kubectl get ... -o json`, `helm template`, `kustomize build`). The skills tell
  the agent to confirm the kube context and to ask before any command that changes the
  cluster (`apply`, `rollout undo`, `delete`, `drain`).
- **No secrets in output.** Secret values in manifests, env vars, Helm values and
  Kustomize generators are reported by name only.
- **Tested.** 200+ tests with realistic fixtures (multi-document manifests, `kubectl get
  -o json` Lists for pods, events, RBAC and rollout status, `kubectl top` output, Helm
  charts and Kustomize trees), run on Python 3.11-3.13 in CI.

## Skills

| Skill | What it does | Try asking |
| --- | --- | --- |
| [manifest-security-lint](skills/manifest-security-lint/SKILL.md) | Lints manifests or rendered Helm/Kustomize output: privileged, host namespaces, hostPath and runtime sockets, capabilities, root, seccomp, read-only rootfs, latest tags, requests/limits, probes, secret literals, exposed Services, removed apiVersions | "Review the manifests in k8s/ before we go live" |
| [pod-troubleshooting](skills/pod-troubleshooting/SKILL.md) | Runbook plus a classifier for `kubectl get pods -o json`: CrashLoopBackOff with exit code meaning, OOMKilled, ImagePullBackOff, config errors, Pending reasons, not Ready, evicted, stuck Terminating | "Why is my api pod in CrashLoopBackOff?" |
| [resource-sizing](skills/resource-sizing/SKILL.md) | Recommends requests and limits from `kubectl top pod --containers` samples or a Prometheus CSV, flags OOM risk and waste, explains QoS and CPU limits | "What requests and limits should the worker have?" |
| [helm-chart-authoring](skills/helm-chart-authoring/SKILL.md) | Chart patterns (helpers, labels, nindent, required, checksum annotations, existingSecret) and a checker for Chart.yaml, values, schema and templates | "Turn these manifests into a Helm chart" |
| [rollout-and-rollback](skills/rollout-and-rollback/SKILL.md) | Reviews rollout settings (surge/unavailable, readiness, revision history, PDBs) and reads rollout status: complete, progressing, paused, stalled, degraded, with the rollback to propose | "The deploy is stuck, should we roll back?" |
| [rbac-least-privilege](skills/rbac-least-privilege/SKILL.md) | Audits Roles and bindings: wildcards, secrets, exec, escalate/bind/impersonate, nodes/proxy, cluster-admin and broad groups; minimal Role templates and `auth can-i` checks | "Our CI service account is cluster-admin, fix that" |
| [kubectl-cheatsheet](skills/kubectl-cheatsheet/SKILL.md) | Generates a cheatsheet for one workload with context, namespace, container and selector filled in, quoted, and non-read-only commands marked | "Give on-call the kubectl commands for the web deployment" |
| [kustomize-overlays](skills/kustomize-overlays/SKILL.md) | Scaffolds base + overlays and checks kustomization trees: missing files, load restrictor, deprecated fields, unpinned remotes, secret literals, namespaces | "Set up dev, staging and prod overlays for this app" |

## Install

### Claude Code: plugin marketplace (recommended)

```text
/plugin marketplace add saizul/kubernetes-skills
/plugin install kubernetes-skills@kubernetes-skills
```

Or from your shell:

```bash
claude plugin marketplace add saizul/kubernetes-skills
claude plugin install kubernetes-skills@kubernetes-skills
```

Plugin skills are namespaced, e.g. `/kubernetes-skills:pod-troubleshooting`. Claude also
picks them up automatically when your request matches a skill's description. Update later
with `/plugin marketplace update kubernetes-skills`.

### Claude Code: copy the skills

```bash
git clone https://github.com/saizul/kubernetes-skills.git
# all projects (personal skills)
mkdir -p ~/.claude/skills && cp -r kubernetes-skills/skills/* ~/.claude/skills/
# or just one project
mkdir -p .claude/skills && cp -r kubernetes-skills/skills/manifest-security-lint .claude/skills/
```

Each release also has one zip per skill and an all-skills zip under
[Releases](https://github.com/saizul/kubernetes-skills/releases).

### Codex CLI

Codex reads skills from `~/.agents/skills` (all repositories) and `.agents/skills` in a
repository (from the current directory up to the repository root):

```bash
git clone https://github.com/saizul/kubernetes-skills.git
mkdir -p ~/.agents/skills && cp -r kubernetes-skills/skills/* ~/.agents/skills/
# or per repository
mkdir -p .agents/skills && cp -r kubernetes-skills/skills/pod-troubleshooting .agents/skills/
```

Codex also ships a `$skill-installer` skill that can install skills from a GitHub
repository; ask it to install from `saizul/kubernetes-skills`. Skill locations and the
installer are described in the [Codex skills documentation](https://developers.openai.com/codex/skills);
check it if your Codex version behaves differently. [AGENTS.md](AGENTS.md) explains how
Codex and other agents should use these skills.

### Any other agent

The skills follow the open [Agent Skills format](https://agentskills.io/specification):
a folder with `SKILL.md` (YAML frontmatter + instructions), `scripts/` and `references/`.
Point your agent at the folder, or run the scripts yourself; every script has `--help`.

## Usage examples

```text
> Review the chart output before we deploy to prod.
  (helm template | lint_manifests.py: a sidecar with privileged: true, hostPath to
   /var/run/docker.sock, API_TOKEN set as a literal env value, no seccomp; proposes a
   hardened securityContext diff and asks to rotate the token.)

> Half the pods in shop are broken.
  (diagnose_pods.py on kubectl get pods/events -o json: api exits 1 every 30s (reads
   the previous logs: wrong DB_HOST), worker is OOMKilled at 512Mi, db-0 Pending on an
   unbound PVC with a missing StorageClass; fixes proposed, nothing applied.)

> Our CI deployer is cluster-admin. Make it least privilege.
  (rbac_audit.py: full wildcard ClusterRole bound cluster-wide; writes a namespaced
   deployer Role + RoleBindings, verifies with kubectl auth can-i, then proposes removing
   the old binding.)
```

Run the scripts directly too:

```bash
python3 skills/manifest-security-lint/scripts/lint_manifests.py k8s/ --fail-on high
kubectl get pods -n shop -o json | python3 skills/pod-troubleshooting/scripts/diagnose_pods.py -
python3 skills/resource-sizing/scripts/size_resources.py --usage top.txt k8s/
python3 skills/helm-chart-authoring/scripts/chart_lint.py charts/web
python3 skills/rollout-and-rollback/scripts/rollout_check.py spec k8s/
kubectl get deploy -n shop -o json | python3 skills/rollout-and-rollback/scripts/rollout_check.py status -
python3 skills/rbac-least-privilege/scripts/rbac_audit.py rbac.json --fail-on critical
python3 skills/kubectl-cheatsheet/scripts/gen_cheatsheet.py -n shop --name web -c app
python3 skills/kustomize-overlays/scripts/kustomize_check.py check deploy/
```

## How skills work

At startup the agent loads only each skill's `name` and `description` (about 100 tokens
each). When your request matches a description, it reads that skill's `SKILL.md`: the
workflow, decision points and safety rules. Longer material lives in `references/` and is
read only when a step needs it. Scripts run as normal commands, so their output is exact
and repeatable.

```
skills/<skill-name>/
  SKILL.md          frontmatter (name, description) + workflow
  scripts/          standalone Python 3 helpers (stdlib only, --help, --json)
  references/       runbooks, rule explanations, templates
```

## FAQ

**Do the scripts need cluster access or kubectl?**
No. They read files or stdin. The skills tell the agent which read-only `kubectl` command
produces the input, and you (or the agent, with your permission) run it.

**Do I need PyYAML?**
No. Each script embeds a small YAML parser that covers what manifests use (maps, lists,
quoted and block scalars, flow collections, multiple documents). It rejects anchors and
aliases with a clear error; convert such files with `kubectl apply --dry-run=client -o json`
or `yq -o json` first. JSON from `kubectl get -o json` is always supported.

**Does this replace kube-linter, Polaris, kube-score, Kyverno or `helm lint`?**
No. The linters here are focused and explain each finding so an agent can act on it, and
they work anywhere Python runs. Use admission policies (Pod Security Admission, Kyverno,
Gatekeeper) to enforce rules in the cluster and `helm lint` for full template parsing.

**Will the agent change my cluster?**
The skills say no, not without asking: every workflow stops before `apply`, `delete`,
`rollout undo`, `drain` or RBAC changes, shows the exact command and waits for your yes.
Check your agent's permission settings too.

**Is it safe to give an agent `kubectl get -o json` output?**
Pod specs can contain literal env values; Secrets contain everything. Save output to a
file and let the scripts read it: findings name variables and keys, never values. Do not
export Secrets.

**Can I use the checks in CI?**
Yes: every checker supports `--json` and exits 1 on findings (`--fail-on` to tune).

## Roadmap

Ideas for new skills (great first contributions; see [CONTRIBUTING.md](CONTRIBUTING.md)):

- `network-policy-builder` - generate default-deny and per-app NetworkPolicies from Services and labels, and explain why traffic is blocked
- `hpa-tuning` - review HorizontalPodAutoscaler targets, behaviour and min/max against usage samples
- `probe-design` - liveness, readiness and startup probes per framework, with a checker for dangerous probes
- `cluster-upgrade-prep` - find removed APIs, PDBs that block drains and version skew before a minor upgrade
- `ingress-and-gateway` - Ingress to Gateway API migration with TLS and path rules
- `secrets-management` - External Secrets, Sealed Secrets and SOPS setups with rotation runbooks
- `job-and-cronjob-patterns` - backoffLimit, activeDeadlineSeconds, concurrencyPolicy and TTL review
- `pvc-and-storage` - StorageClass choice, volume expansion, snapshot and restore runbooks

## Contributing

Contributions are welcome: new checks, new skills, fixtures from real clusters (redacted),
fixes and better docs. Read [CONTRIBUTING.md](CONTRIBUTING.md) for the skill template, the
quality bar and how to run the validator and tests:

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
python tools/validate_skills.py && ruff check . && ruff format --check . && pytest
```

Please follow the [Code of Conduct](CODE_OF_CONDUCT.md) and report security issues
privately as described in [SECURITY.md](SECURITY.md).

Kubernetes is a registered trademark of The Linux Foundation. Helm is a CNCF project.
This project is independent and not affiliated with either.

## License

[MIT](LICENSE) (c) Saizul Amin
