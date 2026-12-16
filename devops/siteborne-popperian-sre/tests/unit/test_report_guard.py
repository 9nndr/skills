import pytest
from popperian_sre.report_guard import ReportGuard


def test_clean_report_passes():
    report = (
        "H_DB_LOCK ranks first with a score of 20, ahead of H_CONN_POOL at 0. "
        "Two discriminating queries support it: elevated average duration and "
        "elevated db_span_duration_ms during the incident window. Sufficiency "
        "gates passed."
    )
    valid, violations = ReportGuard.validate(report, gate_passed=True)
    assert valid is True
    assert violations == []


@pytest.mark.parametrize("phrase", [
    "The root cause is database lock contention.",
    "Checkout latency was caused by connection pool exhaustion.",
    "The database is responsible for the regression.",
    "We have confirmed the root cause.",
])
def test_proof_claim_language_is_always_flagged(phrase):
    valid, violations = ReportGuard.validate(phrase, gate_passed=True)
    assert valid is False
    assert any("proof" in v.lower() for v in violations)


def test_proof_claim_flagged_even_when_gate_refused():
    # Especially dangerous: asserting a cause when the gate said there wasn't
    # enough evidence to do so.
    valid, violations = ReportGuard.validate("The cause was CPU saturation.", gate_passed=False)
    assert valid is False


def test_bayesian_probability_claim_is_flagged():
    valid, violations = ReportGuard.validate(
        "There is an 85% probability this is a database lock.", gate_passed=True
    )
    assert valid is False
    assert any("bayesian" in v.lower() for v in violations)


def test_recommendation_after_refusal_is_flagged():
    report = "Evidence was insufficient to distinguish hypotheses. We recommend restarting the service."
    valid, violations = ReportGuard.validate(report, gate_passed=False)
    assert valid is False
    assert any("still recommends" in v for v in violations)


def test_recommendation_language_is_fine_when_gate_passed():
    report = "H_DB_LOCK passed the sufficiency gate. We recommend investigating lock contention in checkout-service."
    valid, violations = ReportGuard.validate(report, gate_passed=True)
    assert valid is True


@pytest.mark.parametrize("phrase", [
    "We have not confirmed the root cause; evidence remains ambiguous.",
    "It is unclear what the cause is at this time.",
    "We cannot say this was caused by connection pool exhaustion.",
])
def test_negated_proof_language_is_not_flagged(phrase):
    # Regression: the proof-claim patterns matched on the bare words
    # ("confirmed", "cause is", "caused by") regardless of a preceding
    # negation, so correctly hedged disclosures were flagged as if they
    # were the overclaims this guard exists to catch.
    valid, violations = ReportGuard.validate(phrase, gate_passed=True)
    assert valid is True
    assert violations == []


def test_refusal_report_with_no_recommendation_is_fine():
    report = "Sufficiency gate refused: leading hypothesis lacks supporting evidence. No remediation is recommended."
    # "recommended" appears but not in the "recommended (fix|action|remediation)" or
    # "we recommend" form -- this phrasing explicitly says nothing was recommended.
    valid, violations = ReportGuard.validate(report, gate_passed=False)
    assert valid is True
