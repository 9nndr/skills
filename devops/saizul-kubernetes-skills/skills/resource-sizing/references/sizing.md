# Sizing reference

## How requests and limits behave

| Setting | Effect | If too low | If too high |
| --- | --- | --- | --- |
| CPU request | Scheduler reserves it; CPU shares under contention | Slow under contention, noisy neighbours win | Nodes look full, wasted money |
| CPU limit | CFS quota: throttled every 100ms period above it | Latency spikes from throttling even when the node is idle | No effect |
| Memory request | Scheduler reserves it; eviction ranks pods using more than requested | Evicted first under node pressure | Wasted money |
| Memory limit | Hard cap: OOM kill above it | OOMKilled | One leak can starve the node (and others get evicted) |

## QoS classes

| Class | Rule | Eviction order |
| --- | --- | --- |
| Guaranteed | Every container has cpu and memory requests equal to limits | Last |
| Burstable | At least one request or limit set, not Guaranteed | Middle (by usage above request) |
| BestEffort | No requests or limits at all | First |

Recommended default for web services: Burstable with memory request = memory limit
(predictable OOM behaviour) and a CPU request without a CPU limit. Use Guaranteed (CPU
limit = request, integer cores) for latency-critical pods that need the static CPU manager.

## CPU limits: when to set them

Set a CPU limit when:
- the namespace has a ResourceQuota on `limits.cpu` (then it is mandatory),
- the workload is untrusted or batch and must not take whole nodes,
- you need Guaranteed QoS.

Otherwise prefer requests only: throttling with limits happens per 100ms period, so a
multi-threaded app can be throttled at 30% average usage. If a limit is required, set it
at 2-4x the request and watch `container_cpu_cfs_throttled_periods_total`.

## Prometheus queries for the CSV

CPU (cores, p95 over 7 days per container):

```promql
quantile_over_time(0.95,
  sum by (namespace, pod, container) (
    rate(container_cpu_usage_seconds_total{namespace="shop", container!="", container!="POD"}[5m])
  )[7d:5m])
```

Memory (bytes, max working set over 7 days):

```promql
max_over_time(
  max by (namespace, pod, container) (
    container_memory_working_set_bytes{namespace="shop", container!="", container!="POD"}
  )[7d:5m])
```

Export each as rows `namespace,pod,container,cpu,memory` (cpu in cores or `250m`, memory in
bytes or `512Mi`). The script groups pods into workloads by name (ReplicaSet and
StatefulSet suffixes are stripped; known workload names from the manifests win).

Throttling ratio (only meaningful with CPU limits):

```promql
sum by (pod, container) (rate(container_cpu_cfs_throttled_periods_total{namespace="shop"}[5m]))
/ sum by (pod, container) (rate(container_cpu_cfs_periods_total{namespace="shop"}[5m]))
```

## Vertical Pod Autoscaler

VPA in `Off` (recommendation-only) mode gives similar numbers continuously:

```bash
kubectl get vpa -n shop -o jsonpath='{range .items[*]}{.metadata.name}{"\n"}{.status.recommendation.containerRecommendations}{"\n"}{end}'
```

Do not run VPA in `Auto` mode on the same resource (cpu/memory) an HPA scales on.

## Quantities

| CPU | Cores | Memory | Bytes |
| --- | --- | --- | --- |
| `1` | 1 | `128Mi` | 134,217,728 |
| `500m` | 0.5 | `1Gi` | 1,073,741,824 |
| `0.25` | 0.25 | `500M` | 500,000,000 (decimal; prefer Mi/Gi) |
| `100000u`, `100000000n` | 0.1 | `1e9` | 1,000,000,000 |
