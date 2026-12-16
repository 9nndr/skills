# Rollout strategies and settings

## Deployment RollingUpdate

| Goal | maxSurge | maxUnavailable | Notes |
| --- | --- | --- | --- |
| Zero downtime, enough capacity | 1 or 25% | 0 | Default choice for services |
| Faster rollout, spare capacity | 50% | 0 | Needs room for 1.5x pods |
| No extra capacity (quota-bound) | 0 | 1 | One pod down at a time; needs replicas >= 2 |
| Invalid | 0 | 0 | Rejected by the API |

Percentages round: maxSurge rounds **up**, maxUnavailable rounds **down**.

Supporting settings:

```yaml
spec:
  replicas: 3
  minReadySeconds: 10              # pod must stay ready 10s before counting as available
  progressDeadlineSeconds: 600     # then Progressing=False, reason ProgressDeadlineExceeded
  revisionHistoryLimit: 5          # old ReplicaSets kept for rollout undo
  strategy:
    type: RollingUpdate
    rollingUpdate: {maxSurge: 1, maxUnavailable: 0}
  template:
    spec:
      terminationGracePeriodSeconds: 30
      containers:
        - name: app
          readinessProbe: {httpGet: {path: /ready, port: http}, periodSeconds: 5}
          lifecycle:
            preStop: {exec: {command: ["sleep", "5"]}}   # let endpoints update before SIGTERM
```

The deadline does not roll back by itself: Kubernetes only reports it. Rollback is a
decision.

## Recreate

All old pods stop, then new pods start. Use only when two versions must never run together
(single-writer databases, exclusive locks) and the downtime is accepted.

## PodDisruptionBudget

Protects against voluntary disruptions (drains, cluster upgrades, autoscaler scale-down),
not against rollouts or crashes.

```yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata: {name: web}
spec:
  maxUnavailable: 1
  selector: {matchLabels: {app.kubernetes.io/name: web}}
```

- `minAvailable: 100%`, `minAvailable` equal to replicas, or `maxUnavailable: 0` block
  every drain: node upgrades hang.
- A PDB on a 1-replica workload either blocks drains or protects nothing; run 2 replicas.
- `unhealthyPodEvictionPolicy: AlwaysAllow` lets drains evict pods that are already broken.

## StatefulSet

- `updateStrategy.type: RollingUpdate` updates pods from the highest ordinal down, one at a
  time, waiting for Ready.
- Canary with partitions: `rollingUpdate.partition: 2` on a 3-replica set updates only
  `pod-2`; lower the partition to continue, raise it back to stop.
- A broken update can stall on the first pod; `kubectl rollout undo statefulset/NAME`
  reverts the template, but a pod stuck in CrashLoopBackOff may need deleting so the
  controller recreates it from the reverted revision (confirm first).
- `OnDelete`: nothing updates until pods are deleted by hand.

## DaemonSet

`rollingUpdate.maxUnavailable: 1` (default) updates one node at a time; `maxSurge: 1`
(with maxUnavailable 0) starts the new pod before stopping the old one, for agents that
must not have gaps.

## Commands

```bash
kubectl rollout status deployment/NAME -n NS --timeout=120s
kubectl rollout history deployment/NAME -n NS
kubectl rollout history deployment/NAME -n NS --revision=N
kubectl get rs -n NS -l app.kubernetes.io/name=NAME     # one ReplicaSet per revision
kubectl annotate deployment/NAME -n NS kubernetes.io/change-cause="deploy 2.3.1 (#482)"   # change
kubectl rollout pause deployment/NAME -n NS           # change: batch several edits
kubectl rollout resume deployment/NAME -n NS          # change
kubectl rollout undo deployment/NAME -n NS            # change
kubectl rollout restart deployment/NAME -n NS         # change: new pods, same spec
```

## Simple canary without extra tools

Run a second Deployment `web-canary` with 1 replica of the new version and the same
Service selector labels; traffic splits roughly by replica count. Promote by updating the
main Deployment and deleting the canary. For weighted or metric-driven canaries use a
service mesh, Gateway API weights, Argo Rollouts or Flagger.

## Image tags and rollback

`rollout undo` restores the previous pod template. If both revisions say `app:latest`,
the "rollback" pulls whatever `latest` is now. Deploy immutable tags (`app:2.3.1`) or
digests (`app@sha256:...`) so every revision points at a fixed image.
