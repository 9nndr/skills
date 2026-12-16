# Kustomize reference

## Layout

```
deploy/
  base/
    kustomization.yaml       resources, labels, shared config
    deployment.yaml
    service.yaml
  components/
    monitoring/              kind: Component, reusable opt-in feature
      kustomization.yaml
      servicemonitor.yaml
  overlays/
    dev/kustomization.yaml       namespace, images, small patches
    staging/kustomization.yaml
    prod/
      kustomization.yaml
      replicas.yaml
      hpa.yaml                   prod-only resource
```

## Deprecated fields

| Old | New |
| --- | --- |
| `bases: [../../base]` | `resources: [../../base]` |
| `patchesStrategicMerge: [p.yaml]` | `patches: [{path: p.yaml}]` |
| `patchesJson6902: [{target: ..., path: p.yaml}]` | `patches: [{target: ..., path: p.yaml}]` |
| `commonLabels: {a: b}` | `labels: [{pairs: {a: b}, includeSelectors: true}]` (false for new apps: selectors are immutable) |
| `vars:` | `replacements:` |
| `imageTags:` | `images:` |

`kustomize edit fix` converts most of these automatically.

## Patches

Strategic merge (a partial manifest; matched by kind and name):

```yaml
# overlays/prod/replicas.yaml
apiVersion: apps/v1
kind: Deployment
metadata: {name: web}
spec:
  replicas: 3
```

JSON 6902 (precise operations, inline):

```yaml
patches:
  - target: {kind: Deployment, name: web}
    patch: |-
      - op: replace
        path: /spec/template/spec/containers/0/resources/limits/memory
        value: 512Mi
      - op: add
        path: /spec/template/metadata/annotations/prometheus.io~1scrape
        value: "true"
```

`~1` escapes `/` in JSON pointer paths. Target several objects with `labelSelector` or a
`name` regex.

## Images

```yaml
images:
  - name: ghcr.io/example/web            # as written in the base
    newTag: "2.3.1"
  - name: ghcr.io/example/web
    digest: sha256:...                   # production: pin the digest
```

CI can update it with `kustomize edit set image ghcr.io/example/web=ghcr.io/example/web:2.3.1`.

## Generators

```yaml
configMapGenerator:
  - name: web-config
    files: [config/app.yaml]
    literals: [LOG_LEVEL=info]
secretGenerator:
  - name: web-db
    envs: [secrets/db.env]               # untracked file, created by CI or a developer
```

The generated name gets a content hash suffix (`web-config-7k2h9`), and references in the
same kustomization are rewritten, so changing config rolls the pods. Keep the hash unless
something outside Kustomize refers to the name.

Secrets in git, even base64 or in a generator literal, are plain text to anyone with repo
access. Use External Secrets, Sealed Secrets or SOPS (the ksops plugin) instead.

## Replacements

```yaml
replacements:
  - source: {kind: Service, name: web, fieldPath: metadata.name}
    targets:
      - select: {kind: Deployment, name: worker}
        fieldPaths: [spec.template.spec.containers.[name=worker].env.[name=WEB_HOST].value]
```

## Components

```yaml
# components/monitoring/kustomization.yaml
apiVersion: kustomize.config.k8s.io/v1alpha1
kind: Component
resources: [servicemonitor.yaml]
patches:
  - path: scrape-annotations.yaml

# overlays/prod/kustomization.yaml
components: [../../components/monitoring]
```

## Remote bases

```yaml
resources:
  - https://github.com/example/platform//base/ingress?ref=v1.4.0     # pin a tag or commit
```

Unpinned remote bases change under you on every build.

## Helm and Kustomize together

```yaml
helmCharts:              # needs kustomize build --enable-helm
  - name: redis
    repo: https://charts.example.com
    version: 19.0.2
    releaseName: cache
    valuesFile: redis-values.yaml
```

Or render with `helm template` into a file in the base and patch it in overlays.

## Helm or Kustomize?

| Need | Better fit |
| --- | --- |
| Same app, a few environments, your own team | Kustomize |
| Distributing an app with many options to other teams | Helm |
| Release history and `helm rollback` | Helm |
| Patching third-party manifests you do not control | Kustomize |
| Plain YAML that reviewers can read without templating | Kustomize |

## Commands

```bash
kubectl kustomize overlays/prod                 # build (kubectl 1.27+ bundles kustomize v5)
kustomize build overlays/prod --load-restrictor LoadRestrictionsNone   # last resort; prefer fixing layout
kustomize edit add resource hpa.yaml
kustomize edit set namespace web-prod
kubectl diff -k overlays/prod                   # read-only, needs cluster
kubectl apply -k overlays/prod                  # change: confirm first
```
