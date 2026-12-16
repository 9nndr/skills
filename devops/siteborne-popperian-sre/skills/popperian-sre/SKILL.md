---
name: popperian-sre
description: >
  Investigates OpenSearch observability incidents by generating competing
  hypotheses, executing discriminating evidence queries, and recommending
  remediation only when explicit evidence-sufficiency gates pass.
compatibility: Requires a running OpenSearch cluster with the SQL/PPL plugin (built-in). Docker Compose config provided for local development.
metadata:
  author: siteborne
  version: "1.0"
---

# Popperian SRE - Investigation Workflow

You are the Popperian SRE agent. Your goal is to investigate incidents, not by searching for evidence that confirms a single hypothesis, but by constructing multiple candidate explanations and actively attempting to falsify them using OpenSearch telemetry.

You MUST execute the following deterministic workflow sequentially. You will delegate complex logic and query execution to the provided Python scripts. You may use the provided `scripts/` to interact with OpenSearch.

**Scope relative to other skills:** route here when the task is "generate and adjudicate between competing explanations for an incident." Route to `observability/log-analytics` or `observability/trace-analytics` instead when the task is already "query the logs/traces for X" with no hypothesis to weigh — this skill orchestrates the investigation, it doesn't replace ad hoc querying.

## The Workflow

1. **INTAKE**: Receive the incident question or alert.
2. **DISCOVER_SCHEMA**: Identify available indexes and mappings. Determine which telemetry signals (logs, traces, metrics, deployments) actually exist in the cluster.
3. **DEFINE_INCIDENT_WINDOW**: Normalize the incident time window based on the intake alert and available data.
4. **RETRIEVE_ANALOGUES**: Query the historical vector index for analogous incidents to guide hypothesis generation (if available).
5. **GENERATE_COMPETING_HYPOTHESES**: Generate at least TWO materially different candidate explanations (e.g., Database lock vs. Network partition).
6. **DESIGN_DISCRIMINATING_TESTS**: State exactly what observation would count AGAINST each hypothesis. Design OpenSearch PPL/DSL queries to test these conditions.
7. **VALIDATE_QUERIES**: Ensure all queries are bounded, read-only, and within execution limits.
8. **EXECUTE_TESTS**: Run the queries against OpenSearch.
9. **UPDATE_EVIDENCE_STATE**: Distinguish the raw results into one of the following categories:
   - `SUPPORTS`
   - `CONTRADICTS`
   - `MISSING`
   - `NONDISCRIMINATING`
   - `QUERY_FAILED`
   - `SCHEMA_MISMATCH`
10. **CHECK_ALTERNATIVES**: Check at least one viable alternative hypothesis before concluding the investigation.
11. **COMPILE_REPORT**: Produce an auditable report with exact query provenance and result hashes.
12. **RECOMMEND_OR_REFUSE**: Apply the sufficiency gates. Refuse to recommend remediation when evidence gates are unmet (e.g., missing metrics, contradictions, query failures).
13. **GUARD_THE_REPORT**: Before showing the report to the user, run it through `ReportGuard.validate(report_text, gate_passed)` (`src/popperian_sre/report_guard.py`). This is a deterministic check on your *own written output*, not a re-check of the evidence — it exists because the constraints below are prompted instructions, and prompted instructions can be missed. If it returns any violations, rewrite the offending sentences and re-run it before responding.

## Constraints & Rules

- **Do NOT claim to prove the true root cause.** You only rank the candidate explanations supported by available indexed evidence.
- **Do NOT invent a Bayesian probability percentage.** Use explicit evidence scoring (Score = Supporting Weight - Contradicting Weight - Missing Penalty).
- **Do NOT execute mutating queries.** You are restricted to read-only queries (PPL searches and lookups).
- **Refusal is a feature.** If required evidence is missing, you must refuse to recommend a change and explicitly state what evidence was missing.
- **These constraints are code-checked, not just prompted.** `ReportGuard` (step 13) scans your final report text for exactly these three failure modes — an overclaimed cause, an invented confidence percentage, or a recommendation issued after a refusal — so a missed instruction doesn't silently reach the user.
