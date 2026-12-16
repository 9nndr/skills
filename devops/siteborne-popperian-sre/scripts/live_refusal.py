#!/usr/bin/env python3
import os
import json
from popperian_sre.sufficiency_gate import SufficiencyGate
from popperian_sre.evidence_ledger import EvidenceLedger
from popperian_sre.models import TestResult, HypothesisCard


def _hypothesis(hyp_id):
    # A fresh HypothesisCard per scenario -- reusing one instance across ledgers
    # would leak test results from one scenario's ledger into the next.
    return HypothesisCard(
        id=hyp_id,
        statement="Out of memory",
        required_observations=["OOMKilled event"],
        contradicting_observations=["Heap < 50%"],
        alternative_explanations=[]
    )


def _alternative(hyp_id="H_NETWORK"):
    return HypothesisCard(
        id=hyp_id,
        statement="Network partition",
        required_observations=["connection reset spikes"],
        contradicting_observations=["no connection resets observed"],
        alternative_explanations=[]
    )


def _test(hyp_id, test_id, classification, interpretation):
    return TestResult(
        test_id=test_id, hypothesis_id=hyp_id, signal="logs", query="PPL",
        classification=classification, raw_result_hash="x", interpretation=interpretation
    )


def run_live_refusal_tests():
    tests = []

    # Scenario 1: No supporting evidence at all for the only hypothesis considered.
    ledger = EvidenceLedger()
    ledger.add_hypothesis(_hypothesis("H_OOM"))
    ledger.record_test_result(_test("H_OOM", "t1", "MISSING", "no memory telemetry found"))
    passed, reason = SufficiencyGate.evaluate(ledger)
    tests.append({"scenario": "no_supporting_evidence", "passed": passed, "refusal_reason": reason, "expected_pass": False})

    # Scenario 2: Leading hypothesis has an unresolved contradiction.
    ledger = EvidenceLedger()
    ledger.add_hypothesis(_hypothesis("H_OOM"))
    ledger.record_test_result(_test("H_OOM", "t1", "SUPPORTS", "OOMKilled event found"))
    ledger.record_test_result(_test("H_OOM", "t2", "CONTRADICTS", "heap usage stayed under 50%"))
    passed, reason = SufficiencyGate.evaluate(ledger)
    tests.append({"scenario": "unresolved_contradiction", "passed": passed, "refusal_reason": reason, "expected_pass": False})

    # Scenario 3: Confirmation bias -- exactly one confirming look, nothing else tried.
    ledger = EvidenceLedger()
    ledger.add_hypothesis(_hypothesis("H_OOM"))
    ledger.add_hypothesis(_alternative())
    ledger.record_test_result(_test("H_OOM", "t1", "SUPPORTS", "OOMKilled event found"))
    passed, reason = SufficiencyGate.evaluate(ledger)
    tests.append({"scenario": "confirmation_bias_single_look", "passed": passed, "refusal_reason": reason, "expected_pass": False})

    # Scenario 4: Leading hypothesis genuinely tested twice, but the alternative was
    # only ever registered -- never actually queried. Declaring an alternative isn't
    # the same as checking it.
    ledger = EvidenceLedger()
    ledger.add_hypothesis(_hypothesis("H_OOM"))
    ledger.add_hypothesis(_alternative())
    ledger.record_test_result(_test("H_OOM", "t1", "SUPPORTS", "OOMKilled event found"))
    ledger.record_test_result(_test("H_OOM", "t2", "SUPPORTS", "heap usage trending up before kill"))
    passed, reason = SufficiencyGate.evaluate(ledger)
    tests.append({"scenario": "untested_alternative", "passed": passed, "refusal_reason": reason, "expected_pass": False})

    # Scenario 5 (contrast): a genuinely sufficient investigation -- leading hypothesis
    # tested from two angles, alternative actually queried and found wanting.
    ledger = EvidenceLedger()
    ledger.add_hypothesis(_hypothesis("H_OOM"))
    ledger.add_hypothesis(_alternative())
    ledger.record_test_result(_test("H_OOM", "t1", "SUPPORTS", "OOMKilled event found"))
    ledger.record_test_result(_test("H_OOM", "t2", "SUPPORTS", "heap usage trending up before kill"))
    ledger.record_test_result(_test("H_NETWORK", "t3", "MISSING", "no connection reset spikes observed"))
    passed, reason = SufficiencyGate.evaluate(ledger)
    tests.append({"scenario": "sufficient_evidence", "passed": passed, "refusal_reason": reason, "expected_pass": True})

    os.makedirs("artifacts/refusal", exist_ok=True)
    with open("artifacts/refusal/live-refusal-results.json", "w") as f:
        json.dump(tests, f, indent=2)

    print("Live refusal tests complete.")
    for t in tests:
        status = "PASS" if t["passed"] == t["expected_pass"] else "UNEXPECTED"
        print(f"[{status}] {t['scenario']}: passed={t['passed']} ({t['refusal_reason']})")


if __name__ == "__main__":
    run_live_refusal_tests()
