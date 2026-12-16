# Helm template patterns

## _helpers.tpl

```gotemplate
{{- define "app.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" }}
{{- end }}

{{- define "app.fullname" -}}
{{- if .Values.fullnameOverride }}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- $name := default .Chart.Name .Values.nameOverride }}
{{- if contains $name .Release.Name }}
{{- .Release.Name | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" }}
{{- end }}
{{- end }}
{{- end }}

{{- define "app.labels" -}}
helm.sh/chart: {{ printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" | trunc 63 | trimSuffix "-" }}
{{ include "app.selectorLabels" . }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}

{{- define "app.selectorLabels" -}}
app.kubernetes.io/name: {{ include "app.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end }}
```

Selector labels are **immutable** on Deployments and StatefulSets: never add version or
chart labels to `spec.selector`, and treat a selector change as a breaking (major) change.

## Image

```yaml
image: "{{ .Values.image.repository }}:{{ .Values.image.tag | default .Chart.AppVersion }}"
imagePullPolicy: {{ .Values.image.pullPolicy }}
```

Support digests with `{{- if .Values.image.digest }}@{{ .Values.image.digest }}{{- end }}`.

## Indentation

```yaml
          resources:
            {{- toYaml .Values.resources | nindent 12 }}
      {{- with .Values.nodeSelector }}
      nodeSelector:
        {{- toYaml . | nindent 8 }}
      {{- end }}
```

`nindent N` adds a newline then indents N spaces; `{{-` trims the preceding whitespace.
Count the spaces of the parent key plus two.

## Required values and defaults

```yaml
host: {{ required "ingress.host is required when ingress.enabled=true" .Values.ingress.host | quote }}
replicas: {{ .Values.replicaCount | default 1 }}
```

`default` treats `0`, `false` and `""` as empty: `{{ .Values.replicas | default 2 }}` turns
an explicit `0` into 2. Use `{{ if hasKey .Values "replicas" }}` when 0 is valid.

## Roll pods when config changes

```yaml
  template:
    metadata:
      annotations:
        checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") . | sha256sum }}
```

## Secrets

```yaml
# values.yaml
auth:
  existingSecret: ""        # name of a Secret with key "password"
  password: ""              # only for quick starts; empty by default
```

```gotemplate
{{- define "app.secretName" -}}
{{- default (printf "%s-auth" (include "app.fullname" .)) .Values.auth.existingSecret }}
{{- end }}
```

Never ship real-looking default passwords. Generating one with `randAlphaNum` changes it on
every upgrade unless you `lookup` the existing Secret, and `lookup` returns nothing in
`helm template` and `--dry-run=client`.

## Namespaces

Do not hard-code `namespace:`; either omit it (Helm applies `-n`) or use
`{{ .Release.Namespace }}` for objects that reference other namespaces.

## Hooks and resource policy

```yaml
metadata:
  annotations:
    "helm.sh/hook": pre-upgrade,pre-install
    "helm.sh/hook-weight": "0"
    "helm.sh/hook-delete-policy": before-hook-creation,hook-succeeded
```

Keep PVCs on uninstall: `"helm.sh/resource-policy": keep`.

## Chart tests

`templates/tests/test-connection.yaml` with `"helm.sh/hook": test`, run by the user with
`helm test RELEASE -n NS` after install.

## Commands

```bash
helm lint charts/app --strict
helm template t charts/app --debug              # shows the broken template on errors
helm template t charts/app --show-only templates/deployment.yaml
helm dependency update charts/app               # writes Chart.lock and charts/*.tgz
helm package charts/app --destination dist/
helm diff upgrade REL charts/app -n NS          # plugin; read-only preview
helm history REL -n NS                          # read-only
helm rollback REL N -n NS                       # change: ask first
```
