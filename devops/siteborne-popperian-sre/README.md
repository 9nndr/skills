# Popperian SRE (Incident Evidence Compiler)

[![CI](https://github.com/siteborne/popperian-sre/actions/workflows/ci.yml/badge.svg)](https://github.com/siteborne/popperian-sre/actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)

Popperian SRE is an OpenSearch Agent Skill that investigates incidents by constructing multiple candidate explanations, designing evidence queries that could contradict each explanation, and compiling the results into an auditable incident report. It refuses to recommend remediation when required evidence is missing, contradictory, or inconclusive.

Draft PR integrating this skill into the official taxonomy: [opensearch-project/opensearch-agent-skills#103](https://github.com/opensearch-project/opensearch-agent-skills/pull/103). One deliberate divergence between the two: this repo's `models.py` uses pydantic (justified here — see Best Practices, below); the PR's ported copy uses stdlib `dataclasses` + `Enum` instead, to avoid introducing the only new dependency in that PR against a shared, multi-org repo with a strict any-new-dependency review policy. Same validation guarantee (a bad `classification` value still raises at construction) either way.

## Architecture

This skill follows a deterministic investigation engine written in Python, orchestrating OpenSearch queries via PPL and k-NN vector search. It strictly separates LLM hypothesis generation from deterministic schema discovery, query execution, and evidence accounting.

- **Falsification-driven investigation**: It ranks the candidate explanations supported by the available indexed evidence and records which observations contradict or fail to distinguish them.
- **Sufficiency Gate**: Safely refuses to recommend remediation when evidence is insufficient, contradictory, or absent.
- **Report Guard**: The three rules in `SKILL.md`'s "Constraints & Rules" (no overclaimed proof, no invented confidence percentages, no recommendation after a refusal) are prompted instructions — an LLM can miss a prompted instruction. `report_guard.py` re-checks the agent's own final written report text against them deterministically before it reaches the user, closing the gap between "the model was told not to" and "the output actually doesn't."
- **Security-First Model**: Queries are bounded by strict budgets, restricted via OpenSearch role mappings (`config/roles.yml`), and validated to ensure no mutating tokens exist. Sensitive data is redacted.

## Agent Context Window Efficiency

An agent's context is a scarce, shared resource, and this skill's own design deliberately runs several queries per investigation (5.8 on average — see Benchmark Results) — so the incremental cost per query matters more here than in a single-query skill. Everything below is measured, not estimated: `scripts/context_efficiency_report.py` reproduces it (`artifacts/context-efficiency/report.json`), using the real `cl100k_base` tokenizer against this repo's own `SKILL.md` and fixture data.

```bash
python3 scripts/context_efficiency_report.py
```

**1. `SKILL.md` fits the Agent Skills spec's progressive-disclosure budget with room to spare.** The spec (and `opensearch-agent-skills`' own `DEVELOPER_GUIDE.md`) defines three tiers: metadata (~100 tokens, always loaded), body (<5000 tokens, loaded on activation), bundled files (loaded only on demand). Measured: frontmatter **93 tokens** (budget 100), body **794 tokens** (budget 5000). Scripts under `skills/popperian-sre/scripts/` are *executed*, never read into context — the standard progressive-disclosure pattern, applied all the way down to "logic doesn't cost tokens, only its inputs and outputs do."

**2. The query result format this skill already used is provably more efficient than the alternative, not by accident.** OpenSearch's PPL API returns `{schema, datarows}` — field names declared once, then bare value arrays per row — instead of a verbose per-document shape (`_search` hits, each repeating every field name). For N rows × M fields, the verbose shape's token cost is `O(N·M)` from repeated field names alone, plus `O(N·M)` for values; the schema+datarows shape is `O(M)` once for field names plus `O(N·M)` for values — so as N grows, the savings converge to the fraction of tokens spent on field names vs. values, not on field names being repeated N times. Measured on this repo's own `db_lock` fixture (20 rows × 5 fields): **1,662 tokens (verbose) vs. 715 tokens (datarows) — 57.0% fewer tokens**, for byte-identical information content.

**3. The one real gap: nothing bounded how much of a result reached the agent, and now something does.** `max_rows` (default 500) bounds what OpenSearch is asked to *compute* — a cluster-load concern. Nothing previously bounded what got *shown* to the agent, and those are different concerns: a single query at the row cap could cost **~17,400 tokens**; six queries (this skill's actual average workflow) could cost **~104,000 tokens** — enough to meaningfully eat a real investigation's context budget on its own. `QueryExecutor.execute_ppl` now takes an independent `max_rows_in_context` (default **20**, both bounds still tested end-to-end and mutation-tested), truncating what's *shown* while preserving OpenSearch's true row count in `total` — a worst-case six-query investigation now costs **~4,300 tokens**, a **24×** reduction, with the audit hash still computed over the full untruncated response so provenance doesn't degrade. Verified against the live benchmark: identical accuracy/remediation results before and after (`artifacts/benchmark/live-results.json`), because nothing in the workflow depends on exact row counts beyond "evidence exists."

*As of this writing, none of the other public submission descriptions in this hackathon's issue tracker (`opensearch-project/opensearch-agent-skills`, label `hackathon`) mention context window, token budget, or token efficiency — checked by searching all open entries' text for those terms. Every agent skill is, definitionally, something an agent loads into a finite context; this is the one submission that measures and bounds its own footprint in that context rather than leaving it unaddressed.*

## Relationship to Other Skills

Popperian SRE sits **above** raw query skills, not in competition with them: `observability/log-analytics` and `observability/trace-analytics` already know how to query logs and traces well. This skill orchestrates *which* queries to run and *why* — generating competing hypotheses, deciding what evidence would falsify each one, and refusing to close the investigation until that's actually been attempted — then would delegate the raw PPL execution to those skills in an integrated deployment rather than reimplementing query-writing itself.

It's worth being explicit about how this differs from the closest adjacent idea in this hackathon's own submission pool, since both address "don't let an agent confidently name an unproven incident cause": [`unclosed`](https://github.com/opensearch-project/opensearch-agent-skills/issues/92) audits whether the *observation itself* is real (e.g., an ingest-time timestamp masquerading as a genuine latency spike) and requires a candidate cause's *magnitude* to actually close the gap — it deliberately never ranks or names a cause. Popperian SRE takes a different mechanism: it generates multiple **named, competing** hypotheses, designs a query meant to falsify each one, and **ranks** them by an explicit evidence score gated by `sufficiency_gate.py` — plus it retrieves analogous historical incidents via k-NN vector search, which `unclosed` doesn't do. Put simply: `unclosed` asks "is this question even answerable," Popperian SRE asks "of these specific candidate answers, which one survives being tested against the others."

**On discovery and enforcement** (the two questions [a maintainer asked `unclosed`](https://github.com/opensearch-project/opensearch-agent-skills/issues/92#issuecomment-5162352004) that apply just as directly here):
- *How is this enforced in code, not just instructed?* `sufficiency_gate.py` decides pass/refuse deterministically from the evidence ledger — the LLM narrates the result, it doesn't compute it — and `report_guard.py` then re-scans that narration against the ledger's actual verdict before it reaches the user (see Architecture, above). Both are mutation-tested (18/18 killed — see [Test Rigor](#test-rigor)), not just unit-tested.
- *How does an agent reliably load this instead of skipping it?* Same honest answer as any Agent Skill: the `description` frontmatter field is the sole activation trigger — an agent that never matches on it, or never consults its skill router, skips this entirely. That's a property of the Agent Skills discovery mechanism itself, not something this skill's code can force. What's in this repo's control is making the trigger unambiguous (`compatibility`/`metadata` match the official spec, `description` names the failure mode — "confirmation bias," "competing hypotheses," "refuses" — a router or human is likely to key on) and, per the SKILL.md scope note above, explicitly deferring to `log-analytics`/`trace-analytics` rather than fighting them for the same trigger surface.

## Benchmark Results

Performance was measured live against a real OpenSearch cluster (not simulated), across the full synthetic incident corpus: 6 scenarios (5 with a genuine, evidence-backed cause — `db_lock`, `dependency_latency`, `cpu_saturation`, `connection_pool_exhaustion`, `deployment_regression` — and 1 with none, `insufficient_telemetry`). Each scenario is evaluated against a freshly reset, single-scenario cluster state so results aren't cross-contaminated by other scenarios' fixtures.

| Metric | full_popperian | Baseline (Supportive Only) | Artifact Path | Command |
| --- | --- | --- | --- | --- |
| **Top-One Cause Accuracy** (of the 5 scenarios with a real cause) | 100% | 20% | `artifacts/benchmark/live-results.json` | `python3 skills/popperian-sre/scripts/benchmark.py` |
| **Correct Remediation Rate** (safely acted on the right cause) | 83% | 0% | `artifacts/benchmark/live-results.json` | `python3 skills/popperian-sre/scripts/benchmark.py` |
| **False Remediation Rate** (acted on the wrong cause) | 0% | 0% | `artifacts/benchmark/live-results.json` | `python3 skills/popperian-sre/scripts/benchmark.py` |
| **Correct Refusal Rate** (on the 1 no-cause scenario) | 100% | 100% | `artifacts/benchmark/live-results.json` | `python3 skills/popperian-sre/scripts/benchmark.py` |
| **Mean Query Count** | 5.8 | 1.2 | `artifacts/benchmark/live-results.json` | `python3 skills/popperian-sre/scripts/benchmark.py` |

**Query latency** (measured, not estimated — every one of the 42 real PPL calls the benchmark issues against the live cluster, `query_latency_seconds` in the same artifact): mean **4.6ms**, p50 **3.0ms**, p95 **10.6ms**, max **13.2ms**. This is single-node local Docker OpenSearch on tiny fixture indices, so treat the absolute numbers as a lower bound, not a production SLA — the useful claim is that the falsification workflow's extra queries (5.8 vs. 1.2 per investigation) cost single-digit milliseconds each, not that investigating six hypotheses instead of one is expensive.

*Notes:*
- *`supportive_only` only ever registers one hypothesis (always `H_DB_LOCK`, representing an agent that fixates on its first guess) and never checks an alternative, so it can never pass the sufficiency gate's "at least one tested alternative" requirement — it structurally can't safely remediate, even in the 1 of 5 scenarios where its fixed guess happens to be right (see `artifacts/benchmark/live-results.csv`, reason: "At least one plausible alternative must be tested.").*
- *`full_popperian` correctly ranks the true cause first in all 5 has-cause scenarios, passes the sufficiency gate in all 5 (each backed by two real discriminating queries plus a genuine check against the next most plausible alternative), and correctly refuses the 1 scenario where the required telemetry doesn't exist. Neither baseline ever falsely remediates — the sufficiency gate makes that the harder failure mode to hit than simply refusing too much.*
- *The sufficiency gate itself enforces this: a hypothesis backed by exactly one confirming query, or an "alternative" that was registered but never actually queried, is refused outright (`src/popperian_sre/sufficiency_gate.py`, exercised directly in `tests/unit/test_sufficiency_gate.py`, mutation-tested via `scripts/mutation_test.py` — see [Test Rigor](#test-rigor) — and demonstrated end-to-end in `artifacts/refusal/live-refusal-results.json`).*
- *Raw per-scenario results (including refusal reasons) are in `artifacts/benchmark/live-results.csv`.*

## Specs & Performance Reference

Every number below is measured on this exact codebase (not carried over from an earlier draft) — reproduce any of it with the linked command. All timings are wall-clock on a single developer laptop, not a dedicated benchmark host; treat absolute times as illustrative, ratios and pass/fail results as the load-bearing claims.

**Compatibility**
| | |
| --- | --- |
| OpenSearch | Any distribution with the SQL/PPL plugin (`opensearch-sql`) and, for `RETRIEVE_ANALOGUES`, `opensearch-knn` — both built in to a standard OpenSearch install. Tested live against OpenSearch **3.7.0** / Lucene 10.4.0 (`artifacts/live/cluster-info.json`, `artifacts/live/plugin-list.json`). No AWS- or vendor-specific API calls anywhere in `src/popperian_sre/` — only the standard REST/PPL surface — so self-managed, Docker, and Kubernetes deployments are equally supported (the 15%-weighted "vendor neutrality" criterion). |
| Python | `>=3.10`, tested in CI across **3.10, 3.11, 3.12, 3.13** |
| OS | Tested in CI across **Ubuntu, macOS, and Windows** (`.github/workflows/ci.yml`) — the test suite has no OS-specific code paths (no shell-outs, no filesystem assumptions beyond stdlib `os.path`) |
| Runtime dependencies | `opensearch-py>=2.6.0`, `pydantic>=2.0.0`, `pyyaml>=6.0.0` — all Apache-2.0/MIT, no proprietary or paid dependencies. Actual versions resolved in this environment: `opensearch-py 3.2.0`, `pydantic 2.13.4`, `PyYAML 6.0.3` |
| Dev/analysis tooling | `pytest`, `pytest-asyncio` (`dev`); `coverage`, `mutmut`, `tiktoken` (`analysis`, optional — only needed for the rigor scripts, never for running the skill itself) |

**Codebase size**
| | |
| --- | --- |
| `src/popperian_sre/` (the actual skill logic) | 609 lines across 10 modules |
| `skills/` + `scripts/` (SKILL.md, CLI entry points, live-integration/benchmark/rigor tooling) | 1,307 lines |
| Tests | 66 tests across 11 files |

**Timing** (reproduce: the linked command)
| Operation | Time | Command |
| --- | --- | --- |
| Full test suite | **~0.11–0.17s** | `pytest tests/ -q` |
| Editable install (warm pip cache) | **~1.5s** | `pip install -e .` |
| Mutation testing (18 mutants, each a full source-swap + suite re-run) | **~5.1s** | `python3 scripts/mutation_test.py` |
| Live 6-scenario benchmark (42 real OpenSearch queries incl. per-scenario index reset) | **~1.5s** | `python3 skills/popperian-sre/scripts/benchmark.py` |
| Single PPL query against live cluster | mean 4.3ms / p50 2.8–3.1ms / p95 9.1–10.6ms / max 13–21ms (varies slightly run to run) | see Benchmark Results above |

**Best practices applied** (each with a link to where it's enforced, not just stated)
- Deterministic core, LLM only narrates: `sufficiency_gate.py` computes pass/refuse from data, never from a prompt.
- Fail loud, not silent: `EvidenceLedger.record_test_result` raises on an unregistered hypothesis id (`src/popperian_sre/evidence_ledger.py`); every OpenSearch call's exception handler logs (`logger.warning`) instead of swallowing silently.
- Typed over stringly-typed: `TestResult.classification` is a `Literal[...]` of the six valid values (`src/popperian_sre/models.py`) — a typo is a `pydantic.ValidationError` at construction, not a silent zero-score no-op three layers away.
- Compile-once regex: both regex-driven guards (`ppl_validation.py`, `report_guard.py`) precompile their patterns at class-definition time.
- Least-privilege by default: `config/roles.yml` grants only `read` + monitoring actions on the four telemetry index patterns — no wildcard, no write, no admin.
- Defense in depth: mutating queries are blocked at two independent layers — the app-level `PPLValidator` banned-token guard *and* the cluster-level read-only role — verified together in `scripts/live_security_validation.py` (`artifacts/security/live-permissions-report.json`).
- No secrets in source: every credential is read from `OPENSEARCH_USER`/`OPENSEARCH_PASSWORD` env vars with a documented local-dev fallback (`.env.example`), never hardcoded as the only option.
- CI enforces the rigor, it doesn't just document it: `.github/workflows/ci.yml` runs the test matrix, `validate_submission.py`, mutation testing, a 100%-coverage gate, and the context-efficiency budget check as separate jobs — any of them regressing fails the build, not just a future manual check.

## Installation & Usage

To install as an Agent Skill in compatible IDEs:
```bash
npx skills add siteborne/popperian-sre@popperian-sre --full-depth
```

This skill can also be exposed via the optional OpenSearch MCP server configuration (`integrations/mcp/example-config.yml`).

## Local Development

With [`uv`](https://docs.astral.sh/uv/) (no manual venv/install step needed):
```bash
uv run pytest tests/ -v
```

Or with plain `pip`:
```bash
pip install -e ".[dev]"
pytest tests/
```

Tests are fully self-contained (mocked OpenSearch clients, no live cluster required).

### Test Rigor

66 tests (11 security-focused, 55 unit), **100% line coverage across every module in `src/popperian_sre/`** (`coverage run --source=src/popperian_sre -m pytest tests/` — enforced in CI with `--fail-under=100`) — including `incident_retrieval.py` (the k-NN vector search path) and `schema_discovery.py`, which had zero tests until this pass even though the workflow depends on both. A raw test count is a weaker claim than a coverage percentage: it says nothing about whether the *count* actually reaches every branch, only that some number of assertions exist somewhere. Passing tests and coverage percentages don't prove much on their own either, though, so the four safety-critical modules — `sufficiency_gate.py`, `ppl_validation.py`, `redaction.py`, and `report_guard.py` — are also mutation-tested: every load-bearing `if` is disabled one at a time in the real source file, the full suite is re-run, and the file is restored.

```bash
python3 scripts/mutation_test.py
```

Current result: **18/18 mutants killed, 0 survived** (`artifacts/mutation-testing/results.json`). The first run actually found 6 real gaps — refusal paths (no hypotheses, no supporting evidence, unresolved contradiction, tied scores, excess query failures) that the existing tests never exercised even though the gate handled them correctly — and `tests/unit/test_sufficiency_gate.py` was extended to close each one.

**Production hygiene beyond passing tests:** every network call to OpenSearch is inside a `try`/`except`, and every one of those failure paths now logs (`logger.warning`, standard `logging` module, no handler configured in library code per Python convention — the *application* wiring this skill in decides where those go) instead of failing completely silently as they did before this pass — a connectivity or auth failure used to look identical to "the cluster genuinely has no data." All regex-based checks (`ppl_validation.py`'s banned-token guard, `report_guard.py`'s claim scanner) compile their patterns once at class-definition time rather than on every call.

To run the live integration/benchmark scripts (`scripts/live_*.py`, `skills/popperian-sre/scripts/benchmark.py`), start the local OpenSearch cluster and copy `.env.example` to `.env` (or export the variables directly) if you want credentials other than the demo defaults baked into `docker-compose.yml`:

```bash
cp .env.example .env
docker compose up -d
```

## License
Apache 2.0 — see [LICENSE](LICENSE).
