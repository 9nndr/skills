# {{BINARY}}

> Describe what the service does in two or three sentences.

Generated with [go-forge](https://github.com/mishamx/go-service-forge) (profile `{{PROFILE}}`). Rules for contributors and coding agents: [AGENTS.md](AGENTS.md).

## Requirements

- Go {{GO_VERSION}}+
- Docker with BuildKit (for `make docker-build`)
{{#if db}}
- PostgreSQL 14+
{{/if}}
{{#if cache}}
- Redis 6+ (optional; the in-memory driver is the default)
{{/if}}
{{#if kafka}}
- Kafka 2.8+
{{/if}}

## Configuration

Defaults live in [`config.yaml`](config.yaml). Every key can be overridden by an environment
variable `{{PREFIX}}_<KEY>` where dots are replaced by underscores. A config file is looked up at
`./config.yaml`, then `$HOME/config.yaml`, or passed explicitly with `--config path`.

```
# Logging
{{PREFIX}}_LOG_LEVEL=info                      # trace, debug, info, warn, error
{{PREFIX}}_LOG_FORMAT=text                     # text, json
{{#if http}}

# HTTP server
{{PREFIX}}_HTTP_ADDR=:8080
{{PREFIX}}_HTTP_READ_TIMEOUT=10s
{{PREFIX}}_HTTP_WRITE_TIMEOUT=30s
{{PREFIX}}_HTTP_SHUTDOWN_TIMEOUT=10s
{{/if}}
{{#if grpc}}

# gRPC server
{{PREFIX}}_GRPC_ADDR=:9090
{{/if}}
{{#if db}}

# PostgreSQL
{{PREFIX}}_DB_HOST=127.0.0.1
{{PREFIX}}_DB_PORT=5432
{{PREFIX}}_DB_NAME={{BINARY}}
{{PREFIX}}_DB_USER={{BINARY}}
{{PREFIX}}_DB_PASSWORD=
{{PREFIX}}_DB_MAX_CONNECTIONS=10
{{PREFIX}}_DB_MAX_LIFETIME=30m
{{PREFIX}}_DB_SSL_MODE=disable                 # disable, require, verify-ca, verify-full
{{PREFIX}}_DB_SSL_ROOT_CA=                     # CA certificate path (verify-ca, verify-full)
{{PREFIX}}_DB_SSL_CLIENT_CRT=                  # client certificate path (mutual TLS)
{{PREFIX}}_DB_SSL_CLIENT_KEY=                  # client key path (mutual TLS)

# Migrations
{{PREFIX}}_MIGRATE_DIR=./migrations
{{PREFIX}}_MIGRATE_MAX_ATTEMPTS=10
{{PREFIX}}_MIGRATE_DELAY=1s
{{/if}}
{{#if cache}}

# Cache (Redis integration test: TEST_REDIS_ADDR=127.0.0.1:6379 make test-integration)
{{PREFIX}}_CACHE_TYPE=inmemory                 # inmemory, redis
{{PREFIX}}_CACHE_REDIS_ADDR=127.0.0.1:6379
{{PREFIX}}_CACHE_REDIS_PASSWORD=
{{PREFIX}}_CACHE_REDIS_DB=0
{{PREFIX}}_CACHE_INMEMORY_DEFAULT_EXPIRATION=5m
{{PREFIX}}_CACHE_INMEMORY_CLEANUP_INTERVAL=10m
{{/if}}
{{#if kafka}}

# Kafka consumer
{{PREFIX}}_KAFKA_BROKERS=127.0.0.1:9092        # comma-separated
{{PREFIX}}_KAFKA_GROUP_ID={{BINARY}}
{{PREFIX}}_KAFKA_TOPICS=                       # comma-separated
{{/if}}
{{#if workercmd}}
{{#unless kafka}}

# Worker
{{PREFIX}}_WORKER_INTERVAL=10s
{{/if}}
{{/if}}
```

Copy [`.env.example`](.env.example) to `.env` for local runs; `make run` loads it.

## Commands

One binary and one container image serve every role; the command selects the role.

```bash
./bin/{{BINARY}} --help
./bin/{{BINARY}} version
{{#if profile_service}}
./bin/{{BINARY}} serve                 # start the server (default command of the image)
{{/if}}
{{#if workercmd}}
./bin/{{BINARY}} worker                # start the background worker
{{/if}}
{{#if db}}
./bin/{{BINARY}} migrate               # apply all pending migrations
./bin/{{BINARY}} migrate down 1        # roll back the last migration
./bin/{{BINARY}} migrate --max-attempts 5 --delay 2s --dir ./migrations
{{/if}}
./bin/{{BINARY}} --config /etc/{{BINARY}}/config.yaml version
```

## Development

```bash
make build              # bin/{{BINARY}}
make test               # unit tests (offline, with -race)
{{#if db}}
make test-integration   # tests tagged `integration`; TEST_DB_DSN=... points at a scratch database
make migrate            # apply migrations using .env
{{/if}}
make lint               # golangci-lint
make secure             # gosec
make docker-build       # image {{BINARY}}:local — vet, unit tests, gosec, scratch
```

### Docker image

The [`Dockerfile`](Dockerfile) is a multi-stage build: `builder` runs `go vet` and unit tests and
compiles a static binary; `gosec` scans the sources and fails the build on findings; the final
`scratch` image contains only the binary, `config.yaml`, CA certificates
{{#if db}}
and `migrations/`, and runs as an unprivileged user.
{{else}}
and nothing else, and runs as an unprivileged user.
{{/if}}

```bash
docker run --rm {{BINARY}}:local version
{{#if db}}
docker run --rm -e {{PREFIX}}_DB_HOST=db -e {{PREFIX}}_DB_PASSWORD=... {{BINARY}}:local migrate
{{/if}}
docker run --rm -e {{PREFIX}}_LOG_FORMAT=json {{BINARY}}:local {{DEFAULT_CMD}}
```
{{#if http}}

### HTTP endpoints

| Path | Purpose |
|---|---|
| `GET /healthz` | liveness: the process is up |
| `GET /readyz` | readiness: dependencies are reachable |
| `GET /metrics` | Prometheus metrics |

Register application routes in `cmd/serve.go` on the `mux` passed to the server.
{{/if}}
{{#if grpc}}

### gRPC

The server registers `grpc.health.v1.Health` and reflection, so `grpcurl -plaintext localhost:9090 list`
works out of the box. Service definitions live in `api/proto/<name>/v1/*.proto` and generated code in
`api/gen/<name>/v1/` (same relative layout, `paths=source_relative`):

```bash
make proto      # installs protoc-gen-go / protoc-gen-go-grpc at pinned versions into ./bin and runs protoc
```

Register the service in `cmd/serve.go`:

```go
pb.Register<Name>Server(grpcSrv.Server(), handlers.New<Name>(svc))
```

Generated code under `api/gen` is committed and excluded from gosec (it uses `unsafe` by design).
{{/if}}
{{#if db}}

### Database SSL

| `{{PREFIX}}_DB_SSL_MODE` | Behaviour |
|---|---|
| `disable` | plain connection (local development only) |
| `require` | TLS without certificate verification |
| `verify-ca` | TLS, server certificate must be signed by `{{PREFIX}}_DB_SSL_ROOT_CA` |
| `verify-full` | as `verify-ca` plus hostname check; add `CLIENT_CRT`/`CLIENT_KEY` for mutual TLS |

### Migrations

Files in `migrations/` are named `<unixtime>_<description>.sql` and contain both directions:

```sql
-- +migrate Up
CREATE TABLE example (id BIGSERIAL PRIMARY KEY);

-- +migrate Down
DROP TABLE example;
```

One migration per task; no stored procedures or triggers, all logic lives in Go.

### Integration tests

Tests that need a real database carry the `integration` build tag and are skipped unless
`TEST_DB_DSN` is set (`host=127.0.0.1 dbname={{BINARY}}_test user={{BINARY}} password=... sslmode=disable`).
{{/if}}

## Project structure

```
cmd/                Cobra commands (serve, worker, migrate, version)
internal/config/    viper keys → typed config structs
internal/           handlers, services, repositories, servers, consumers
pkg/                reusable packages without application knowledge
{{#if db}}
migrations/         SQL migrations (sql-migrate)
{{/if}}
config.yaml         defaults; overridable with {{PREFIX}}_* variables
Dockerfile          multi-stage: tests → gosec → scratch
Makefile            build, test, lint, docker-build
```
