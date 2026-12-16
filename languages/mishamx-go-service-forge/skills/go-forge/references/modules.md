# Profiles and modules

## Profiles

| Profile | Commands generated | Default modules | Allowed modules | Image `CMD` |
|---|---|---|---|---|
| `service` | `serve`, `version` (+ `migrate` with db, + `worker` with kafka) | `db,http` | any; needs `http` and/or `grpc` | `serve` |
| `worker` | `worker`, `version` (+ `migrate` with db) | `db` | `db`, `cache`, `kafka` | `worker` |
| `cli` | `version`, `example` (sample subcommand with a test) | none | `db`, `cache` | none (`--help`) |

The `worker` command is a Kafka consumer group when module `kafka` is present, otherwise a
ticker loop (`worker.interval`) with a `tick(ctx)` function to fill in.

## Modules

| Module | Files added | Config keys | Libraries (pinned in `scripts/versions.env`) |
|---|---|---|---|
| `db` | `cmd/migrate.go`, `pkg/database/{database,tx,migrate}.go` + tests, `migrations/<ts>_init.sql` | `db.*`, `migrate.*` | `jackc/pgx/v5`, `rubenv/sql-migrate` |
| `cache` | `pkg/cache/{cache,inmemory,redis}.go` + tests | `cache.*` | `patrickmn/go-cache`, `redis/go-redis/v9` |
| `http` | `internal/server/http/server.go` + test | `http.*` | `prometheus/client_golang` (only `/metrics`) |
| `grpc` | `internal/server/grpc/server.go` + test, `make proto` target | `grpc.*` | `google.golang.org/grpc` (health, reflection), `google.golang.org/protobuf`; protoc plugins pinned via `V_PROTOBUF`, `V_PROTOC_GEN_GO_GRPC` |
| `kafka` | `internal/consumer/consumer.go` + test, `cmd/worker.go` | `kafka.*` | `segmentio/kafka-go`, `golang.org/x/sync` |

Always present: `main.go`, `cmd/root.go`, `cmd/version.go`, `pkg/config`, `internal/config`
(only when at least one module needs it), `config.yaml`, `Dockerfile`, `Makefile`, `README.md`,
`AGENTS.md` (+ `CLAUDE.md` symlink), `.gitignore`, `.dockerignore`, `.env.example`.

## Template flags

`scripts/bootstrap.sh` turns parameters into flags consumed by `scripts/render.sh`:

| Flag | Set when |
|---|---|
| `db`, `cache`, `http`, `grpc`, `kafka` | the module is selected |
| `profile_service`, `profile_worker`, `profile_cli` | the profile |
| `serve` | `http` or `grpc` is selected |
| `workercmd` | profile `worker`, or module `kafka` |
| `private` | `--private` was given |

Rendering a single file by hand, e.g. to add the cache module to an existing project
generated with `service` + `db,http`:

```bash
cd <project>
S=<skill-dir>
export MODULE=github.com/acme/billing BINARY=billing PREFIX=BLN PROFILE=service DEFAULT_CMD=serve
export FLAGS="profile_service db http cache serve"
source $S/scripts/versions.env
for f in cache.go inmemory.go redis.go cache_test.go redis_integration_test.go; do
  mkdir -p pkg/cache && $S/scripts/render.sh $S/assets/modules/cache/pkg/cache/$f > pkg/cache/$f
done
$S/scripts/render.sh $S/assets/project/internal/config/config.go > internal/config/config.go
$S/scripts/render.sh $S/assets/project/config.yaml > config.yaml      # review the diff first
go get github.com/patrickmn/go-cache@$V_GOCACHE github.com/redis/go-redis/v9@$V_GOREDIS && go mod tidy
```

Re-rendering `config.yaml`, `cmd/serve.go`, `README.md` or `.env.example` overwrites local
edits: diff against the current file and merge instead of replacing blindly.

## HTTP routers

The `http` module uses `net/http` with the Go 1.22+ pattern syntax (`"GET /path"`), which
covers most services without a dependency. Any `http.Handler` can be passed to
`httpserver.New` instead of the `ServeMux`, so gin, chi or echo drop in without touching the
server package:

```go
r := gin.New()
r.Use(gin.Recovery())
httpSrv := httpserver.New(config.HTTP(), r)
```

Probes (`/healthz`, `/readyz`) and `/metrics` stay on the wrapper regardless of the router.
