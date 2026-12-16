---
name: kustomize-overlays
description: Structure and review Kustomize bases, overlays and components for multiple environments (dev, staging, prod). An offline script scaffolds a hardened base plus overlays (namespace, labels, images, replica patches; dry run by default) and checks a tree of kustomization.yaml files for missing resources and patches, files outside the kustomization root that the load restrictor rejects, directories without a kustomization, deprecated fields (bases, patchesStrategicMerge, patchesJson6902, commonLabels, vars, imageTags), unpinned remote bases, latest image tags and production images without digests, secretGenerator literals, disableNameSuffixHash, duplicate resources and overlays without a namespace. Covers patches (strategic merge and JSON 6902), images, replacements, components, configMapGenerator and kustomize build diffs between environments. Use when the user sets up per-environment manifests with Kustomize, reviews or migrates kustomization.yaml files, hits kustomize build errors, or asks Helm vs Kustomize.
license: MIT
compatibility: Python 3.8+ standard library only for the checker. kustomize or kubectl 1.27+ (kubectl kustomize) to build.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Kustomize overlays

One base with the shared manifests, one small overlay per environment that only states
what differs. Overlays should read like a diff; if they copy whole manifests, the base is
wrong. Build and diff locally; applying is the user's step.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Set up dev/staging/prod manifests", "convert copy-pasted YAML per env to Kustomize"
- Reviewing `kustomization.yaml` changes, migrating deprecated fields
- `kustomize build` errors: `accumulating resources`, `must be a directory to be a root`,
  `security; file ... is not in or below ...`, `no matches for Id ...`
- Choosing Helm vs Kustomize, or using both (helm template piped into a Kustomize overlay)

## When not to use

- Packaging an app for other teams to install with options: `helm-chart-authoring`
- Security review of the built output: build it, then `manifest-security-lint`
- Argo CD / Flux application setup: they build Kustomize the same way; GitOps specifics are out of scope

## Workflow

1. **Inspect or scaffold.** Existing tree: list every `kustomization.yaml` and how overlays
   reference bases. New app:
   ```bash
   python3 scripts/kustomize_check.py scaffold --app web --image ghcr.io/example/web --envs dev,staging,prod
   python3 scripts/kustomize_check.py scaffold --app web --image ghcr.io/example/web --out deploy --write
   ```
   Without `--write` it only prints. With `--write` it refuses to overwrite existing files
   unless `--force` (ask the user before using it).
2. **Check the tree.**
   ```bash
   python3 scripts/kustomize_check.py check deploy/
   python3 scripts/kustomize_check.py check deploy/ --json --fail-on medium
   ```
   Exit 1 = findings at or above `--fail-on` (default `high`), 2 = unreadable tree.
3. **Fix structure problems first** (`missing-resource`, `missing-patch`,
   `dir-without-kustomization`, `file-outside-root`): they fail `kustomize build`. A file in a
   sibling folder cannot be listed directly; turn that folder into a base (add a
   kustomization.yaml) or a component and reference the directory.
4. **Migrate deprecated fields** with `kustomize edit fix` (run in each directory; it rewrites
   files, so show the diff) or by hand using the mapping in
   [references/kustomize.md](references/kustomize.md).
5. **Build and diff every overlay** (read-only):
   ```bash
   kubectl kustomize deploy/overlays/staging > /tmp/staging.yaml
   kubectl kustomize deploy/overlays/prod > /tmp/prod.yaml
   diff -u /tmp/staging.yaml /tmp/prod.yaml        # should show only intended differences
   kubectl diff -k deploy/overlays/prod            # against the cluster; needs access
   ```
6. **Lint the built output** with `manifest-security-lint`, then hand over. Applying
   (`kubectl apply -k`) is a change: show the command and wait for a yes.

## Output

```
Kustomize check: 4 kustomizations - 2 high, 3 medium, 1 low

HIGH   file-outside-root   overlays/prod   ../../shared/configmap.yaml -> make shared/ a component
HIGH   secret-literals     overlays/prod   secretGenerator db literals (password) -> External Secrets
MEDIUM deprecated-field    base            patchesStrategicMerge, commonLabels -> patches, labels
LOW    prod-image-no-digest overlays/prod  ghcr.io/example/web newTag 2.3.1 -> pin digest

Build: dev OK, staging OK, prod OK; staging vs prod diff: replicas 2->3, namespace, image tag
```
