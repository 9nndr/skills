import pytest
from popperian_sre.evidence_ledger import EvidenceLedger
from popperian_sre.hypothesis_registry import HypothesisRegistry
from popperian_sre.models import TestResult


def test_record_test_result_against_unregistered_hypothesis_raises():
    # Silently dropping evidence would defeat the whole point of an auditable
    # ledger -- a hypothesis_id typo must fail loudly, not vanish quietly.
    ledger = EvidenceLedger()
    ledger.add_hypothesis(HypothesisRegistry.get_hypothesis("H_DB_LOCK"))

    with pytest.raises(ValueError, match="unregistered hypothesis"):
        ledger.record_test_result(TestResult(
            test_id="t1", hypothesis_id="H_TYPO", signal="traces", query="...",
            classification="SUPPORTS", raw_result_hash="x", interpretation="..."
        ))


def test_record_test_result_against_registered_hypothesis_succeeds():
    ledger = EvidenceLedger()
    ledger.add_hypothesis(HypothesisRegistry.get_hypothesis("H_DB_LOCK"))
    ledger.record_test_result(TestResult(
        test_id="t1", hypothesis_id="H_DB_LOCK", signal="traces", query="...",
        classification="SUPPORTS", raw_result_hash="x", interpretation="..."
    ))

    assert len(ledger.state.hypotheses["H_DB_LOCK"].tests) == 1


def test_get_ranked_hypotheses_orders_by_score_descending():
    ledger = EvidenceLedger()
    ledger.add_hypothesis(HypothesisRegistry.get_hypothesis("H_DB_LOCK"))
    ledger.add_hypothesis(HypothesisRegistry.get_hypothesis("H_CONN_POOL"))
    ledger.record_test_result(TestResult(
        test_id="t1", hypothesis_id="H_CONN_POOL", signal="traces", query="...",
        classification="SUPPORTS", raw_result_hash="x", interpretation="..."
    ))

    ranked = ledger.get_ranked_hypotheses()
    assert ranked[0].id == "H_CONN_POOL"
    assert ranked[1].id == "H_DB_LOCK"
