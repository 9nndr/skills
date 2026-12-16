#!/usr/bin/env python3
"""
Mutation testing for the safety-critical modules: sufficiency_gate.py (the
refusal gate the whole "Popperian" thesis rests on), ppl_validation.py (blocks
mutating/injection queries), and redaction.py (secret redaction).

For each mutant, one load-bearing rule is disabled or weakened directly in the
real source file, the full test suite is run against it, and the file is
restored. A mutant is "killed" if at least one test fails (proving the suite
has real coverage for that rule) and "survived" if the suite still passes
(a gap: some behavior nothing tests). This does not run as part of `pytest
tests/` -- it mutates real source files one at a time, which is deliberately
kept out of the regular fast/no-cluster-required test run.

Usage: python3 scripts/mutation_test.py
"""
import json
import os
import subprocess
import sys

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SRC = os.path.join(BASE_DIR, "src", "popperian_sre")

# (file, mutant description, exact source text, mutated replacement text)
MUTANTS = [
    # -- sufficiency_gate.py: every branch that can refuse a remediation --
    (
        "sufficiency_gate.py",
        "no-hypotheses check disabled",
        "        if not ranked:\n            return False, \"No hypotheses were generated.\"",
        "        if False:\n            return False, \"No hypotheses were generated.\"",
    ),
    (
        "sufficiency_gate.py",
        "has_supporting check disabled (confirmation bias would pass with zero support)",
        "        if not has_supporting:\n            return False, f\"Leading hypothesis '{top_hypothesis.id}' lacks supporting evidence.\"",
        "        if False:\n            return False, f\"Leading hypothesis '{top_hypothesis.id}' lacks supporting evidence.\"",
    ),
    (
        "sufficiency_gate.py",
        "unresolved-contradiction check disabled",
        "        if has_strong_contradiction:\n            return False, f\"Leading hypothesis '{top_hypothesis.id}' has unresolved contradicting evidence.\"",
        "        if False:\n            return False, f\"Leading hypothesis '{top_hypothesis.id}' has unresolved contradicting evidence.\"",
    ),
    (
        "sufficiency_gate.py",
        "has_discriminating check disabled (the confirmation-bias loophole this gate exists to close)",
        "        if not has_discriminating:",
        "        if False:",
    ),
    (
        "sufficiency_gate.py",
        "at-least-one-alternative check disabled",
        "        if len(ranked) < 2:\n            return False, \"At least one plausible alternative must be tested.\"",
        "        if False:\n            return False, \"At least one plausible alternative must be tested.\"",
    ),
    (
        "sufficiency_gate.py",
        "untested-alternative check disabled (declaring an alternative would count as checking it)",
        "        if not runner_up.tests:",
        "        if False:",
    ),
    (
        "sufficiency_gate.py",
        "score-margin check disabled (tied hypotheses would pass)",
        "        if score_margin <= 0:\n            return False, \"Competing hypotheses remain observationally equivalent.\"",
        "        if False:\n            return False, \"Competing hypotheses remain observationally equivalent.\"",
    ),
    (
        "sufficiency_gate.py",
        "query-failure-rate threshold disabled",
        "        if all_tests and (len(failed_tests) / len(all_tests)) > 0.3:",
        "        if False:",
    ),
    # -- ppl_validation.py: the read-only/injection guard --
    (
        "ppl_validation.py",
        "banned-token loop disabled (mutating queries like DELETE would validate)",
        "        for token, pattern in cls._BANNED_TOKEN_PATTERNS:",
        "        for token, pattern in []:",
    ),
    (
        "ppl_validation.py",
        "row-bounding disabled (unbounded queries would be allowed through)",
        "        if \"head\" not in lower_query:",
        "        if False:",
    ),
    # -- redaction.py: the secret-redaction guarantee --
    (
        "redaction.py",
        "key=value secret pattern disabled",
        "        (re.compile(r'(?i)(password|secret|token|api_key|auth)[\"\\':\\s=]+([a-zA-Z0-9_\\-\\.\\+]+)'), r'\\1=\"[REDACTED]\"'),",
        "        (re.compile(r'(?!)'), r'\\1=\"[REDACTED]\"'),",
    ),
    (
        "redaction.py",
        "email pattern disabled",
        "        (re.compile(r'\\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Z|a-z]{2,7}\\b'), '[REDACTED]'), # email",
        "        (re.compile(r'(?!)'), '[REDACTED]'), # email",
    ),
    (
        "redaction.py",
        "sensitive dict-key redaction disabled (structured {\"api_key\": ...} fields would leak)",
        "SENSITIVE_KEY_PATTERN = re.compile(r'(?i)^(password|secret|token|api_key|auth)$')",
        "SENSITIVE_KEY_PATTERN = re.compile(r'(?!)')",
    ),
    # -- report_guard.py: the check on the agent's own final written claims --
    (
        "report_guard.py",
        "proof-claim scan disabled (report could say 'the cause is X' unchecked)",
        "        for pattern in cls.PROOF_CLAIM_PATTERNS:",
        "        for pattern in []:",
    ),
    (
        "report_guard.py",
        "Bayesian-probability scan disabled",
        "        if cls.PROBABILITY_CLAIM_PATTERN.search(lower):",
        "        if False:",
    ),
    (
        "report_guard.py",
        "post-refusal recommendation scan disabled",
        "        if not gate_passed:\n            for pattern in cls.RECOMMENDATION_PATTERNS:",
        "        if False:\n            for pattern in cls.RECOMMENDATION_PATTERNS:",
    ),
    # -- query_executor.py: the context-window bound on query results --
    (
        "query_executor.py",
        "context-row truncation disabled (a single query could flood the agent's context)",
        "        if not isinstance(datarows, list) or len(datarows) <= max_rows_in_context:",
        "        if True:",
    ),
    (
        "query_executor.py",
        "result hash computed after truncation instead of before (audit hash would then depend on context settings, not on what OpenSearch actually returned)",
        "            redacted_response = Redactor.redact_dict(response)\n            raw_json = json.dumps(redacted_response, sort_keys=True)\n            result_hash = hashlib.sha256(raw_json.encode('utf-8')).hexdigest()\n\n            context_data = self._bound_for_context(redacted_response, max_rows_in_context)",
        "            redacted_response = Redactor.redact_dict(response)\n            context_data = self._bound_for_context(redacted_response, max_rows_in_context)\n            raw_json = json.dumps(context_data, sort_keys=True)\n            result_hash = hashlib.sha256(raw_json.encode('utf-8')).hexdigest()",
    ),
]


def run_tests():
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/", "-q"],
        cwd=BASE_DIR, capture_output=True, text=True
    )
    return result.returncode == 0


def main():
    results = []
    baseline_ok = run_tests()
    if not baseline_ok:
        print("Baseline test suite does not pass on unmutated code -- aborting.")
        sys.exit(1)

    for filename, description, needle, replacement in MUTANTS:
        path = os.path.join(SRC, filename)
        with open(path, "r") as f:
            original = f.read()

        if needle not in original:
            results.append({
                "file": filename, "mutant": description,
                "status": "SKIPPED", "reason": "needle not found in current source"
            })
            continue

        mutated = original.replace(needle, replacement, 1)
        try:
            with open(path, "w") as f:
                f.write(mutated)
            suite_passed = run_tests()
        finally:
            with open(path, "w") as f:
                f.write(original)

        status = "SURVIVED" if suite_passed else "KILLED"
        results.append({"file": filename, "mutant": description, "status": status})

    killed = sum(1 for r in results if r["status"] == "KILLED")
    survived = sum(1 for r in results if r["status"] == "SURVIVED")
    skipped = sum(1 for r in results if r["status"] == "SKIPPED")

    summary = {
        "total_mutants": len(results),
        "killed": killed,
        "survived": survived,
        "skipped": skipped,
        "mutants": results,
    }

    out_dir = os.path.join(BASE_DIR, "artifacts", "mutation-testing")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "results.json"), "w") as f:
        json.dump(summary, f, indent=2)

    print(f"{killed}/{len(results)} mutants killed, {survived} survived, {skipped} skipped.\n")
    for r in results:
        marker = {"KILLED": "[KILLED] ", "SURVIVED": "[SURVIVED]", "SKIPPED": "[SKIPPED] "}[r["status"]]
        print(f"{marker} {r['file']}: {r['mutant']}")

    if survived:
        sys.exit(1)


if __name__ == "__main__":
    main()
