---
name: rbac-least-privilege
description: Review and tighten Kubernetes RBAC. An offline script reads Roles, ClusterRoles, RoleBindings and ClusterRoleBindings (YAML or kubectl get -o json) and flags wildcard verbs, resources and apiGroups, cluster-admin equivalents, secret get/list/watch, pods/exec and attach, escalate, bind and impersonate, workload create/update, serviceaccounts/token, nodes/proxy, webhook and RBAC writes, bindings to cluster-admin, admin or edit, grants to system:authenticated, system:anonymous or the default service account, and ClusterRoleBindings where a RoleBinding would do, listing who is bound to each risky role. Includes kubectl auth can-i checks and minimal Role templates for CI deployers, controllers and read-only users. Use when the user asks to audit RBAC, write a Role or ServiceAccount permissions for an app, CI pipeline or operator, sees Forbidden errors, or wants least privilege or a cluster-admin cleanup.
license: MIT
compatibility: Python 3.8+ standard library only. Reads files or stdin; kubectl auth can-i checks are read-only.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# RBAC least privilege

Every subject gets the verbs it uses on the resources it touches, in the namespaces it
works in, and nothing that lets it grant itself more. Audit what exists, then replace
broad grants one subject at a time, verifying with `kubectl auth can-i`.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Audit our RBAC", "who can read secrets?", "do we have too many cluster-admins?"
- Writing permissions for a new app, CI deployer, operator or read-only group
- `Error from server (Forbidden): ... cannot list resource "pods" in API group ""`
- Hardening after an incident or before a compliance review

## When not to use

- Pod securityContext, hostPath, privileged containers: `manifest-security-lint`
- Cloud IAM (IRSA, Workload Identity) mappings: check the cloud provider's docs; this skill
  covers the Kubernetes side (the ServiceAccount and its bindings)
- Authentication setup (OIDC, client certificates): out of scope
- NetworkPolicies: network access, not API access

## Workflow

1. **Export RBAC** (read-only; the user runs it with a context that can read RBAC):
   ```bash
   kubectl get roles,rolebindings -A -o json > rbac-ns.json
   kubectl get clusterroles,clusterrolebindings -o json > rbac-cluster.json
   ```
   Or point the script at the repo's manifests (`k8s/rbac/`, rendered Helm output).
2. **Run the audit.**
   ```bash
   python3 scripts/rbac_audit.py rbac-ns.json rbac-cluster.json
   python3 scripts/rbac_audit.py rbac-*.json --subject ServiceAccount:ci/deployer
   python3 scripts/rbac_audit.py k8s/rbac/ --json --fail-on critical
   ```
   Built-in `system:` roles and bindings are skipped unless `--include-system`. Exit 1 =
   findings at or above `--fail-on` (default `high`).
3. **Triage.**
   - `critical`: full wildcards, escalate/bind/impersonate, nodes/proxy, cluster-admin
     bindings, anything granted to `system:anonymous`/`system:unauthenticated`. These let the
     subject become cluster-admin.
   - `high`: cluster-wide secret reads, pods/exec, token creation, workload writes
     cluster-wide, RBAC and webhook writes, admin/edit via ClusterRoleBinding.
   - `medium`/`low`: namespaced secret reads, default service account bindings, cluster
     bindings for service accounts that only need one namespace.
   Why each one is an escalation path: [references/risky-permissions.md](references/risky-permissions.md).
4. **Find what the subject really uses** before cutting: API audit logs if enabled, the
   app's code/client calls, or the operator's documented RBAC. Check effective access:
   ```bash
   kubectl auth can-i --list -n NS --as=system:serviceaccount:NS:SA
   kubectl auth can-i get secrets -n NS --as=system:serviceaccount:NS:SA
   ```
5. **Write the replacement** from the templates in
   [references/templates.md](references/templates.md): a namespaced Role + RoleBinding,
   explicit verbs, `resourceNames` for specific secrets/configmaps, a dedicated
   ServiceAccount with `automountServiceAccountToken: false` unless it calls the API.
6. **Roll out safely.** Add the new binding first, verify with `auth can-i` and a real run
   (CI job, app start), then remove the broad binding. Removing a binding can break
   production; show the exact objects and get confirmation before any delete.
7. **Verify** with the audit again and `auth can-i` for the old dangerous verbs (expect `no`).

## Output

```
RBAC audit: 41 roles, 37 bindings - 3 critical, 5 high, 4 medium

CRITICAL full-wildcard        ClusterRole/ci-deployer   bound to ServiceAccount:ci/deployer (cluster)
CRITICAL binds-powerful-role  ClusterRoleBinding/oncall-admin  cluster-admin -> Group:oncall
HIGH     secrets-read         ClusterRole/metrics-reader  list secrets cluster-wide
MEDIUM   default-sa-bound     RoleBinding/shop/app-reader -> ServiceAccount:shop/default

Proposed: Role shop/deployer (deployments, services, configmaps: get/list/watch/create/update/patch)
          + RoleBinding in shop and staging, then remove ClusterRoleBinding ci-deployer
Check:    kubectl auth can-i create clusterrolebindings --as=system:serviceaccount:ci:deployer  -> no
```
