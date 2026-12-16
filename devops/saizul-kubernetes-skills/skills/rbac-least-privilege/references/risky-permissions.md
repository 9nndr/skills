# Risky RBAC permissions

Most of these let a subject gain more access than the Role appears to grant. They are the
same list the Kubernetes documentation calls out under "privilege escalation risks".

| Permission | Why it is dangerous |
| --- | --- |
| `*` on `*` in `*` | Equivalent to cluster-admin (and covers CRDs added later) |
| `escalate` on roles/clusterroles | Create or edit roles with permissions the subject does not have |
| `bind` on roles/clusterroles | Bind any role (including cluster-admin) to itself |
| `impersonate` on users/groups/serviceaccounts | Act as anyone, including `system:masters` |
| `get`/`list`/`watch` on `secrets` | Every ServiceAccount token, TLS key and password in scope. `list` returns values, not just names |
| `create` on `pods` (or Deployments, Jobs, CronJobs, DaemonSets...) | Run a pod as any ServiceAccount in the namespace and read its token; mount Secrets; with weak Pod Security, mount the host |
| `create` on `pods/exec`, `pods/attach` | Run commands in existing pods, read their secrets and tokens |
| `create` on `serviceaccounts/token` | Mint tokens for other ServiceAccounts |
| `get`/`create` on `nodes/proxy` | Talk to the kubelet API directly: exec into any pod on the node, bypassing audit and admission |
| write `mutatingwebhookconfigurations`/`validatingwebhookconfigurations` | Intercept or rewrite every object the API server admits |
| `update`/`patch` on `certificatesigningrequests/approval` + `approve` on signers | Issue client certificates for any identity |
| `create` on `persistentvolumes` | hostPath PVs to read node disks |
| write `roles`, `rolebindings`, `clusterroles`, `clusterrolebindings` | Limited by escalation checks unless combined with `escalate`/`bind`, still a common foothold |
| `update` on `namespaces` | Remove Pod Security Admission labels |

## Subjects to watch

| Subject | Risk |
| --- | --- |
| `system:anonymous`, `system:unauthenticated` | Anyone who can reach the API server |
| `system:authenticated` | Every user and every ServiceAccount token in the cluster |
| `system:serviceaccounts` | Every ServiceAccount in every namespace |
| `ServiceAccount default` | Every pod that does not set `serviceAccountName` |
| `system:masters` group | Bypasses RBAC entirely; cannot be restricted by Roles |

## Built-in ClusterRoles

| Role | Grants | Typical safe use |
| --- | --- | --- |
| `cluster-admin` | Everything | Break-glass only, via a ClusterRoleBinding to a small group |
| `admin` | Everything in a namespace including RBAC (not quota/namespace) | Namespace owners, via RoleBinding |
| `edit` | Read/write most objects, read Secrets, exec | Developers in their own namespace (note: includes secrets and exec) |
| `view` | Read most objects, not Secrets | Read-only users, dashboards |

`edit` and `admin` both allow reading Secrets and creating pods, so they effectively grant
every ServiceAccount's permissions in that namespace.
