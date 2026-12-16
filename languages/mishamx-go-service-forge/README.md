# go-service-forge

[Agent Skills](https://agentskills.io) for Go services. The skill **go-forge** scaffolds a
production-ready Go microservice from versioned assets: one binary with Cobra commands
(`serve`, `worker`, `migrate`, `version`), Viper configuration with a unique env prefix,
optional PostgreSQL / cache / HTTP / gRPC / Kafka modules, unit and integration test layout,
and a multi-stage Dockerfile (vet → unit tests → gosec → `scratch`).

It is a generator, not a template repository: you pick a **profile** (`service`, `worker`,
`cli`) and **modules**, and only the code you need is produced, with every library pinned.

## Install

Any agent that supports the Agent Skills standard (Claude Code, Cursor, Codex, Copilot,
Gemini CLI, OpenCode, …) via the [skills CLI](https://skills.sh):

```bash
npx skills add mishamx/go-service-forge            # into the current project
npx skills add mishamx/go-service-forge -g         # globally, for every project
```

Claude Code plugin marketplace:

```
/plugin marketplace add mishamx/go-service-forge
/plugin install go-forge@go-service-forge
```

Manual: copy or symlink `skills/go-forge` into `.claude/skills/` (project) or
`~/.claude/skills/` (user), or the equivalent directory of your agent.

## Use

Ask the agent in the target repository, for example:

> Create a new Go service for order processing with PostgreSQL, HTTP API and Kafka consumer.

The skill derives the module path from `git remote`, proposes an env prefix, checks that
no sibling project uses it, generates the project and verifies it with `go vet`, unit tests
and (when Docker is available) a full image build.

The generator can also be run directly:

```bash
skills/go-forge/scripts/bootstrap.sh \
  --module github.com/acme/orders --profile service --modules db,http,kafka --prefix ORD --dest .
```

## What you get

```
cmd/                 serve | worker | migrate | version   (Cobra)
internal/config/     viper keys → typed config structs
internal/server/     http (probes, /metrics, graceful stop) · grpc (health, reflection)
internal/consumer/   Kafka consumer with at-least-once semantics
pkg/config           Viper bootstrap: config.yaml + <PREFIX>_* env overrides
pkg/database         pgx pool, SSL modes, WithTx, sql-migrate runner with retries
pkg/cache            in-memory / Redis drivers behind one interface
migrations/          <unixtime>_<description>.sql       (only with module db)
Dockerfile           builder (vet, tests) → gosec → scratch, non-root, CA certs
Makefile · README.md · AGENTS.md (+ CLAUDE.md) · config.yaml · .env.example
```

Profiles, modules, conventions and the Dockerfile rationale are documented in
[`skills/go-forge/references/`](skills/go-forge/references).

## Development

```bash
skills/go-forge/scripts/smoke-test.sh --lint            # generate 7 projects, vet, build, test
skills/go-forge/scripts/smoke-test.sh --lint --docker   # plus docker build of each
```

Library versions are pinned in [`skills/go-forge/scripts/versions.env`](skills/go-forge/scripts/versions.env);
bump them there and rerun the smoke test.

## License

MIT
