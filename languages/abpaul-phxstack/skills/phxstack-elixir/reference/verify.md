# Verification Loop

Project-aware verification for Elixir/Phoenix. Reads `mix.exs` and `.check.exs` to discover tools, test commands, and custom aliases before running anything.

## Iron Laws

1. **Discover before running** — Read `mix.exs` first; never run `mix credo` if credo isn't a dependency
2. **Prefer ex_check** — If `:ex_check` + `.check.exs` exists, `mix check` replaces individual steps
3. **Prefer project aliases** — If `mix ci` or composite alias exists, use it over individual steps
4. **Run in order** — Later steps assume earlier ones pass
5. **Ask before E2E tests** — Unit tests run automatically; E2E/integration tests need user confirmation
6. **NEVER report success without showing actual command output** — "should work" is not verification

## Step 0: Project Discovery (ALWAYS FIRST)

Read `mix.exs` — extract `deps/0`, `aliases/0`, and `cli/0` (for `preferred_envs`). Also check for `.check.exs`.

**Discover tools** (deps): `:credo`, `:dialyxir`, `:sobelow`, `:ex_check`, `:excoveralls`, `:boundary`

**Discover test commands** (aliases + deps):

- Unit: `mix test` (always), or custom alias like `mix test.with_coverage`
- E2E: `mix playwright.test`, `mix cypress.run`, or similar (check `preferred_envs` for `MIX_ENV`)
- Fast E2E: `mix playwright.run` (skips setup — for re-runs)

**Discover composite runner**: If `.check.exs` exists, read it — `mix check` may handle compile, format, credo, test, dialyzer, sobelow, and more.



# Project Discovery for Verification

How to analyze `mix.exs` and adapt the verification sequence to what the project actually has.

## Reading mix.exs

Read the project's `mix.exs` file. Extract three sections:

1. **`deps/0`** — list of dependencies (what tools are available)
2. **`aliases/0`** — custom mix task aliases (composite commands, test variants)
3. **`cli/0`** — `preferred_envs` mapping (newer Elixir pattern for custom MIX_ENV)

Also check for:

- `project/0 [:preferred_cli_env]` — older pattern for custom MIX_ENV
- `project/0 [:dialyzer]` — dialyzer config (paths, ignore files)
- `project/0 [:test_coverage]` — coverage tool config
- `project/0 [:test_paths]` — per-env test paths (E2E tests may be in separate dirs)
- `.check.exs` — ex_check configuration file

### cli/0 vs project/0 preferred_cli_env

Modern Elixir projects use `cli/0` with `preferred_envs`:

```elixir
def cli do
  [
    preferred_envs: [
      check: :test,
      credo: :test,
      sobelow: :test,
      coveralls: :test,
      "playwright.test": :int_test,
      "playwright.run": :int_test
    ]
  ]
end
```

Older projects use `project/0 [:preferred_cli_env]` instead. Check both.

## Dependency Detection

Search the deps list for these tool dependencies:

| Dependency | Enables | Verification Command |
|------------|---------|---------------------|
| `:credo` | Static analysis | `mix credo --strict` |
| `:dialyxir` | Type checking | `mix dialyzer` |
| `:sobelow` | Security scan | `mix sobelow --config` |
| `:ex_check` | Composite checker | `mix check` (orchestrates all) |
| `:excoveralls` | Test coverage | Coverage-enabled test alias |
| `:boundary` | Context boundaries | `mix compile` with `:boundary` compiler |
| `:mix_audit` | Dependency audit | `mix deps.audit` |
| `:phoenix_test_playwright` | E2E Playwright | `mix playwright.test` (custom env) |
| `:phoenix_test` | Integration tests | Often paired with E2E setup |


Search for the atom name (`:credo`, `:dialyxir`, etc.) in the deps function body.

## ex_check + .check.exs (Priority Path)

If `:ex_check` is installed, check for `.check.exs` at the project root.
This file defines the full verification pipeline:


When `.check.exs` exists: run `mix check` instead of individual steps.
Only add steps NOT covered by `.check.exs` (typically E2E tests).

## Test Command Discovery

Projects often have multiple test commands for different purposes.
Discover ALL of them from aliases and deps:


### Categorize discovered test commands

| Category | Examples | Auto-run? |
|----------|----------|-----------|
| Unit | `mix test`, `mix test.with_coverage` | Yes (core verification) |
| E2E | `mix playwright.test`, `mix cypress.run` | Ask user first |
| Fast E2E | `mix playwright.run` | Offer as faster alternative |
| Coverage | `mix coveralls`, `mix test --cover` | Offer after unit pass |


When running these commands, ensure the correct `MIX_ENV` is used.

## Decision Logic

### IMPORTANT: Validate before adopting

Before using ANY discovered alias or composite command:

1. **Check `mix.lock`** — dependency must be fetched, not just in `mix.exs`
2. **Try running it** — if exit code != 0 with "not found" or dep error, fall back
3. **Log fallback**: "mix check failed (not installed locally), using individual steps"

Common failure: `mix.exs` has `{:ex_check, ...}` but user hasn't run `mix deps.get`
or the dep is only available in CI (`only: :ci`).

### Priority 1: ex_check + .check.exs

1. Verify `:ex_check` is in `mix.lock` (not just `mix.exs`)
2. Try `mix check` — if it fails, fall back to Priority 3
3. Check if E2E test commands exist
4. Ask user if they want to run E2E tests

### Priority 2: Composite alias (mix ci, mix precommit)

1. Map which steps the alias covers
2. Try running the alias — if it fails, fall back to Priority 3
3. Run uncovered steps individually
4. Offer E2E tests

### Priority 3: Individual steps

Run in order, skipping unavailable:

1. `mix compile --warnings-as-errors` — always
2. `mix format --check-formatted` — always
3. `mix credo --strict` — if `:credo` in deps
4. `mix test --trace` — always (use project alias if exists)
5. `mix dialyzer` — if `:dialyxir` in deps, pre-PR
6. `mix sobelow --config` — if `:sobelow` in deps

### Additional tests

After core verification passes, ask before running discovered E2E, integration, or coverage commands. Report the actual commands and results.
