import pytest
from popperian_sre.evidence_ledger import EvidenceLedger
from popperian_sre.sufficiency_gate import SufficiencyGate
from popperian_sre.hypothesis_registry import HypothesisRegistry
from popperian_sre.models import TestResult


def _result(hyp_id, test_id, classification):
    return TestResult(
        test_id=test_id, hypothesis_id=hyp_id, signal="traces", query="...",
        classification=classification, raw_result_hash="x", interpretation="..."
    )


def _supports(hyp_id, test_id):
    return _result(hyp_id, test_id, "SUPPORTS")


def test_refuses_a_single_confirming_look():
    # A leading hypothesis backed by exactly one SUPPORTS query, alongside an
    # alternative that was registered but never actually queried, is confirmation
    # bias -- not a falsification-driven investigation -- and must be refused.
    ledger = EvidenceLedger()
    ledger.add_hypothesis(HypothesisRegistry.get_hypothesis("H_DB_LOCK"))
    ledger.add_hypothesis(HypothesisRegistry.get_hypothesis("H_CONN_POOL"))
    ledger.record_test_result(_supports("H_DB_LOCK", "t1"))

    passed, reason = SufficiencyGate.evaluate(ledger)
    assert passed is False
    assert "only tested once" in reason


def test_refuses_an_untested_alternative():
    # The leading hypothesis was genuinely tested twice, but the "alternative" was
    # only ever registered, never queried -- SKILL.md requires it be checked, not
    # just declared.
    ledger = EvidenceLedger()
    ledger.add_hypothesis(HypothesisRegistry.get_hypothesis("H_DB_LOCK"))
    ledger.add_hypothesis(HypothesisRegistry.get_hypothesis("H_CONN_POOL"))
    ledger.record_test_result(_supports("H_DB_LOCK", "t1"))
    ledger.record_test_result(_supports("H_DB_LOCK", "t2"))

    passed, reason = SufficiencyGate.evaluate(ledger)
    assert passed is False
    assert "never" in reason


def test_passes_with_a_genuinely_tested_alternative():
    ledger = EvidenceLedger()
    ledger.add_hypothesis(HypothesisRegistry.get_hypothesis("H_DB_LOCK"))
    ledger.add_hypothesis(HypothesisRegistry.get_hypothesis("H_CONN_POOL"))
    ledger.record_test_result(_supports("H_DB_LOCK", "t1"))
    ledger.record_test_result(_supports("H_DB_LOCK", "t2"))
    ledger.record_test_result(TestResult(
        test_id="t3", hypothesis_id="H_CONN_POOL", signal="logs", query="...",
        classification="MISSING", raw_result_hash="x", interpretation="..."
    ))

    passed, reason = SufficiencyGate.evaluate(ledger)
    assert passed is True
    assert reason == "Sufficiency gates passed."


# The six tests below were added after a mutation-testing pass (scripts/mutation_test.py)
# found these exact branches had zero coverage -- disabling any of them still let the
# full suite pass. Each test isolates one branch so a future regression on that specific
# check gets caught, not just the gate's overall behavior.

def test_refuses_when_no_hypotheses_were_generated():
    ledger = EvidenceLedger()
    passed, reason = SufficiencyGate.evaluate(ledger)
    assert passed is False
    assert reason == "No hypotheses were generated."


def test_refuses_when_leading_hypothesis_has_no_supporting_evidence():
    ledger = EvidenceLedger()
    ledger.add_hypothesis(HypothesisRegistry.get_hypothesis("H_DB_LOCK"))
    ledger.record_test_result(_result("H_DB_LOCK", "t1", "NONDISCRIMINATING"))
    ledger.record_test_result(_result("H_DB_LOCK", "t2", "MISSING"))

    passed, reason = SufficiencyGate.evaluate(ledger)
    assert passed is False
    assert "lacks supporting evidence" in reason


def test_refuses_when_leading_hypothesis_has_an_unresolved_contradiction():
    ledger = EvidenceLedger()
    ledger.add_hypothesis(HypothesisRegistry.get_hypothesis("H_DB_LOCK"))
    ledger.record_test_result(_supports("H_DB_LOCK", "t1"))
    ledger.record_test_result(_result("H_DB_LOCK", "t2", "CONTRADICTS"))

    passed, reason = SufficiencyGate.evaluate(ledger)
    assert passed is False
    assert "unresolved contradicting evidence" in reason


def test_refuses_a_genuinely_tested_hypothesis_with_no_registered_alternative():
    # Distinct from test_refuses_a_single_confirming_look: the leading hypothesis
    # clears the has_discriminating bar (tested twice) so this isolates the
    # separate "at least one alternative" check rather than tripping on both at once.
    ledger = EvidenceLedger()
    ledger.add_hypothesis(HypothesisRegistry.get_hypothesis("H_DB_LOCK"))
    ledger.record_test_result(_supports("H_DB_LOCK", "t1"))
    ledger.record_test_result(_supports("H_DB_LOCK", "t2"))

    passed, reason = SufficiencyGate.evaluate(ledger)
    assert passed is False
    assert reason == "At least one plausible alternative must be tested."


def test_refuses_when_hypotheses_are_tied():
    ledger = EvidenceLedger()
    ledger.add_hypothesis(HypothesisRegistry.get_hypothesis("H_DB_LOCK"))
    ledger.add_hypothesis(HypothesisRegistry.get_hypothesis("H_CONN_POOL"))
    ledger.record_test_result(_supports("H_DB_LOCK", "t1"))
    ledger.record_test_result(_supports("H_DB_LOCK", "t2"))
    ledger.record_test_result(_supports("H_CONN_POOL", "t3"))
    ledger.record_test_result(_supports("H_CONN_POOL", "t4"))

    passed, reason = SufficiencyGate.evaluate(ledger)
    assert passed is False
    assert reason == "Competing hypotheses remain observationally equivalent."


def test_refuses_when_query_failure_rate_exceeds_threshold():
    ledger = EvidenceLedger()
    ledger.add_hypothesis(HypothesisRegistry.get_hypothesis("H_DB_LOCK"))
    ledger.add_hypothesis(HypothesisRegistry.get_hypothesis("H_CONN_POOL"))
    ledger.record_test_result(_supports("H_DB_LOCK", "t1"))
    ledger.record_test_result(_supports("H_DB_LOCK", "t2"))
    ledger.record_test_result(_result("H_DB_LOCK", "t3", "QUERY_FAILED"))
    ledger.record_test_result(_result("H_DB_LOCK", "t4", "QUERY_FAILED"))
    ledger.record_test_result(_result("H_CONN_POOL", "t5", "MISSING"))

    passed, reason = SufficiencyGate.evaluate(ledger)
    assert passed is False
    assert reason == "Query failure rate exceeds threshold."
