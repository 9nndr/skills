# Curated Go agent skills

Portable, normalized Go guidance for coding agents. Each skill is self-contained under `skills/<name>/`; supporting references, examples, and evaluation data remain alongside its `SKILL.md`.

## Index

- [`golang-benchmark`](skills/golang-benchmark/SKILL.md) — Go benchmark and profile workflow: `b.Loop`, benchstat, pprof, trace, compiler diagnostics, and regression gates.
- [`golang-cli`](skills/golang-cli/SKILL.md) — Go command-line applications: frameworks, flags, configuration, output, signals, completion, and tests.
- [`golang-code-style`](skills/golang-code-style/SKILL.md) — Practical idiomatic Go style for formatting, control flow, declarations, APIs, comments, zero values, and organization.
- [`golang-concurrency`](skills/golang-concurrency/SKILL.md) — Concurrent Go design and review: goroutines, channels, synchronization, cancellation, bounded work, races, deadlocks, and leaks.
- [`golang-context`](skills/golang-context/SKILL.md) — Correct `context.Context` propagation, cancellation, deadlines, timeouts, values, HTTP handlers, and background work.
- [`golang-continuous-integration`](skills/golang-continuous-integration/SKILL.md) — Go CI/CD guidance for tests, lint, security scans, dependencies, containers, and releases.
- [`golang-data-structures`](skills/golang-data-structures/SKILL.md) — Go slices, maps, strings, arrays, containers, generics, pointers, aliasing, nil values, copying, and representation-aware performance.
- [`golang-database`](skills/golang-database/SKILL.md) — Safe Go database access with `database/sql`, sqlx, and pgx: queries, scanning, transactions, isolation, pooling, migrations, and tests.
- [`golang-dependency-injection`](skills/golang-dependency-injection/SKILL.md) — Explicit Go composition, manual constructors, consumer-owned interfaces, lifecycle ownership, and DI library selection.
- [`golang-dependency-management`](skills/golang-dependency-management/SKILL.md) — Go modules and workspace hygiene: upgrades, MVS, sums, tools, audits, and reproducible dependency changes.
- [`golang-design-patterns`](skills/golang-design-patterns/SKILL.md) — Idiomatic Go patterns for construction, composition, options, errors, retries, lifecycle, and package boundaries.
- [`golang-documentation`](skills/golang-documentation/SKILL.md) — Go doc comments, examples, READMEs, contribution guides, changelogs, and release-facing API docs.
- [`golang-error-handling`](skills/golang-error-handling/SKILL.md) — Go error creation, wrapping, classification, exposure, logging, testing, panic boundaries, and structured mapping.
- [`golang-grpc`](skills/golang-grpc/SKILL.md) — Go gRPC/protobuf contracts, generated code, status errors, streaming, interceptors, deadlines, validation, balancing, and tests.
- [`golang-hexagonal-architecture`](skills/golang-hexagonal-architecture/SKILL.md) — Ports and adapters, dependency direction, policy, orchestration, infrastructure boundaries, and testable composition.
- [`golang-lint`](skills/golang-lint/SKILL.md) — Go linting with gofmt, go vet, golangci-lint, safe fixes, suppressions, and CI review.
- [`golang-modernize`](skills/golang-modernize/SKILL.md) — Evidence-based Go modernization for language, standard library, tests, and tooling.
- [`golang-naming`](skills/golang-naming/SKILL.md) — Idiomatic, searchable names for Go packages, files, identifiers, methods, interfaces, errors, tests, and examples.
- [`golang-observability`](skills/golang-observability/SKILL.md) — Production Go logs, metrics, traces, profiling, alerts, dashboards, and privacy-aware telemetry.
- [`golang-performance`](skills/golang-performance/SKILL.md) — Measurement-driven Go optimization for allocations, CPU, memory, I/O, GC, caching, and workload trade-offs.
- [`golang-popular-libraries`](skills/golang-popular-libraries/SKILL.md) — Evaluate Go libraries by fit, maintenance, API stability, security, licensing, and integration cost.
- [`golang-project-layout`](skills/golang-project-layout/SKILL.md) — Go repository structure, package sizing, commands, internal visibility, modules, workspaces, tests, and configuration.
- [`golang-safety`](skills/golang-safety/SKILL.md) — Go nil/interface traps, conversions, aliasing, concurrent access, ownership, initialization, unsafe use, and error loss.
- [`golang-samber-do`](skills/golang-samber-do/SKILL.md) — `samber/do/v2` generic dependency injection, scopes, providers, lifecycle checks, cloning, and shutdown.
- [`golang-samber-hot`](skills/golang-samber-hot/SKILL.md) — `samber/hot` bounded in-memory caches with eviction, TTL, stale refresh, loaders, sharding, copying, and metrics.
- [`golang-samber-lo`](skills/golang-samber-lo/SKILL.md) — `samber/lo` generic slice/map transforms, tuples, channels, iterators, parallel work, and bounded retry utilities.
- [`golang-samber-mo`](skills/golang-samber-mo/SKILL.md) — `samber/mo` typed Option, Result, Either, Task, and state values with explicit absence and error semantics.
- [`golang-samber-oops`](skills/golang-samber-oops/SKILL.md) — `samber/oops` structured errors with wrapping, codes, context attributes, public messages, traces, and panic recovery.
- [`golang-samber-ro`](skills/golang-samber-ro/SKILL.md) — `samber/ro` asynchronous observable streams, subjects, operators, subscriptions, cancellation, retry, and recovery.
- [`golang-samber-slog`](skills/golang-samber-slog/SKILL.md) — Compose `log/slog` handlers with samber/slog-multi for routing, fanout, sampling, formatting, and middleware.
- [`golang-security`](skills/golang-security/SKILL.md) — Go security review across trust boundaries, injection, crypto, filesystem, network, auth, secrets, privacy, and supply chain.
- [`golang-simplify`](skills/golang-simplify/SKILL.md) — Behavior-preserving Go simplification that protects contracts, error identity, cleanup, concurrency, and performance.
- [`golang-solid-principle-review`](skills/golang-solid-principle-review/SKILL.md) — Idiomatic SOLID review of Go cohesion, variation seams, substitution, interfaces, and dependency direction.
- [`golang-stretchr-testify`](skills/golang-stretchr-testify/SKILL.md) — `stretchr/testify` assertions, fatal preconditions, mocks, suites, polling, and failure diagnostics.
- [`golang-structs-interfaces`](skills/golang-structs-interfaces/SKILL.md) — Go structs, interfaces, methods, constructors, embedding, generics, JSON contracts, copying, and zero values.
- [`golang-testing`](skills/golang-testing/SKILL.md) — Reliable Go unit, integration, benchmark, fuzz, HTTP, and concurrent tests with proportional evidence.
- [`golang-thermonuclear-code-review`](skills/golang-thermonuclear-code-review/SKILL.md) — Strict, evidence-backed Go maintainability review focused on structural simplification and complexity regressions.
- [`golang-troubleshooting`](skills/golang-troubleshooting/SKILL.md) — Evidence-driven diagnosis of Go builds, panics, races, deadlocks, leaks, latency, memory growth, and production anomalies.

## Attribution

The foundational Go skill set was originally created by **Samber** and published in [`samber/cc-skills-golang`](https://github.com/samber/cc-skills-golang). This repository is a curated, normalized derivative; its skills have been edited for portability, consistency, and agent interoperability.

The `golang-thermonuclear-code-review` skill is adapted from the **Cursor team**'s `thermo-nuclear-code-quality-review` skill.
