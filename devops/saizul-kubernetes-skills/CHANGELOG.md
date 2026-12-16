# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] - 2026-11-29

### Added

- `manifest-security-lint`: `lint_manifests.py` (privileged, host namespaces, hostPath and
  runtime sockets, dangerous and added capabilities, drop ALL, allowPrivilegeEscalation,
  root and runAsNonRoot, seccomp, read-only rootfs, mutable image tags, requests, memory
  limits, probes, secret env literals, committed Secrets, exposed Services, removed
  apiVersions, default namespace and service account, per-object ignore annotation), rule
  reference and hardened pod template.
- `pod-troubleshooting`: `diagnose_pods.py` for `kubectl get pods -o json` and events
  (CrashLoopBackOff with exit codes, OOMKilled, image pull causes, config errors, Pending
  reasons, not Ready, evictions, init containers, ContainerCreating, stuck Terminating) and
  a full runbook.
- `resource-sizing`: `size_resources.py` (kubectl top and CSV input, p95 CPU and peak
  memory recommendations, QoS classes, under/over-provisioning and OOM risk flags,
  resources patches) and a sizing reference with Prometheus queries.
- `helm-chart-authoring`: `chart_lint.py` (Chart.yaml, values, schema, helpers, templates)
  plus template patterns and values design guides.
- `rollout-and-rollback`: `rollout_check.py` with `spec` (strategy, readiness, revision
  history, PDBs, tags) and `status` (complete, progressing, paused, stalled, degraded)
  modes and a strategies reference.
- `rbac-least-privilege`: `rbac_audit.py` (wildcards, secrets, exec, escalation verbs,
  tokens, nodes/proxy, webhooks, powerful role bindings, broad subjects, default service
  accounts) with risky-permission reference and least-privilege templates.
- `kubectl-cheatsheet`: `gen_cheatsheet.py` (14 topics, quoted commands, read-only marking,
  Markdown and JSON) and a one-liner reference.
- `kustomize-overlays`: `kustomize_check.py` with `check` (structure, load restrictor,
  deprecated fields, remote pinning, images, secret generators) and `scaffold` modes, and
  a Kustomize reference.
- Embedded standard-library YAML parser shared by all scripts, Claude Code plugin
  marketplace manifest, `tools/validate_skills.py` (including the YAML-safe description
  rule), CI and release workflows.

[Unreleased]: https://github.com/saizul/kubernetes-skills/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/saizul/kubernetes-skills/releases/tag/v0.1.0
