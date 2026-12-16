"""Validate the structure and completeness of tests/test-scenarios.md."""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

from config.skill_registry import SkillRegistry
from tools.pipeline import run_eda
from tools.schema_validator import validate_artifact

SCENARIOS_PATH = Path(__file__).resolve().parent / "test-scenarios.md"
ROOT = Path(__file__).resolve().parent.parent


def _parse_scenarios(text: str):
    chunks = re.split(r"(?=^## Scenario \d+:)", text, flags=re.MULTILINE)
    return [c for c in chunks if c.strip().startswith("## Scenario")]


def test_scenarios_file_exists():
    assert SCENARIOS_PATH.exists()


def test_minimum_number_of_scenarios():
    text = SCENARIOS_PATH.read_text(encoding="utf-8")
    assert len(_parse_scenarios(text)) >= 8


def test_each_scenario_has_required_fields():
    text = SCENARIOS_PATH.read_text(encoding="utf-8")
    required = {"Input", "Expected behavior", "Quality gates checked", "Pass criteria"}
    for block in _parse_scenarios(text):
        fields = set(re.findall(r"^\s*- \*\*([A-Za-z /]+):\*\*", block, flags=re.M))
        assert not (required - fields), f"missing {required - fields}"


def test_adversarial_or_edge_keywords_present():
    text = SCENARIOS_PATH.read_text(encoding="utf-8").lower()
    markers = ["adversarial", "edge case", "empty", "offline", "degradation"]
    assert sum(m in text for m in markers) >= 4


def test_quality_gates_are_checked():
    text = SCENARIOS_PATH.read_text(encoding="utf-8")
    assert "Quality gates checked:" in text


def test_scenario7_identifier_excluded_from_relationships(settings, mixed_df):
    art = run_eda(mixed_df, settings=settings)
    pairs = art["relationships"]["matrix"]["pairs"]
    assert all(
        "customer_id" not in k.split("|")[0] or "customer_id" not in k.split("|")[1] for k in pairs
    )
    assert any(f["id"] == "identifier_leakage_risk" for f in art["data_quality_flags"])


def test_scenario6_class_imbalance_flag():
    df = pd.DataFrame({"c": ["a"] * 95 + ["b"] * 5, "v": range(100)})
    art = run_eda(df)
    assert any(
        f["id"] == "class_imbalance" and f["severity"] == "critical"
        for f in art["data_quality_flags"]
    )


def test_scenario12_router_dependency_order():
    reg = SkillRegistry.load_manifest(ROOT / "assets" / "skill-registry.json")
    order = reg.execution_order("comprehensive-data-analysis")
    ds_index = order.index("sub-descriptive-statistics")
    for dep in (
        "sub-missing-data-diagnostics",
        "sub-outlier-detection",
        "sub-relationship-discovery",
        "sub-data-quality-flagging",
    ):
        assert order.index(dep) > ds_index


def test_scenario10_artifact_valid_for_downstream(settings, mixed_df):
    art = run_eda(mixed_df, settings=settings)
    assert validate_artifact(art) == []
    severities = [f["severity"] for f in art["data_quality_flags"]]
    assert severities == sorted(
        severities, key=lambda s: {"critical": 0, "warning": 1, "info": 2}.get(s, 3)
    )
