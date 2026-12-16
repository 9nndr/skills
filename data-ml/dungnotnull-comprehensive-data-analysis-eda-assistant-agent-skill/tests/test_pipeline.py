"""Tests for the end-to-end EDA pipeline."""

from __future__ import annotations

import json
from pathlib import Path

from tools.pipeline import run_eda, save_artifact
from tools.schema_validator import validate_artifact


def test_run_eda_valid_artifact(settings, mixed_df):
    art = run_eda(mixed_df, name="t", source="fixture", settings=settings)
    assert art["schema_version"] == "eda-report-artifact/v1"
    assert art["skill_id"] == 47
    assert validate_artifact(art) == []
    assert len(art["data_quality_flags"]) >= 1
    assert len(art["key_findings"]) >= 1
    assert len(art["frameworks_cited"]) >= 1


def test_run_eda_emits_events(settings, mixed_df):
    from tools.event_bus import EventBus

    bus = EventBus()
    kinds = []
    bus.subscribe(lambda e: kinds.append(e.kind))
    from tools.hooks import HarnessContext

    ctx = HarnessContext.create(settings=settings, bus=bus)
    run_eda(mixed_df, settings=settings, context=ctx)
    assert "harness.start" in kinds
    assert "harness.end" in kinds
    assert any(k.startswith("phase.") for k in kinds)


def test_run_eda_empty_dataset(settings, empty_df):
    art = run_eda(empty_df, settings=settings)
    assert art["dataset"]["n_rows"] == 0
    assert art["confidence"] == "low"


def test_run_eda_render_charts(tmp_path, settings, mixed_df):
    from dataclasses import replace

    s = replace(
        settings,
        root_dir=tmp_path,
        flags=replace(settings.flags, enable_visualization_render=True),
    )
    art = run_eda(mixed_df, settings=s, render=True)
    assert "rendered_charts" in art
    assert art["rendered_charts"]["files"]
    # charts must be written under the temp root, never the repo assets.
    for path in art["rendered_charts"]["files"].values():
        assert str(tmp_path) in path


def test_run_eda_small_sample_low_confidence(settings, rng):
    import pandas as pd

    df = pd.DataFrame({"a": rng.normal(0, 1, size=10), "b": rng.normal(0, 1, size=10)})
    art = run_eda(df, settings=settings)
    assert art["confidence"] == "low"


def test_save_artifact(tmp_path, settings, mixed_df):
    art = run_eda(mixed_df, settings=settings)
    p = save_artifact(art, tmp_path / "out" / "r.json")
    assert p.exists()
    data = json.loads(p.read_text(encoding="utf-8"))
    assert data["schema_version"] == "eda-report-artifact/v1"


def test_sample_artifact_file_is_valid():
    path = Path(__file__).resolve().parent.parent / "assets" / "sample-eda-artifact.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert validate_artifact(data) == []
