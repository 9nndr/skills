---
name: resource-sizing
description: Right-size Kubernetes CPU and memory requests and limits from real usage instead of guesses. An offline script reads saved kubectl top pod --containers samples (or a CSV export) plus the current manifests, computes p95 CPU and peak memory per workload and container, recommends requests with headroom and memory limits, reports QoS class (Guaranteed, Burstable, BestEffort), and flags under-provisioned containers, OOM risk, missing requests and heavily over-provisioned requests, then prints a resources patch. Use when the user asks what requests or limits to set, sees OOMKilled or CPU throttling, wants to cut cluster cost, has pods evicted or Pending for Insufficient cpu/memory, or asks about QoS classes, CPU limits or VPA recommendations.
license: MIT
compatibility: Python 3.8+ standard library only. Needs metrics-server for kubectl top; never changes the cluster.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Resource sizing

Requests decide scheduling and eviction order, memory limits decide OOM kills, CPU limits
decide throttling. Size from measured usage over a representative period, change one
workload at a time, and watch it afterwards.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "What requests/limits should this have?", "we keep getting OOMKilled"
- Cost reviews: requests far above usage, nodes full on paper but idle in reality
- Pods Pending with `Insufficient cpu`/`memory`, evictions under node pressure
- Deciding on CPU limits, Guaranteed vs Burstable QoS, VPA/HPA interplay

## When not to use

- The pod crashes for another reason (exit 1, image pull): `pod-troubleshooting`
- Missing requests are one finding among many in a review: `manifest-security-lint`
- Autoscaling policy design (HPA metrics, KEDA): related, but this skill sizes a single pod
- JVM/Go runtime tuning beyond setting heap relative to the limit

## Workflow

1. **Collect usage over a representative window** (peak traffic, batch runs, deploys).
   Ten samples is a minimum; an hour at one-minute intervals or a day at five minutes is
   better. The user runs (read-only):
   ```bash
   for i in $(seq 1 60); do kubectl top pod -n NS --containers --no-headers; sleep 60; done > top.txt
   kubectl get deploy,sts,ds -n NS -o json > workloads.json
   ```
   With Prometheus, export `container_cpu_usage_seconds_total` rate and
   `container_memory_working_set_bytes` max per container to a CSV with columns
   `namespace,pod,container,cpu,memory` (queries in [references/sizing.md](references/sizing.md)).
2. **Run the recommender.**
   ```bash
   python3 scripts/size_resources.py --usage top.txt workloads.json --namespace NS
   python3 scripts/size_resources.py --usage usage.csv k8s/ --headroom 0.3 --json
   python3 scripts/size_resources.py k8s/ --check        # QoS and missing values only
   ```
   Defaults: CPU request = p95 x 1.2, memory request = peak x 1.2, memory limit = memory
   request (`--mem-limit-ratio`), no CPU limit (`--cpu-limit 2` sets limit = 2 x request).
   Exit 1 = risks (under-provisioned, OOM risk, missing requests); `--strict` adds
   over-provisioning.
3. **Sanity-check the numbers** before proposing them:
   - `few-samples`: collect more data before cutting anything.
   - Memory peak right after start (caches, JIT) is real; do not size below it.
   - Workloads with spiky batch jobs: size for the batch, or split the batch out.
   - Language runtimes: set heap from the limit (JVM `MaxRAMPercentage=75`, Node
     `--max-old-space-size`, Go `GOMEMLIMIT`), otherwise a bigger limit just grows the heap.
   - CPU limits: leave unset for latency-sensitive services unless the team requires them
     (see the reference); always set memory limits.
4. **Propose the patch** per container with before/after and the expected effect (fewer
   OOMs, N cores freed across replicas). Prefer small steps: cut over-provisioned requests by
   at most half per change. Do not apply; the user applies through their normal deploy path.
5. **Verify** after rollout: re-collect usage for the same window and re-run step 2; check
   `kubectl get pods -n NS` for OOMKilled restarts and throttling metrics if available.

## Output

```
shop/worker [worker]   req 250m/256Mi lim -/512Mi
  observed  cpu p95 1060m max 1100m, memory max 496Mi (60 samples, 1 pod)
  recommend req 1270m/592Mi, lim memory 592Mi
  flags     cpu-under-provisioned, memory-under-provisioned, oom-risk  <- fix first
shop/web [app]         req 1/1Gi lim 2/1Gi
  observed  cpu p95 80m, memory max 208Mi (120 samples, 2 pods)
  recommend req 100m/240Mi, lim memory 240Mi   (frees ~1.8 cores, 1.5Gi across 2 replicas)
QoS: shop/db BestEffort -> add requests (evicted first under pressure)
Patches: <resources: blocks>
```
