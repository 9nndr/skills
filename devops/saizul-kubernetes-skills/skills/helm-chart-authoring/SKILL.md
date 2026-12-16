---
name: helm-chart-authoring
description: Write and review Helm 3 charts that are easy to install, upgrade and override. Covers Chart.yaml (apiVersion v2, SemVer version, quoted appVersion, dependencies and Chart.lock), values.yaml design and values.schema.json, _helpers.tpl (fullname truncated to 63, standard app.kubernetes.io labels, selector labels), templates (nindent, required, default, tpl, checksum annotations for config rollouts), NOTES.txt, chart tests and helm lint/template/upgrade workflows. An offline script checks a chart directory for undefined or unused values, hard-coded namespaces and images, toYaml without nindent, removed apiVersions, lookup, default secrets in values and missing schema or helpers. Use when the user creates a new Helm chart, converts manifests to a chart, reviews or refactors a chart, asks how to structure values.yaml, or hits helm lint, helm template or helm upgrade errors.
license: MIT
compatibility: Python 3.8+ standard library only for the checker. Helm 3 for the commands (helm lint, helm template); no cluster needed until install.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Helm chart authoring

A good chart renders valid YAML for every documented value combination, upgrades without
recreating what it should not, and lets users override everything they need without
forking. Render and lint locally; installing is the user's step.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Create a Helm chart for this app", "turn these manifests into a chart"
- Reviewing a chart PR, cleaning up values.yaml, adding a values schema
- `helm lint` / `helm template` errors (`nil pointer evaluating interface`, `mapping values
  are not allowed`, `YAML parse error on templates/...`)
- Upgrades that restart nothing after a ConfigMap change, or recreate PVCs/Secrets

## When not to use

- Security review of what the chart renders: render it, then `manifest-security-lint`
- Overlays per environment without templating: `kustomize-overlays`
- Operating releases (helm rollback on a live cluster): `rollout-and-rollback` for the
  workload view; `helm history`/`helm rollback` are listed in the reference
- Publishing to an OCI registry or chart repo in CI: out of scope beyond the commands listed

## Workflow

1. **Scaffold or inspect.** New chart: `helm create NAME` gives a working baseline; then
   remove what is not needed (ingress, hpa, serviceaccount) rather than leaving dead values.
   Existing chart: read `Chart.yaml`, `values.yaml`, `templates/_helpers.tpl` first.
2. **Run the offline checker.**
   ```bash
   python3 scripts/chart_lint.py charts/NAME
   python3 scripts/chart_lint.py charts/NAME --json --fail-on medium
   ```
   Exit 1 = findings at or above `--fail-on` (default `high`). It complements, not replaces,
   `helm lint` (which fully parses templates).
3. **Render and lint with Helm** (no cluster access needed):
   ```bash
   helm lint charts/NAME --strict
   helm template test charts/NAME > /tmp/default.yaml
   helm template test charts/NAME -f charts/NAME/ci/prod-values.yaml > /tmp/prod.yaml
   ```
   Render every values file in `ci/` and an all-features-on file; YAML that renders with
   defaults but breaks with `ingress.enabled=true` is the most common chart bug.
4. **Fix with the patterns** in [references/patterns.md](references/patterns.md):
   helpers and labels, image tag defaulting to `.Chart.AppVersion`, `toYaml | nindent`,
   `required` for mandatory values, `checksum/config` annotations so pods roll on config
   changes, `existingSecret` instead of secrets in values, immutable selector labels.
   Values design rules: [references/values-design.md](references/values-design.md).
5. **Bump the chart version** on every change (SemVer: patch for fixes, minor for new
   values, major for breaking renames or selector changes) and update `appVersion` when the
   default image changes.
6. **Check the rendered output** with `manifest-security-lint` and, if the user has a
   cluster, a server-side dry run they run themselves:
   ```bash
   helm template test charts/NAME | python3 ../manifest-security-lint/scripts/lint_manifests.py -
   helm upgrade --install test charts/NAME -n NS --dry-run=server     # needs cluster access
   ```
   Installing or upgrading a real release is a change: show the command and wait for a yes.

## Output

```
Chart web 0.3.1 (app 1.4.2): 0 high, 3 medium, 2 low

MEDIUM values-undefined       templates/deployment.yaml:31  .Values.podAnnotations not in values.yaml
MEDIUM toyaml-without-indent  templates/deployment.yaml:44  {{ toYaml .Values.tolerations }}
MEDIUM hardcoded-namespace    templates/configmap.yaml:5    namespace: production
LOW    fullname-not-truncated templates/_helpers.tpl
helm lint --strict: OK; helm template with ci/*.yaml: OK (3 files)

Changes: <diff>, Chart.yaml version 0.3.1 -> 0.3.2
```
