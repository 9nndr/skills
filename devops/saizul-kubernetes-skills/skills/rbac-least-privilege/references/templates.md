# Least-privilege templates

## App that reads its own config

```yaml
apiVersion: v1
kind: ServiceAccount
metadata: {name: web, namespace: shop}
automountServiceAccountToken: false     # set true in the pod only if it calls the API
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata: {name: web-config, namespace: shop}
rules:
  - apiGroups: [""]
    resources: ["configmaps"]
    resourceNames: ["web-config"]
    verbs: ["get", "watch"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata: {name: web-config, namespace: shop}
roleRef: {apiGroup: rbac.authorization.k8s.io, kind: Role, name: web-config}
subjects:
  - {kind: ServiceAccount, name: web, namespace: shop}
```

`resourceNames` cannot restrict `list`, `watch` without a field selector, or `create`.

## CI deployer for one namespace

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata: {name: deployer, namespace: shop}
rules:
  - apiGroups: ["apps"]
    resources: ["deployments", "statefulsets"]
    verbs: ["get", "list", "watch", "create", "update", "patch"]
  - apiGroups: [""]
    resources: ["services", "configmaps", "serviceaccounts"]
    verbs: ["get", "list", "watch", "create", "update", "patch"]
  - apiGroups: ["networking.k8s.io"]
    resources: ["ingresses"]
    verbs: ["get", "list", "watch", "create", "update", "patch"]
  - apiGroups: [""]
    resources: ["pods"]
    verbs: ["get", "list", "watch"]           # for rollout status
  - apiGroups: ["apps"]
    resources: ["replicasets"]
    verbs: ["get", "list", "watch"]
```

Bind it with a RoleBinding in each target namespace. Leave out `delete` unless the pipeline
prunes. Helm stores release state in Secrets: a Helm deployer also needs `secrets` get,
list, create, update, delete in that namespace; prefer a dedicated namespace per app so
this does not expose other apps' secrets.

## Cluster-wide read-only (no secrets)

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata: {name: platform-readonly}
roleRef: {apiGroup: rbac.authorization.k8s.io, kind: ClusterRole, name: view}
subjects:
  - {kind: Group, name: platform-readonly, apiGroup: rbac.authorization.k8s.io}
```

## Controller that watches one resource cluster-wide

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata: {name: ingress-watcher}
rules:
  - apiGroups: ["networking.k8s.io"]
    resources: ["ingresses"]
    verbs: ["get", "list", "watch"]
  - apiGroups: ["networking.k8s.io"]
    resources: ["ingresses/status"]
    verbs: ["update", "patch"]
  - apiGroups: ["coordination.k8s.io"]
    resources: ["leases"]
    verbs: ["get", "create", "update"]       # leader election; bind with a RoleBinding in its namespace
```

## Break-glass admin

Bind `cluster-admin` only to a group that is empty by default and filled through your
identity provider with approval and expiry. Never bind it to ServiceAccounts used by CI.

## Verification commands (read-only)

```bash
kubectl auth can-i --list -n shop --as=system:serviceaccount:shop:web
kubectl auth can-i create pods -n shop --as=system:serviceaccount:ci:deployer
kubectl auth can-i '*' '*' --as=system:serviceaccount:ci:deployer          # expect "no"
kubectl get rolebindings,clusterrolebindings -A -o wide | grep -w deployer
```
