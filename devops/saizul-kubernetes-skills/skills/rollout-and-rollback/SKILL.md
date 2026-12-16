---
name: rollout-and-rollback
description: Ship Kubernetes changes safely and undo them fast. Reviews Deployment, StatefulSet and DaemonSet manifests for rollout risks (single replica, Recreate strategy, maxUnavailable that takes every pod down, maxSurge and maxUnavailable both 0, missing readinessProbe, revisionHistoryLimit 0, latest tags that make rollback a no-op, missing or drain-blocking PodDisruptionBudgets, minReadySeconds, long progress deadlines) and reads kubectl get -o json status to report each workload as complete, progressing, paused, stalled (ProgressDeadlineExceeded) or degraded with inspect commands and the rollback command to propose. Covers kubectl rollout status, history, undo, pause and resume, Helm rollback, canary with partitions and GitOps reverts. Use when the user plans a deploy, asks how to roll back, says a rollout is stuck or pods are mixed versions, sees ProgressDeadlineExceeded, or wants zero-downtime deployment settings.
license: MIT
compatibility: Python 3.8+ standard library only. Reads files or stdin; rollbacks are proposed, never executed by the script.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Rollout and rollback

A rollout is safe when bad pods are detected (readiness), cannot take everything down at
once (surge/unavailable, PDB), and can be reverted to a known image (revision history,
immutable tags). Review before the deploy; during an incident, read status first, then
roll back with the user's confirmation.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Make this deployment zero-downtime", "review our rollout settings"
- "The rollout is stuck", `ProgressDeadlineExceeded`, `Waiting for deployment ... rollout to finish`
- "Roll back to the previous version", "which revision is running?"
- Planning a canary or a StatefulSet upgrade with partitions

## When not to use

- Pods crash for an app or config reason: `pod-troubleshooting` (then come back for the rollback)
- Security review of the manifests: `manifest-security-lint`
- Resource numbers for the new version: `resource-sizing`
- Progressive delivery controllers (Argo Rollouts, Flagger) beyond the basics in the reference

## Workflow

1. **Before a deploy: review the spec.**
   ```bash
   python3 scripts/rollout_check.py spec k8s/                  # include PDB files
   helm template r ./chart | python3 scripts/rollout_check.py spec -
   ```
   Exit 1 = findings at or above `--fail-on` (default `high`). Fix `high` first:
   readinessProbe, `revisionHistoryLimit: 0`, `maxUnavailable` that resolves to all replicas.
2. **During or after a deploy: read status** (read-only):
   ```bash
   kubectl get deploy,sts,ds -n NS -o json > status.json
   python3 scripts/rollout_check.py status status.json
   kubectl rollout status deployment/NAME -n NS --timeout=120s
   ```
   States: `complete`, `progressing` (still rolling, or not observed yet), `paused`,
   `stalled` (ProgressDeadlineExceeded), `degraded` (Available=False). Exit 1 = not complete.
3. **Find out why it is not progressing** before rolling back: new pods failing readiness,
   crashlooping, Pending for capacity, or blocked by quota. Use the inspect commands the
   script prints, and `pod-troubleshooting` on the new ReplicaSet's pods.
4. **Decide: fix forward or roll back.** Roll back when users are affected and the fix is
   not a one-line config change. Show exactly what will happen:
   ```bash
   kubectl rollout history deployment/NAME -n NS
   kubectl rollout history deployment/NAME -n NS --revision=N     # image and config of N
   ```
   Then propose (the user confirms, then runs or approves):
   ```bash
   kubectl rollout undo deployment/NAME -n NS                     # previous revision
   kubectl rollout undo deployment/NAME -n NS --to-revision=N
   helm rollback RELEASE N -n NS                                  # Helm-managed release
   git revert <commit> && git push                                # GitOps (Argo CD / Flux)
   ```
   With GitOps, `kubectl rollout undo` is reverted by the controller at its next sync;
   revert in git instead (or suspend sync first, with the user's agreement).
   `rollout undo` restores the pod template only: ConfigMaps, Secrets, CRDs and database
   migrations are not rolled back. Check them explicitly.
5. **Verify** the rollback converged:
   ```bash
   kubectl rollout status deployment/NAME -n NS
   kubectl get deploy NAME -n NS -o json | python3 scripts/rollout_check.py status -
   ```
6. **Follow up**: record the bad revision, fix forward, and add whatever would have caught
   it (readinessProbe on the failing path, `minReadySeconds`, a canary step).

Strategy settings, PDB sizing, StatefulSet partitions and canary recipes:
[references/strategies.md](references/strategies.md).

## Output

```
Status (namespace shop):
  STALLED   Deployment/shop/api   updated 1/4, available 3, ProgressDeadlineExceeded
            new pods: CrashLoopBackOff exit 1 ("missing env PAYMENT_URL")
  COMPLETE  Deployment/shop/web
Proposal (needs your OK): kubectl rollout undo deployment/api -n shop  (revision 14 -> 13, image api:2.3.0)
Not rolled back by undo: ConfigMap api-config changed in the same deploy (revert it too)
Spec review: api has revisionHistoryLimit 0 (HIGH) - set 5 so the next undo is possible
```
