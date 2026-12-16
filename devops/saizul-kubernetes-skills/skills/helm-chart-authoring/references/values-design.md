# values.yaml design

1. **Document every value** with a comment above it; tools such as helm-docs turn these into
   a README table.
2. **Group by component**: `image`, `service`, `ingress`, `resources`, `autoscaling`,
   `podSecurityContext`, `securityContext`, `persistence`. Avoid flat keys like `serviceType`.
3. **Pass-through maps** for Kubernetes fields users already know: `resources`,
   `nodeSelector`, `tolerations`, `affinity`, `podAnnotations`, `podLabels`,
   `extraEnv`, `extraVolumes`, `extraVolumeMounts`. Render them with `toYaml | nindent`.
4. **Booleans enable features**: `ingress.enabled`, `persistence.enabled`; default off for
   anything that needs cluster-specific input (hosts, storage classes).
5. **Safe defaults**: non-root security contexts, resources set, no default passwords,
   `image.tag: ""` (falls back to appVersion).
6. **Quote strings that look like numbers or booleans** in values and in templates
   (`{{ .Values.x | quote }}`): `"1.10"`, `"yes"`, `"0755"`.
7. **Never rename a value without a deprecation path**: keep reading the old key for a minor
   version (`{{ .Values.newKey | default .Values.oldKey }}`) and note it in the changelog.
8. **Schema**: `values.schema.json` makes `helm install` fail fast on typos and wrong types:

```json
{
  "$schema": "https://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["image"],
  "properties": {
    "replicaCount": {"type": "integer", "minimum": 1},
    "image": {
      "type": "object",
      "required": ["repository"],
      "properties": {
        "repository": {"type": "string"},
        "tag": {"type": "string"},
        "pullPolicy": {"enum": ["Always", "IfNotPresent", "Never"]}
      }
    },
    "service": {
      "type": "object",
      "properties": {"port": {"type": "integer"}, "type": {"enum": ["ClusterIP", "NodePort", "LoadBalancer"]}}
    }
  }
}
```

9. **CI values files**: put one file per scenario in `ci/` (`ci/ingress-values.yaml`,
   `ci/persistence-values.yaml`) and render each in CI; chart-testing (`ct lint`) uses them.
