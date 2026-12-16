# Security Policy

## Supported versions

| Version | Supported |
| --- | --- |
| 0.1.x | yes |

## What counts as a vulnerability

These skills are run by AI agents against real clusters, so unsafe guidance is treated
like a code vulnerability:

- A script that prints a secret value (Secret data, literal env values, Helm values,
  Kustomize generator literals) instead of only its name or key
- A script that contacts a cluster or the network, or writes outside the files it was
  asked to write
- Command or code injection: a crafted manifest, JSON file or argument that makes a script
  execute something, or makes a generated kubectl command do something other than intended
- A `SKILL.md` workflow that tells the agent to apply, delete, drain, roll back, exec into
  pods, force-delete or change RBAC without asking the user first
- Security advice that is wrong in a way that leaves users exposed, e.g. calling a
  ClusterRole with `pods/exec` or `secrets` list safe

A check that misses a problem (false negative) is a normal bug: please open an issue.

## Reporting

Please **do not** open a public issue. Use
[GitHub private vulnerability reporting](https://github.com/saizul/kubernetes-skills/security/advisories/new)
with the affected skill, version, impact and steps to reproduce. Remove real cluster
names, hostnames, registry names and secrets from examples.

You will get an answer within 5 working days. Fixes are released as soon as possible and
credited in the changelog unless you prefer otherwise.

Vulnerabilities in Kubernetes, Helm or Kustomize themselves should go to those projects.
