---
name: kubectl-cheatsheet
description: Generate a kubectl troubleshooting cheatsheet tailored to one workload, with the real context, namespace, kind, name, container and label selector filled in and safely quoted. Covers overview, describe, events, logs (previous, all pods, timestamps), exec, ephemeral debug containers and kubectl debug node, Services, EndpointSlices, DNS and port-forward, rollout status/history/undo, kubectl top and requests/limits/QoS, scheduling (taints, affinity, allocatable), PVCs and StorageClasses, ConfigMaps and Secret key names without values, kubectl auth can-i and node pressure, drain and cordon. Every command is marked when it is not read-only, with a --read-only mode, Markdown or JSON output. Use when the user asks for kubectl commands to debug or inspect a deployment, pod, StatefulSet, Job or Service, wants an on-call or incident cheatsheet, a runbook snippet for a README, or asks how to see logs, events, resource usage or permissions with kubectl.
license: MIT
compatibility: Python 3.8+ standard library only. Generates text; runs nothing.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# kubectl cheatsheet generator

Give people commands they can paste: right namespace, right context, right container,
quoted, and clearly marked when a command changes something. Generated, not typed from
memory, so typos do not reach an incident channel.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Give me the kubectl commands to debug `web` in `shop`"
- On-call runbooks, README "Operations" sections, incident channel snippets
- Onboarding someone to a service's Kubernetes setup
- The user asks how to see logs, events, usage, rollout history or permissions

## When not to use

- Diagnosing saved pod state: `pod-troubleshooting` (it prints commands per problem)
- Rollout decisions: `rollout-and-rollback`
- General kubectl reference unrelated to a workload: link the official kubectl docs

## Workflow

1. **Collect the target**: kube context, namespace, kind (`deployment`, `statefulset`,
   `daemonset`, `job`, `cronjob`, `pod`, `service`), name, main container, label selector
   (`kubectl get deploy NAME -n NS -o jsonpath='{.spec.selector.matchLabels}'`), and the
   service account if RBAC checks are needed. Ask rather than guess the context.
2. **Generate.**
   ```bash
   python3 scripts/gen_cheatsheet.py --context prod-eu -n shop -k deployment --name web \
     -c app -l app.kubernetes.io/name=web
   python3 scripts/gen_cheatsheet.py -n shop --name web --topics logs,events,rollout
   python3 scripts/gen_cheatsheet.py -n shop --name web --read-only --format json
   python3 scripts/gen_cheatsheet.py --list-topics
   ```
   Names are validated as Kubernetes names and every value is shell-quoted; invalid input
   exits 2.
3. **Tailor it.** Remove topics that do not apply (no PVCs, no Service), and replace
   placeholders (POD, NODE, SERVICE, N) when the values are known. For incident use, put
   `overview`, `events`, `logs`, `rollout` first.
4. **Keep the markers.** Commands labelled **not read-only** (exec, debug, rollout
   restart/undo, cordon, drain, run) need a confirmed reason; do not run them on the
   user's behalf without a yes. `--read-only` removes them entirely for shared runbooks.
5. **Deliver** as Markdown (README, wiki, chat) or JSON (for a bot or a docs generator).
   More one-liners by topic: [references/one-liners.md](references/one-liners.md).

## Output

````
# kubectl cheatsheet: deployment/web (container app) in namespace shop
Context: `prod-eu`

## Logs: Container logs (current, previous, all pods)
Logs of the previous (crashed) container
```bash
kubectl --context prod-eu logs POD -n shop -c app --previous --tail=200
```
## Rollout: Rollout status, history, restart and undo
Roll back to the previous revision - **not read-only**
```bash
kubectl --context prod-eu rollout undo deployment/web -n shop
```
````
