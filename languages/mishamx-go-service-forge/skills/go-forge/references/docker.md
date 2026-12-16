# Dockerfile and image conventions

The generated `Dockerfile` is a three-stage BuildKit build. One image serves every role of
the service; the role is chosen by the command.

```
builder  golang:<GO_VERSION>   go mod download → COPY . → go vet, go test -short → static build
gosec    FROM builder          go run gosec@<V_GOSEC> ./...   (no network for modules: cache reused)
final    scratch               /app, /config.yaml, CA certs, /tmp, [migrations/], USER 65534
```

## Why it is shaped this way

- **Tests inside the build** guarantee the image was never produced from code that fails its
  unit tests, independent of CI configuration.
- **gosec as a stage** makes the security scan a hard dependency: the final stage copies the
  binary from the `gosec` stage, so BuildKit cannot skip it. The scanner version is pinned via
  `V_GOSEC`; it runs with `go run` from the builder image, so it uses the same Go toolchain
  and the already downloaded module cache. No second base image, no credentials.
- **scratch** keeps the image to the binary plus the files it reads at run time. The binary
  is built with `CGO_ENABLED=0 -trimpath -ldflags "-s -w"` and the `timetzdata` tag, so no
  libc, zoneinfo or shell is needed. `/tmp` is created empty for libraries that expect it.
- **Generated protobuf code** (`api/gen`, module `grpc`) is excluded from the scan with
  `-exclude-dir=api/gen`: protoc-gen-go uses `unsafe` by design and the findings cannot be
  fixed; hand-written code is always scanned.
- **Non-root** (`USER 65534:65534`) by default; nothing in the image needs root.
- **CA certificates** are copied from the builder so outbound TLS (databases with
  `verify-ca`, HTTPS APIs) works.
- **`config.yaml` in the image** provides defaults; production values come from environment
  variables with the service prefix. Secrets never enter the image.
- **`COPY migrations`** is rendered only with module `db`. A project without migrations has
  no `migrations/` directory and no such line.

## Private modules

When `--private 'host/org/*'` is given, the builder sets `GOPRIVATE` and downloads modules
with the netrc mounted as a BuildKit secret, which never lands in a layer:

```bash
docker build --secret id=netrc,src=$HOME/.netrc -t svc:local .
make docker-build     # the Makefile adds the secret automatically
```

Without `--private` the Dockerfile keeps the two lines as a commented example; enable them
when a private dependency appears instead of copying credentials into the image.

## Build arguments

| ARG | Default | Purpose |
|---|---|---|
| `GO_VERSION` | from `versions.env` | base image tag |
| `VERSION` | `dev` | injected into `cmd.version` (shown by `<binary> version`) |
| `COMMIT` | `none` | injected into `cmd.commit` |

`make docker-build` fills `VERSION` from `git describe` and `COMMIT` from `git rev-parse`.

## Running the image

```bash
docker run --rm svc:local version
docker run --rm -e SVC_DB_HOST=db -e SVC_DB_PASSWORD=... svc:local migrate
docker run --rm -p 8080:8080 -e SVC_LOG_FORMAT=json svc:local serve
docker run --rm -e SVC_KAFKA_BROKERS=kafka:9092 svc:local worker
```

In Kubernetes the same image runs as a Deployment (`serve`), a second Deployment (`worker`)
and a Job or init container (`migrate`). Probes: `GET /healthz` and `GET /readyz` for HTTP,
`grpc.health.v1.Health` for gRPC.
