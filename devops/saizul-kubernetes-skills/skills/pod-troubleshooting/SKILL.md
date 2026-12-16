---
name: pod-troubleshooting
description: Runbook for broken Kubernetes pods. Diagnoses CrashLoopBackOff (with exit code meaning such as 1, 127, 137, 139, 143), OOMKilled, ImagePullBackOff and ErrImagePull (auth, missing tag, wrong architecture), CreateContainerConfigError, Pending and Unschedulable pods (insufficient cpu/memory, taints, node affinity, unbound PVCs, topology spread), Running but not Ready, evictions, init containers and pods stuck Terminating or ContainerCreating. An offline script reads saved kubectl get pods -o json (plus optional events) and prints the cause, evidence and the next read-only kubectl commands for each pod. Use when the user says a pod is crashing, restarting, pending, not ready, stuck, evicted or OOMKilled, pastes kubectl describe or get pods output, or asks why a deployment has no healthy pods.
license: MIT
compatibility: Python 3.8+ standard library only. Reads saved kubectl output; the agent runs only read-only kubectl commands unless the user approves a change.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Pod troubleshooting

Find out why pods are unhealthy from evidence (status, events, previous logs), fix the
cause, and never "fix" a crash by deleting pods in a loop. Everything up to the fix is
read-only.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- `CrashLoopBackOff`, `OOMKilled`, `ImagePullBackOff`, `ErrImagePull`, `CreateContainerConfigError`
- Pods `Pending`, `0/3 nodes are available`, `ContainerCreating` for minutes, `Init:Error`
- `Running` but `0/1 READY`, Service has no endpoints, pods `Evicted` or stuck `Terminating`
- "Why is my deployment not coming up?"

## When not to use

- Rollout stuck but pods are healthy (paused, progress deadline): `rollout-and-rollback`
- Choosing new memory/CPU numbers after an OOM: `resource-sizing`
- "Forbidden" errors from the app calling the API: `rbac-least-privilege`
- Node-level outages (NotReady nodes, kubelet down): node/cluster operations, out of scope
- Application bugs once the logs show the stack trace: debug the app

## Workflow

1. **Confirm the target.** Ask for (or detect) the kube context and namespace. Run
   `kubectl config current-context` and repeat it to the user before anything else;
   do not guess production vs staging.
2. **Snapshot state (read-only).**
   ```bash
   kubectl get pods -n NS -o wide
   kubectl get pods -n NS -o json > pods.json
   kubectl get events -n NS -o json > events.json
   ```
3. **Classify every unhealthy pod.**
   ```bash
   python3 scripts/diagnose_pods.py pods.json --events events.json
   python3 scripts/diagnose_pods.py pods.json --namespace NS --json
   ```
   Exit 1 = problems found. Each problem has a category, cause, evidence and the next
   commands, already filled in with the pod, namespace and container.
4. **Read the evidence the script points to.** Usually one of:
   ```bash
   kubectl logs POD -n NS -c CONTAINER --previous --tail=200   # the crash, not the restart
   kubectl describe pod POD -n NS                               # Events section at the bottom
   ```
5. **Decide using the category.** Full decision trees with commands:
   [references/runbook.md](references/runbook.md). Short version:
   - `crashloop`: exit 1 = app error in logs; 127/126 = command or binary wrong; 139 =
     segfault or wrong architecture; 137 without OOMKilled = liveness probe kill or
     preStop/termination timeout; 0 = the process exits (wrong command, a one-shot script).
   - `oomkilled`: compare peak memory with the limit (`resource-sizing`); raise the limit or
     fix the leak; for JVM/Node set heap below the limit.
   - `image-pull`: verify the tag exists, the pull secret is attached to the service account
     or pod, and the image has the node's architecture.
   - `config-error`: the ConfigMap/Secret or key named in the message is missing.
   - Pending (`insufficient-resources`, `taints`, `node-affinity`, `pvc`...): read the full
     scheduler message; it lists every reason with node counts.
   - `not-ready`: probe path/port/timing; slow starters need a `startupProbe`.
6. **Propose the fix** as a manifest diff or a single command, with what it changes and how
   to undo it. Wait for confirmation before any change (`kubectl apply`, `rollout restart`,
   `delete pod`, `patch`, `scale`). Never remove finalizers or `--force --grace-period=0`
   delete without explaining the risk (orphaned volumes or cloud resources) and getting a yes.
7. **Verify** after the user applies it:
   ```bash
   kubectl get pods -n NS -w        # until Running and READY, restarts stop increasing
   kubectl get pods -n NS -o json | python3 scripts/diagnose_pods.py -
   ```

## Output

```
Context prod-eu, namespace shop: 14 pods, 11 healthy, 3 with problems

api-7c9d8b6f4-qwh7n [app]  CrashLoopBackOff, exit 1, 12 restarts
  logs --previous: "Error: connect ECONNREFUSED 10.0.3.12:5432"  -> DB_HOST points at old service
  fix: set DB_HOST=postgres.shop.svc (diff below), then watch the rollout
worker-5b7d9c8f6-m4n8z    OOMKilled at 512Mi limit, peak 498Mi before kill
  fix: limit 768Mi and request 640Mi (see resource-sizing), investigate growth
db-0                       Pending: unbound PersistentVolumeClaim data-db-0
  next: kubectl describe pvc data-db-0 -n shop  (StorageClass "fast" does not exist)
```
