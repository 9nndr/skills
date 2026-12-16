# Manifest lint rules

Severity is the default; `--min-severity` hides lower ones, `--fail-on` sets the CI gate.
The "PSS" column says which Pod Security Standard level the setting violates
(B = baseline, R = restricted).

| Rule | Severity | PSS | Why it matters | Safe exception |
| --- | --- | --- | --- | --- |
| `privileged` | critical | B | All devices, all capabilities, no seccomp/AppArmor: root on the node | CNI, CSI node plugins, some GPU/device plugins |
| `dangerous-capability` | critical | B | SYS_ADMIN, SYS_MODULE, SYS_PTRACE, BPF, ALL allow escaping the container | eBPF observability agents (prefer BPF + PERFMON over SYS_ADMIN) |
| `host-path-sensitive` | critical | B | `/`, `/etc`, `/proc`, `/sys`, kubelet dirs or a runtime socket = node takeover | log shippers read `/var/log` read-only; node-exporter reads `/proc`, `/sys` read-only |
| `host-path` | high | B | Pod reads/writes node disk, survives pod deletion, ties pod to a node | local caches with `type: DirectoryOrCreate` and readOnly where possible |
| `host-namespace` | high | B | hostNetwork bypasses NetworkPolicies and sees node ports; hostPID sees every process | ingress controllers on bare metal, node-exporter (hostPID) |
| `run-as-root` | high | R | uid 0 in the container is uid 0 on the node if anything escapes | none for applications |
| `seccomp-unconfined` | high | B | Disables the syscall filter that blocks many kernel exploits | debugging only |
| `env-secret-literal` | high | - | Value is in git, in `kubectl get -o yaml`, and visible to anyone who can read the workload | none: rotate it |
| `secret-in-manifest` | high | - | base64 is not encryption; anyone with repo access has the secret | test fixtures with fake values |
| `deprecated-api` | high | - | Removed apiVersions fail to apply; upgrades break | none |
| `host-port` | medium | B | Binds the node's port, limits one pod per node, bypasses Services | DaemonSets that must answer on the node IP |
| `added-capability` | medium | R | Most apps need none; NET_RAW enables ARP/DNS spoofing inside the node network | NET_BIND_SERVICE for ports < 1024 is allowed and not reported |
| `capabilities-not-dropped` | medium | R | Default runtime set includes NET_RAW, CHOWN, SETUID... | none for applications |
| `privilege-escalation` | medium | R | setuid binaries can regain privileges | none for applications |
| `run-as-non-root-missing` | medium | R | Image USER can silently be root | set runAsNonRoot even when the image is non-root |
| `seccomp-missing` | medium | R | Without RuntimeDefault, the container runs unconfined on most runtimes | none |
| `image-mutable-tag` | medium | - | `latest` changes under you; rollbacks keep the new image | none in production |
| `requests-missing` | medium | - | BestEffort pods are evicted first and break bin packing | none |
| `memory-limit-missing` | medium | - | One leak exhausts node memory and evicts neighbours | none (CPU limits are optional, memory limits are not) |
| `readiness-probe-missing` | medium | - | Rollouts and Services send traffic to pods that are not ready | batch Jobs (not reported) |
| `liveness-probe-missing` | low | - | A deadlocked process is never restarted | apps that crash on failure anyway |
| `readonly-rootfs` | low | - | Writable rootfs lets an attacker drop tools and persist in the container | apps that write to many paths: mount emptyDirs instead |
| `sa-token-automount` | low | - | A stolen token lets an attacker call the API as the pod | controllers and operators that call the API |
| `default-service-account` | low | - | Every pod in the namespace shares identity and permissions | none |
| `image-pull-policy-never` | low | - | Pod fails on any node that does not have the image | kind/minikube local development |
| `service-exposed` | low | - | LoadBalancer/NodePort is reachable from outside the cluster | public endpoints with `loadBalancerSourceRanges` or a WAF |
| `namespace-default` | low | - | Shared namespace, no isolation boundary for RBAC, quotas, PSA | none |
| `recommended-labels` | info | - | Tools (Helm, dashboards, cost reports) group by `app.kubernetes.io/*` | none |

## Not checked (on purpose)

- CPU limits: often harmful (throttling); see `resource-sizing`.
- AppArmor/SELinux: profiles are node-specific; RuntimeDefault seccomp covers most of the value.
- NetworkPolicies: a namespace-level concern; check that a default-deny policy exists.
- Image provenance/signatures: use cosign/Kyverno verifyImages.

## Removed apiVersions

| apiVersion | Kinds | Removed in | Use |
| --- | --- | --- | --- |
| extensions/v1beta1 | Ingress | 1.22 | networking.k8s.io/v1 |
| extensions/v1beta1, apps/v1beta1, apps/v1beta2 | Deployment, DaemonSet, ReplicaSet, StatefulSet | 1.16 | apps/v1 |
| networking.k8s.io/v1beta1 | Ingress, IngressClass | 1.22 | networking.k8s.io/v1 |
| batch/v1beta1 | CronJob | 1.25 | batch/v1 |
| policy/v1beta1 | PodDisruptionBudget, PodSecurityPolicy | 1.25 | policy/v1, Pod Security Admission |
| autoscaling/v2beta1, v2beta2 | HorizontalPodAutoscaler | 1.25, 1.26 | autoscaling/v2 |
| rbac.authorization.k8s.io/v1beta1 | all RBAC kinds | 1.22 | rbac.authorization.k8s.io/v1 |
| admissionregistration.k8s.io/v1beta1, apiextensions.k8s.io/v1beta1 | webhooks, CRDs | 1.22 | v1 |
| discovery.k8s.io/v1beta1, events.k8s.io/v1beta1 | EndpointSlice, Event | 1.25 | v1 |
| flowcontrol.apiserver.k8s.io/v1beta2 | FlowSchema, PriorityLevelConfiguration | 1.29 | v1 |
