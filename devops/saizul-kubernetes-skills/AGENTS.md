# AGENTS.md

Guidance for Codex CLI and other coding agents that use or work on this repository.

## Using the skills

The skills live in `skills/<name>/SKILL.md` and follow the Agent Skills format. Codex
discovers them when they are copied to `~/.agents/skills/` or `.agents/skills/` (see
README "Install"). If you are reading this file inside the repository instead:

1. Pick the skill whose `description` matches the user's request:

   | Request is about | Skill |
   | --- | --- |
   | reviewing or hardening manifests, securityContext, Pod Security, rendered Helm/Kustomize output | `manifest-security-lint` |
   | CrashLoopBackOff, OOMKilled, ImagePullBackOff, Pending, not Ready, evicted, stuck pods | `pod-troubleshooting` |
   | requests, limits, QoS, CPU throttling, cost, `kubectl top` | `resource-sizing` |
   | writing or reviewing a Helm chart, values.yaml, `helm lint`/`helm template` errors | `helm-chart-authoring` |
   | zero-downtime deploys, stuck rollouts, `rollout undo`, PDBs, revision history | `rollout-and-rollback` |
   | Roles, bindings, service account permissions, Forbidden errors, cluster-admin cleanup | `rbac-least-privilege` |
   | "which kubectl commands", on-call cheatsheets, runbook snippets | `kubectl-cheatsheet` |
   | Kustomize bases/overlays, `kustomization.yaml`, `kustomize build` errors | `kustomize-overlays` |

2. Read that `SKILL.md` completely and follow its Workflow section in order.
3. Paths such as `scripts/x.py` and `references/y.md` are relative to the skill folder.
   `${CLAUDE_SKILL_DIR}` in the text means that folder; Codex does not expand it.
4. Read files in `references/` only when a workflow step points to them.

## Safety rules (apply to every skill)

- Confirm the kube context and namespace (`kubectl config current-context`) before running
  anything against a cluster, and say which one you are using.
- The scripts are offline and read files or stdin. Cluster commands you run yourself must
  be read-only (`get`, `describe`, `logs`, `top`, `auth can-i`, `diff`, `--dry-run=server`)
  unless the user explicitly approves a change. Show the exact command first for `apply`,
  `delete`, `patch`, `scale`, `rollout undo/restart`, `drain`, `cordon`, `exec`, `debug`,
  `helm install/upgrade/rollback` and any RBAC change.
- Never print, paste or commit secret values: Secret data, literal env values, Helm values
  such as passwords, Kustomize generator literals. Do not run `kubectl get secret -o yaml`.
  The scripts show names and keys only; keep it that way when summarising.
- When a secret was committed or exposed, tell the user to rotate it; deleting it from the
  manifest is not enough.
- Force deletes, finalizer removal and removing RBAC bindings can break production or
  orphan resources: explain the risk and get a yes first.

## Working on this repository

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
python tools/validate_skills.py   # frontmatter, sections, links, marketplace listing
ruff check . && ruff format --check .
pytest
```

- Scripts: Python 3.8+ standard library only, `#!/usr/bin/env python3`, `argparse` with
  `--help`, `--json` where output is structured, exit 0/1/2 (ok / findings / error).
- Scripts stay standalone (one file each) so a single skill folder can be copied on its
  own. Scripts that read YAML embed the same mini YAML parser between the
  `# --- begin mini-yaml` and `# --- end mini-yaml ---` markers;
  `tests/test_mini_yaml.py` fails if the copies differ, so change it everywhere at once.
- Every script needs tests in `tests/test_<skill_with_underscores>.py`. Fixtures live in
  `tests/fixtures/<area>/`. Use `example.com`, `ghcr.io/example/...` and obviously fake
  secrets built so that secret scanners do not match them.
- SKILL.md descriptions must not contain a colon followed by a space or a space followed
  by `#` (the validator rejects them because YAML can misparse them).
- Keep each `SKILL.md` under 400 lines; move detail to `references/`.
- A new skill must be added to `.claude-plugin/marketplace.json` (`plugins[0].skills`), the
  README table, the table above, the bug report dropdown and `CHANGELOG.md`. The validator
  enforces the manifest.
