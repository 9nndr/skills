# Conventions for generated projects

These rules are baked into the assets and restated in each project's `AGENTS.md`. Apply them
when extending a project; they are what make every go-forge service look and operate the same.

## Layout

```
cmd/                 Cobra commands: one file per command, wiring only, no business logic
internal/config/     viper keys → typed structs; the only package that reads viper keys
internal/handlers/   HTTP / gRPC handlers (transport layer)
internal/service/    business logic
internal/repository/ data access (pgx); takes *pgxpool.Pool or pgx.Tx
internal/models/     domain types
internal/server/     http and grpc server wrappers (generated)
internal/consumer/   Kafka consumers (generated); internal/producer/ for producers
pkg/                 reusable, application-agnostic packages (config, database, cache)
migrations/          sql-migrate files (module db)
```

`pkg/*` must stay free of viper, globals and application types so they can be extracted
into a shared library later without changes.

## Configuration and env prefix

- Every service has its own prefix (`BIGA_`, `CRS_`, …). Two services on one host or in one
  `.env` must never share a prefix; `scripts/check-prefix.sh` guards this at generation time.
- `config.yaml` is the complete list of keys with safe local defaults; secrets stay empty there.
- Flags are bound with `viper.BindPFlag` where a command needs overrides (see `cmd/migrate.go`):
  precedence is flag > env > config file > default.
- Durations are written as Go durations (`10s`, `5m`), never as bare numbers.

## Logging

- logrus, stdout, one event per line, structured fields over string formatting.
- `text` locally, `json` on servers (`<PREFIX>_LOG_FORMAT=json`).
- Never log credentials or full DSNs; `database.Config.Redacted()` exists for that.
- Access logs for HTTP are `debug` level and skip probes and `/metrics`.

## Database

- No logic in the database: no stored procedures, no triggers, no business rules in SQL.
- One migration per task. Until that task's migration is merged, edit it instead of adding
  a second one. Both `-- +migrate Up` and `-- +migrate Down` must be filled.
- File names: `<unixtime>_<description>.sql`, timestamp from `date +%s`.
- `migrate` runs as a separate step (init container, Job, CI stage); the server never
  migrates on start.
- Transactions go through `database.WithTx`; repositories never call `Begin` themselves.
- Money: `NUMERIC` + `shopspring/decimal` (register `pgx-shopspring-decimal` in
  `AfterConnect`) when fractional amounts are needed; `BIGINT` minor units otherwise.

## Tests

- Every exported function or method has a unit test next to it (`_test.go`, same package).
- `go test -short ./...` must pass offline; the Docker build runs exactly this.
- Anything that needs PostgreSQL, Redis, Kafka or the network: `//go:build integration` as
  the first line, skipped when its `TEST_*` variable is unset, run with `make test-integration`.
- Use `testify/require`; prefer table tests for parsing and validation logic.
- Reset global viper in tests that touch it (`viper.Reset()` in setup and `t.Cleanup`).

## Code quality gates

`go vet`, `gofmt`, `golangci-lint run`, `gosec ./...` must all pass. The Docker build runs
vet, unit tests and gosec, so a finding blocks the image. Fix the code rather than adding
`#nosec`; if a suppression is unavoidable, justify it in a comment on the same line.

## Shutdown

Long-running commands use `signal.NotifyContext(ctx, os.Interrupt, syscall.SIGTERM)` and an
`errgroup`; every server's `Run(ctx)` returns on cancellation after a graceful stop. Workers
check `ctx.Done()` inside long iterations. Kafka offsets are committed only after a handler
succeeds, so handlers must be idempotent.

## Documentation

`README.md` lists every environment variable, every command and every public endpoint or
topic. Update it in the same change that adds them. `AGENTS.md` is the short rulebook for
coding agents; `CLAUDE.md` is a symlink to it.
