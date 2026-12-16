import pytest
from popperian_sre.hypothesis_registry import HypothesisRegistry


def test_get_all_returns_every_taxonomy_entry():
    all_hyps = HypothesisRegistry.get_all()
    assert {h.id for h in all_hyps} == set(HypothesisRegistry.TAXONOMY.keys())


def test_get_hypothesis_unknown_id_raises():
    with pytest.raises(ValueError):
        HypothesisRegistry.get_hypothesis("H_DOES_NOT_EXIST")


@pytest.mark.parametrize("hyp_id", list(HypothesisRegistry.TAXONOMY.keys()))
def test_every_hypothesis_has_required_fields(hyp_id):
    hyp = HypothesisRegistry.get_hypothesis(hyp_id)
    assert hyp.statement
    assert len(hyp.required_observations) >= 1
    assert len(hyp.contradicting_observations) >= 1
    assert len(hyp.alternative_explanations) >= 1
    assert hyp.tests == []
