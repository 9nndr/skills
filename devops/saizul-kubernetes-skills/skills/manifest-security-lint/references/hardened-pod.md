# Hardened pod template

Meets the Pod Security Standard `restricted` profile. Adjust uid/gid to what the image
supports (`docker inspect --format '{{.Config.User}}' IMAGE`).

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web
  labels:
    app.kubernetes.io/name: web
spec:
  replicas: 2
  selector:
    matchLabels:
      app.kubernetes.io/name: web
  template:
    metadata:
      labels:
        app.kubernetes.io/name: web
    spec:
      serviceAccountName: web
      automountServiceAccountToken: false      # true only if the app calls the Kubernetes API
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
        runAsGroup: 10001
        fsGroup: 10001                         # only if volumes must be group-writable
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: app
          image: ghcr.io/example/web:1.4.2     # pin; add @sha256:... for production
          ports:
            - name: http
              containerPort: 8080              # >= 1024 so no capability is needed
          env:
            - name: DB_PASSWORD
              valueFrom:
                secretKeyRef: {name: web-db, key: password}
          readinessProbe:
            httpGet: {path: /ready, port: http}
            periodSeconds: 5
          livenessProbe:
            httpGet: {path: /healthz, port: http}
            periodSeconds: 10
            failureThreshold: 3
          resources:
            requests: {cpu: 100m, memory: 256Mi}
            limits: {memory: 256Mi}
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities:
              drop: ["ALL"]
          volumeMounts:
            - {name: tmp, mountPath: /tmp}
      volumes:
        - name: tmp
          emptyDir: {sizeLimit: 64Mi}
```

## Namespace enforcement

Label namespaces so the API server rejects pods that do not meet the profile:

```bash
kubectl label namespace shop \
  pod-security.kubernetes.io/enforce=restricted \
  pod-security.kubernetes.io/warn=restricted \
  pod-security.kubernetes.io/audit=restricted
```

Roll out with `warn` and `audit` first (they never block), read the warnings from
`kubectl apply`, fix the workloads, then add `enforce`. This changes cluster behaviour:
the user applies it.

## Common breakages after hardening

| Symptom | Cause | Fix |
| --- | --- | --- |
| `container has runAsNonRoot and image will run as root` | Image USER is root or a name | Set `runAsUser` to a numeric uid the image supports |
| `Read-only file system` in logs | App writes to /tmp, cache or pid files | Mount `emptyDir` at that path |
| `bind: permission denied` on port 80 | Dropped NET_BIND_SERVICE | Listen on 8080 (Service maps 80 -> 8080) |
| Volume files not writable | uid mismatch | `fsGroup` or an init step that sets ownership |
