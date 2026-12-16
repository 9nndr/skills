# Rust skill survey — what the public Rust skills teach, and what `rust-expert` v3.0 took from them

**Date:** 2026-09-12 · **By:** Claude (Fable) for Michel Abboud · **Why:** Michel's instruction while rust-expert v3.0 was being written — "check the web for rust dev skills, compare what we have, improve according to what you learn; keep reference to all of them; the ultimate skill is the best parts, the important parts, with no noise."
**Method:** web search for Claude Code / Codex Rust skills and agents, then every candidate's source file fetched from its repository and reduced to a one-line-per-rule list. Install counts are from the Claude Skills Hub ranking of 2026-07-06; stars and last push from the GitHub API on 2026-09-12. Thirteen sources; nothing was taken on a summary alone.

## 1. The sources

| # | Source | Shape · size | Claims | Signal |
|---|---|---|---|---|
| 1 | [wshobson/agents](https://github.com/wshobson/agents) — `rust-pro` agent, `rust-async-patterns` skill (+ `references/details.md`) | 39.6K★ repo; skill 18.3K installs (most-installed Rust skill) | "Rust 1.75+"; `model: opus` | The agent is a capability list ("master X, leverage Y") with no rules; the async skill's do/don't list is short and right (no `thread::sleep` in async, no lock across await, bound spawns with semaphores, `Send` bounds); its details file has the channel-choice table and `JoinSet` / `buffer_unordered` / `CancellationToken` patterns. |
| 2 | [apollographql/skills `rust-best-practices`](https://github.com/apollographql/skills/tree/main/skills/rust-best-practices) — SKILL.md + nine reference chapters | 112★; 17.9K installs | "Rust 1.70+" | The best-written source: chapter 1 (idioms), 2 (clippy discipline), 4 (error handling), 5 (testing) are engineering judgement, not transcription — `_else` variants to defer allocation, `.sum()` over `.fold()`, "duplication is cheaper than the wrong abstraction", DAMP tests, `insta` redactions, "doctests do not run under nextest". |
| 3 | [leonardomso/rust-skills](https://github.com/leonardomso/rust-skills) — one SKILL.md, 265 rules in 26 categories | 504★, pushed 2026-06 | edition 2024 aware (`unsafe extern`, `#[unsafe(no_mangle)]`) | Exhaustive and mostly correct; the unsafe, API-design, numeric-safety, serde, observability and naming categories are the best checklists found. Too long to load per invocation; the right use is as a source to distil from. |
| 4 | [actionbook/rust-skills](https://github.com/actionbook/rust-skills) — router + 37 sub-skills (`m01`–`m15`, `unsafe-checker`, `coding-guidelines`, domain-*) | — | `rust-version = "1.85"` default, `[lints.clippy] pedantic = "warn"` | The "error code → design question" framing (`E0277 Send`: *should this type cross threads?*) is the one idea nobody else has. Some advice is dated: `parking_lot` over `std::sync::Mutex` and `crossbeam::channel` over `std::sync::mpsc` as blanket rules (std has been futex- and crossbeam-based since 1.62 / 1.67). |
| 5 | [Jeffallan/claude-skills `rust-engineer`](https://github.com/Jeffallan/claude-skills/tree/main/skills/rust-engineer) | 11.4K★ repo; 5.4K installs | "Rust 2021 edition" | The five-step workflow (analyze ownership → design traits → implement safely → handle errors → validate) and the "output = types, impl, errors, tests, rationale" template. Knowledge is 2021-era. |
| 6 | [VoltAgent/awesome-claude-code-subagents `rust-engineer`](https://github.com/VoltAgent/awesome-claude-code-subagents/blob/main/categories/02-language-specialists/rust-engineer.md) | — | "Rust 2021 edition" | Context-gathering questions (workspace, targets, unsafe policy, runtime) and a quality checklist; otherwise a persona. |
| 7 | [laurigates/claude-plugins `rust-plugin`](https://github.com/laurigates/claude-plugins/tree/main/rust-plugin) — `clippy-advanced`, `cargo-nextest`, `cargo-worktree-builds`, `rust-development`, `cargo-llvm-cov` | — | `thiserror = "1.0"` (stale), `criterion 0.5` (stale) | The `[workspace.lints]` block with `priority = -1` on groups and the restriction-lint set (`unwrap_used`, `dbg_macro`, `print_stdout`, `todo`…); `clippy.toml` `disallowed-methods` as a policy tool; nextest `[test-groups]` with `max-threads`; the shared-target-dir pattern for worktrees. Its `#[inline(always)]` "for hot paths" contradicts measure-first. |
| 8 | [mohitmishra786/low-level-dev-skills](https://github.com/mohitmishra786/low-level-dev-skills/tree/main/skills/rust) — `cargo-workflows`, `rust-build-times`, `rust-profiling` (+ ffi, no_std, cross, debugging) | — | `resolver = "2"` era | Build-time and profiling recipes with numbers: `--timings`, proc-macro crates block downstream, `sccache`, mold ~5–10× ld, `debug = 1`, `CARGO_INCREMENTAL=0` for full rebuilds; `perf` / `flamegraph` / `heaptrack` / `cargo bloat` / `cargo llvm-lines` commands. |
| 9 | [zircote/rust-lsp](https://github.com/zircote/rust-lsp) | v0.1.2 | — | Not a skill but a hook set: fmt / check / clippy / `test --no-run` on every `.rs` edit; audit, deny, machete, semver-checks, geiger on manifest changes. The idea, not the plugin, was taken. |
| 10 | [gakonst/dotfiles `rust`](https://claude-plugins.dev/skills/@gakonst/dotfiles/rust) | source 404 on 2026-09-12; only the directory's summary was readable | — | The CI recipe: `cargo fmt --all --check`, clippy `--locked -D warnings`, `nextest --no-fail-fast`, `cargo hack check --feature-powerset --depth 1`, `cargo doc --no-deps` with docsrs flags, MSRV pinned build, `taiki-e/install-action`, mold/sccache; pitfalls "skipping `--locked` causes feature drift", "RUSTFLAGS unset lets warnings slip". |
| 11 | [The Prompt Shelf — Claude Code for Rust projects (2026)](https://thepromptshelf.dev/blog/claude-code-rust-projects-guide-2026/) | article | — | The observed failure modes of AI-written Rust (unwrap in libraries, `Arc<Mutex>` mixed with `Rc<RefCell>` in async, unsafe without a comment, new error enums defined inline instead of the crate's) and the `PostToolUse` → `cargo check` hook. Its "use `tokio::sync::Mutex` in async" is too blunt (see §3). |
| 12 | [7 CLAUDE.md rules that make AI write idiomatic Rust](https://dev.to/olivia_craft/7-claudemd-rules-that-make-ai-write-idiomatic-rust-not-c-in-disguise-5h0e) | article | — | Owned types in `pub` signatures (lifetimes there are a semver contract); `#![deny(unsafe_code)]` by default; pedantic + nursery in CI; CI greps for `unwrap`; never mock the database. |
| 13 | [Claude Skills Hub — best Rust skills](https://claudeskills.info/best/rust-skills/) | ranking | — | Only the install ranking was used, to choose what to read. |

Not reachable or not usable: `awesomeskill.ai` `rust-developer` ("6 months of code reviews on the Catalyst project") — the marketplace page describes but does not contain the skill and no repository was found; `terraphim/codex-skills` — repository returns 404.

## 2. What every serious source agrees on

These appear, in the same shape, in at least four of the thirteen. They are the spine of v3.0:

1. `thiserror` for libraries, `anyhow` for binaries; never `anyhow` in a library; context at boundaries.
2. No `unwrap()` / `expect()` in library or production paths; `expect` only for invariants the types cannot express; tests may.
3. `&str` / `&[T]` parameters; borrow before clone; clone deliberately.
4. Every `unsafe` block has a `// SAFETY:` comment; every `unsafe fn` a `# Safety` section; the block is minimal; Miri in CI.
5. Never hold a lock guard across `.await`; never block the runtime (`spawn_blocking`, `tokio::time::sleep`, `tokio::fs`).
6. `cargo clippy --all-targets --all-features -- -D warnings` (or its config equivalent) with lint levels in `Cargo.toml`, suppression by `#[expect]` with a reason, never a blanket crate-root `#[allow]`.
7. `cargo nextest` as the runner, with `cargo test --doc` run separately because nextest does not run doctests.
8. Bounded concurrency: `JoinSet`, bounded channels, `Semaphore`; `CancellationToken` for shutdown; `select!` only on cancel-safe futures.
9. Measure before optimizing; `#[inline]` only with a benchmark; `--release` for every measurement.
10. `tracing`, not `println!`; libraries never install a subscriber; never log secrets.

## 3. What v3.0 took, and from where

| Added to v3.0 | From |
|---|---|
| *Before you write* checklist — reuse the crate's error type, never mix runtimes, match the lint config and CI | 6, 11 |
| *Order of work* (ownership → types → implement → errors → validate) | 5 |
| The eight-step **CI gate**: `--locked` everywhere, `cargo hack --feature-powerset`, `cargo doc` with `-D warnings` as a gate, MSRV check, `cargo deny` + `cargo audit`, `cargo semver-checks`; `taiki-e/install-action`, `Swatinem/rust-cache` | 10, 2, 7, 8 |
| nextest does not run doctests → `cargo test --doc` in CI; `[test-groups]` `max-threads = 1` for database tests | 2, 7 |
| The **`[lints]` block** with `priority = -1` on groups and the restriction set (`undocumented_unsafe_blocks`, `await_holding_lock`, `unwrap_used`, `dbg_macro`, `print_stdout`, `todo`); `clippy.toml` `disallowed-methods` as policy; `unexpected_cfgs` with `check-cfg` | 7, 3, 12 |
| **Unsafe policy**: `unsafe_code = "forbid"` default, `"warn"` + `unsafe_op_in_unsafe_fn = "deny"` where needed, `SAFETY:` / `# Safety` made mandatory by the lint, `MaybeUninit` not `zeroed`, isolate in `sys` / `ffi`, `bindgen` / `cbindgen` | 3, 4, 11, 12 |
| **Async rules**: no guard across `.await` — with the correction that `std::sync::Mutex` is preferred for short sections and `tokio::sync::Mutex` only when the guard spans an await (Tokio's own guidance); bounded fan-out; channel picks (`mpsc` / `oneshot` / `watch` / `broadcast`); `try_join!`; grace period after cancel; `E0277 Send` as a design question; `async fn` in traits native since 1.75; `tokio-console` | 1, 3, 4 |
| **Public API** rules: owned types in `pub` signatures, `#[non_exhaustive]`, `#[must_use]`, `From` not `Into`, `TryFrom` for narrowing, no truncating `as`, `NonZero`, `#[repr(transparent)]` at FFI, additive features with `dep:`, `serde` behind a feature | 3, 12 |
| Naming (`as_` / `to_` / `into_`, no `get_`, acronyms as words); serde attributes; observability rules; doc sections and `// TODO(#issue)` | 3, 2, 4 |
| **Build performance and shared hosts**: `--timings`, proc-macro crates block downstream, `sccache`, mold config, `debug = 1`, `CARGO_INCREMENTAL=0` for one-shot gates, shared `build-dir` / `CARGO_TARGET_DIR` across worktrees, bounded cargo commands and one build at a time on a shared box (the last two are this fleet's own carved laws, generalised) | 8, 7, and this fleet's experience |
| **Performance work**: `criterion` / `divan` baselines, `cargo flamegraph` on release with `debug = 1`, `perf stat`, `samply`, `heaptrack` / `dhat`, `cargo bloat`, `cargo llvm-lines`; the cheap wins (`with_capacity`, no intermediate `collect`, `entry`, buffered I/O, boxed large variants, faster hasher) | 8, 2, 3 |
| Compiler-error-code triggers (`E0382`, `E0499`, `E0502`, `E0505`, `E0506`, `E0507`, `E0597`, `E0277`, `E0308`, `E0373`, `E0515`, `E0716`) and the phrases "borrow checker", "does not live long enough", "cannot be sent between threads safely" | 4 (the routing-by-error-code idea) |
| The `PostToolUse` → `cargo check -p <crate>` hook as a one-line suggestion | 11, 9 |
| Testing conventions: sentence-style names, one behaviour per test, `rstest`, `proptest`, `insta` with redactions only for generated output, `#[ignore = "why"]`, never mock the database (`#[sqlx::test]`, `testcontainers`), doctests use `?` | 2, 3, 12 |

## 4. What was rejected, and why

| Rejected | Source | Reason |
|---|---|---|
| "Rust 1.70+" / "1.75+" / "2021 edition" personas | 1, 2, 5, 6 | Stale; v3.0 states the real toolchain (1.98) and per-feature floors. |
| `tokio = { features = ["full"] }` as the default dependency line | 1 | Pulls every feature into every binary; name the features. |
| `tokio::sync::Mutex` as the default lock in async code | 11 | Tokio's docs say the std mutex is usually preferable; the async mutex is for guards that must span an await. v3.0 carries the nuance. |
| `parking_lot::Mutex` over `std::sync::Mutex`; `crossbeam::channel` over `std::sync::mpsc` as blanket rules | 4 | std's mutex is futex-based since 1.62 and its mpsc is crossbeam's implementation since 1.67; switch only with a measurement. |
| `#[inline(always)]` "for guaranteed inlining in hot paths" | 7 | Contradicts measure-first; `#[inline]` only with a benchmark. |
| `indexmap::IndexMap` disallowing `HashMap`; `std::env::var_os` disallowing `var` | 7 | Project-specific policies, not Rust idioms. |
| `#![warn(clippy::all)]` / `#![deny(...)]` crate-root attributes as the way to configure lints | 4, 7 | `[lints]` in `Cargo.toml` (1.74+) is the current mechanism and inherits across a workspace. |
| `Runtime::new().unwrap()` in examples; `thiserror = "1.0"`; `criterion = "0.5"`; `quickcheck` | 7 | Stale or contradicts the no-unwrap rule; current pins are thiserror 2.x, criterion 0.8, proptest. |
| Cranelift dev backend | 8 | Nightly-only. |
| "80%+ coverage on library crates" | 11 | A number is not a test strategy; quality theater. |
| `async_trait` as the default for async traits | 1 | Native since 1.75; `async_trait` only when `dyn` is needed. |
| `cargo tarpaulin` | 1 | `cargo llvm-cov nextest` is the maintained path. |
| 600-line "Core Expertise" textbooks (ours, and the equivalents in 5 and 6) | — | Every model knows The Book; tokens per invocation are the cost, and they teach 2018-era shapes. |
| The shared-target-dir "stale rlib → `touch src/lib.rs`" workaround | 7 | Could not be verified; `build.build-dir` (1.91) is the supported answer to the same problem. |
| A `[profile.miri]` Cargo profile | our own v2 | Unverified that `cargo miri` honours it; dropped until proven. |

## 5. Result

v3.0 is 34.5 KB, the same size as v2.0.1 — but the 600-line textbook is gone and its space now holds what v2 lacked: a before-you-write checklist, a CI gate, a lint block, an unsafe policy, async rules with the correct lock nuance, public-API and numeric-safety rules, shared-host build discipline, a measurement toolchain, one row of knowledge per stable release, an ecosystem table with MSRVs, and error-code triggers. Every version claim in it was measured on 2026-09-12, and the *Maintenance* section tells the refresh skill what to touch and when to stamp.

The one thing none of the thirteen sources has, and v3.0 does: **a per-release knowledge table that a refresh can maintain mechanically.** Every other skill encodes its Rust version as a persona string and drifts.
