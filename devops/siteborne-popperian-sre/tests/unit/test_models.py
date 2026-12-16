import pytest
from pydantic import ValidationError
from popperian_sre.models import TestResult, HypothesisCard


def _test_result(**overrides):
    fields = dict(
        test_id="t1", hypothesis_id="H_X", signal="traces", query="...",
        classification="SUPPORTS", raw_result_hash="x", interpretation="..."
    )
    fields.update(overrides)
    return TestResult(**fields)


def test_valid_classifications_are_accepted():
    for classification in ["SUPPORTS", "CONTRADICTS", "MISSING", "NONDISCRIMINATING", "QUERY_FAILED", "SCHEMA_MISMATCH"]:
        _test_result(classification=classification)  # must not raise


@pytest.mark.parametrize("bad_value", ["SUPPORT", "supports", "Supports", "SUPPORTS ", "UNKNOWN"])
def test_invalid_classification_is_rejected_not_silently_scored_as_zero(bad_value):
    # Before this was a Literal type, a typo like "SUPPORT" would construct
    # fine and just silently contribute 0 to score() forever -- no error,
    # no signal, nothing. It must fail at construction instead.
    with pytest.raises(ValidationError):
        _test_result(classification=bad_value)


def test_score_sums_weights_across_mixed_classifications():
    hyp = HypothesisCard(
        id="H_X", statement="...", required_observations=["a"],
        contradicting_observations=["b"], alternative_explanations=["c"],
        tests=[
            _test_result(test_id="t1", classification="SUPPORTS"),
            _test_result(test_id="t2", classification="SUPPORTS"),
            _test_result(test_id="t3", classification="CONTRADICTS"),
        ]
    )
    assert hyp.score() == 10 + 10 - 20


def test_nondiscriminating_and_schema_mismatch_score_zero():
    hyp = HypothesisCard(
        id="H_X", statement="...", required_observations=["a"],
        contradicting_observations=["b"], alternative_explanations=["c"],
        tests=[
            _test_result(test_id="t1", classification="NONDISCRIMINATING"),
            _test_result(test_id="t2", classification="SCHEMA_MISMATCH"),
        ]
    )
    assert hyp.score() == 0
