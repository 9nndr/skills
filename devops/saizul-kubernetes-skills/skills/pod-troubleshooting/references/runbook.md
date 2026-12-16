# Pod troubleshooting runbook

All commands are read-only unless marked **change**. `NS`, `POD`, `C` are placeholders.

## Start here

```bash
kubectl get pods -n NS -o wide                       # STATUS, RESTARTS, NODE
kubectl describe pod POD -n NS | sed -n '/Events:/,$p'
kubectl get events -n NS --field-selector type=Warning --sort-by=.lastTimestamp | tail -20
```

| STATUS column | Go to |
| --- | --- |
| `CrashLoopBackOff`, `Error`, `Completed` (for a server) | [CrashLoopBackOff](#crashloopbackoff) |
| `OOMKilled` | [OOMKilled](#oomkilled) |
| `ImagePullBackOff`, `ErrImagePull`, `InvalidImageName` | [Image pull](#image-pull) |
| `CreateContainerConfigError`, `CreateContainerError` | [Config errors](#config-errors) |
| `Pending` | [Pending](#pending) |
| `ContainerCreating` for minutes | [ContainerCreating](#containercreating) |
| `Init:CrashLoopBackOff`, `Init:Error`, `Init:0/1` | [Init containers](#init-containers) |
| `Running` with `0/1` READY | [Not ready](#running-but-not-ready) |
| `Evicted` | [Evicted](#evicted) |
| `Terminating` for minutes | [Stuck Terminating](#stuck-terminating) |

## CrashLoopBackOff

The container starts and exits; kubelet restarts it with an increasing back-off (up to 5
minutes). The interesting output is the **previous** container's.

```bash
kubectl logs POD -n NS -c C --previous --tail=200
kubectl get pod POD -n NS -o jsonpath='{.status.containerStatuses[*].lastState.terminated}'
```

| Exit code | Meaning | Typical fix |
| --- | --- | --- |
| 0 | Process finished | Wrong command for a server, or a Job run as a Deployment |
| 1 | App error | Read logs: config, missing env, cannot reach DB, migration failed |
| 2 | Bad CLI usage | Wrong `args` |
| 126 | Not executable | File mode, wrong-arch binary, `noexec` mount |
| 127 | Command not found | `command`/`args` typo, binary not in image, shell missing in distroless |
| 134 | SIGABRT | Native crash, assertion |
| 137 | SIGKILL | `OOMKilled` (check reason) or liveness probe kill or grace period expired |
| 139 | SIGSEGV | Native crash, wrong architecture (arm64 image on amd64) |
| 143 | SIGTERM | Kubelet stopped it: liveness probe failures, eviction, node shutdown |

Checks:
- Liveness probe too aggressive? `kubectl describe pod` shows `Liveness probe failed` then
  `Killing`. Add a `startupProbe` or raise `initialDelaySeconds`/`failureThreshold`.
- Empty logs with exit 1: the process logs to a file, or crashes before logging. Run the
  image locally with the same env, or use `kubectl debug POD -it --copy-to=POD-debug
  --container=C -- sh` (**change**: creates a pod copy) to start it by hand.
- Env/config: `kubectl get pod POD -n NS -o jsonpath='{.spec.containers[*].env[*].name}'`.

## OOMKilled

The container exceeded `resources.limits.memory` (cgroup kill) or the node ran out.

```bash
kubectl get pod POD -n NS -o jsonpath='{range .status.containerStatuses[*]}{.name} {.lastState.terminated.reason} {.restartCount}{"\n"}{end}'
kubectl top pod POD -n NS --containers
kubectl get pod POD -n NS -o jsonpath='{.spec.containers[*].resources}'
```

- Usage climbs steadily until the kill: leak. Raising the limit only delays it.
- Spikes at startup or under load: raise the limit (and request) from observed peak plus
  headroom; see the `resource-sizing` skill.
- JVM: `-XX:MaxRAMPercentage=75`; Node.js: `--max-old-space-size` below the limit;
  Go: `GOMEMLIMIT` about 90% of the limit.

## Image pull

```bash
kubectl describe pod POD -n NS | grep -A3 -i 'failed to pull\|back-off pulling'
kubectl get pod POD -n NS -o jsonpath='{.spec.imagePullSecrets}{"\n"}{.spec.serviceAccountName}'
```

| Message contains | Cause | Fix |
| --- | --- | --- |
| `not found`, `manifest unknown` | Tag or repository does not exist | Fix the tag; check CI pushed it |
| `unauthorized`, `401`, `403`, `denied` | No or wrong pull secret | Create a `docker-registry` Secret and add it to the pod or its service account |
| `no match for platform` | Image lacks the node's architecture | Build multi-arch or pin `nodeSelector: kubernetes.io/arch` |
| `i/o timeout`, `no such host`, `x509` | Node cannot reach registry | Egress/NAT, DNS, proxy, private registry CA on nodes |
| `toomanyrequests` | Docker Hub rate limit | Mirror the image or authenticate |

## Config errors

`CreateContainerConfigError` means a referenced object or key is missing:

```bash
kubectl get pod POD -n NS -o yaml | grep -E 'configMapKeyRef|secretKeyRef|configMapRef|secretRef' -A2
kubectl get configmap,secret -n NS
```

Create the missing object (or fix the name/key), or mark the reference `optional: true`
when the app can run without it. `CreateContainerError` is usually a bad `command`, a
mount over an existing file, or a `subPath` that does not exist.

## Pending

The scheduler explains itself:

```bash
kubectl get pod POD -n NS -o jsonpath='{.status.conditions[?(@.type=="PodScheduled")].message}'
```

| Message | Fix |
| --- | --- |
| `Insufficient cpu` / `memory` | Requests too large for any node's free allocatable: lower requests, add nodes, check the cluster autoscaler logs |
| `untolerated taint` | Node is reserved (control-plane, GPU, spot). Add a toleration only if the pod belongs there |
| `didn't match Pod's node affinity/selector` | Labels: `kubectl get nodes --show-labels` |
| `unbound immediate PersistentVolumeClaims` | `kubectl describe pvc -n NS`: missing StorageClass, provisioner down, quota |
| `volume node affinity conflict` | PV in another zone: use `volumeBindingMode: WaitForFirstConsumer` |
| `didn't match pod anti-affinity rules` | More replicas than nodes/zones with `required` anti-affinity: use `preferred` |
| `Too many pods` | Node max-pods reached |
| `didn't have free ports` | `hostPort` conflict |

Also check `ResourceQuota` (`kubectl describe quota -n NS`): quota failures show on the
ReplicaSet (`kubectl describe rs -n NS`), not the pod, because the pod is never created.

## ContainerCreating

```bash
kubectl describe pod POD -n NS | sed -n '/Events:/,$p'
```

- `FailedMount` / `FailedAttachVolume`: missing ConfigMap/Secret volume, PVC attached to
  another node (RWO volume after a node failure: wait or check VolumeAttachments).
- `FailedCreatePodSandBox`: CNI problem or IP exhaustion on the node.

## Init containers

Pods show `Init:N/M`. Logs need the init container's name:

```bash
kubectl get pod POD -n NS -o jsonpath='{.spec.initContainers[*].name}'
kubectl logs POD -n NS -c INIT --previous
```

Common causes: waiting for a dependency that never comes up (`until nslookup db; do sleep 2; done`),
a migration that fails, missing permissions on a shared volume.

## Running but not Ready

```bash
kubectl describe pod POD -n NS | grep -i 'readiness probe failed' | tail -3
kubectl get endpointslices -n NS -l kubernetes.io/service-name=SVC
```

- Probe path/port wrong (named port missing, app listens on 127.0.0.1 only).
- Slow start: add `startupProbe` (failureThreshold x periodSeconds = max startup time).
- Readiness checks a dependency that is down: readiness should reflect "can serve",
  dependency failures belong in metrics, not in probes that take every pod out at once.

## Evicted

The kubelet evicted the pod under node pressure (memory, disk, PIDs). Evicted pods stay
listed with `status.reason: Evicted`.

```bash
kubectl get pods -n NS --field-selector=status.phase=Failed
kubectl describe node NODE | grep -A5 Conditions
```

Fix requests (BestEffort/Burstable pods using more than requested are evicted first) and
ephemeral storage use (logs, emptyDir). Cleaning up old evicted pods is a **change**:
`kubectl delete pods -n NS --field-selector=status.phase=Failed` (confirm first).

## Stuck Terminating

```bash
kubectl get pod POD -n NS -o jsonpath='{.metadata.deletionTimestamp} {.metadata.finalizers}'
kubectl get node NODE        # NotReady node: pods stay Terminating until it returns or is removed
```

- Finalizers: the owning controller must remove them; find why it is not (controller down?).
- Node gone: delete the Node object or wait for the cloud controller.
- Last resort (**change**, ask first): `kubectl delete pod POD -n NS --grace-period=0 --force`.
  For StatefulSets this can run two pods with the same identity if the node is only
  partitioned, not dead.
