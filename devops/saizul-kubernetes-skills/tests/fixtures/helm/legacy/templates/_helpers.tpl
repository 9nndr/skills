{{- define "legacy.fullname" -}}
{{- printf "%s-%s" .Release.Name .Chart.Name }}
{{- end }}
