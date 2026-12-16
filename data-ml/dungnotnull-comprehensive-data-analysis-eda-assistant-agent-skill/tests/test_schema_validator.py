"""Tests for tools/schema_validator.py."""

from __future__ import annotations

import json
from pathlib import Path

from tools.schema_validator import (
    main,
    validate_artifact,
    validate_with_jsonschema,
)

ROOT = Path(__file__).resolve().parent.parent


def _valid(settings, mixed_df):
    from tools.pipeline import run_eda

    return run_eda(mixed_df, name="t", source="fixture", settings=settings)


def test_valid_artifact_passes(settings, mixed_df):
    art = _valid(settings, mixed_df)
    errors = validate_artifact(art)
    assert errors == [], errors


def test_jsonschema_layer_runs(settings, mixed_df):
    art = _valid(settings, mixed_df)
    errs = validate_with_jsonschema(art, settings.report_schema_path)
    assert errs == []


def test_missing_top_level(settings, mixed_df):
    art = _valid(settings, mixed_df)
    del art["key_findings"]
    errors = validate_artifact(art)
    assert any("key_findings" in e for e in errors)


def test_invalid_frameworks_cited(settings, mixed_df):
    art = _valid(settings, mixed_df)
    art["frameworks_cited"] = []
    errors = validate_artifact(art)
    assert any("frameworks_cited" in e for e in errors)


def test_invalid_severity(settings, mixed_df):
    art = _valid(settings, mixed_df)
    art["data_quality_flags"].append({"id": "x", "severity": "bogus", "message": "m"})
    errors = validate_artifact(art)
    assert any("severity" in e for e in errors)


def test_low_confidence_requires_limitation(settings, mixed_df):
    art = _valid(settings, mixed_df)
    art["confidence"] = "low"
    art["limitations"] = []
    errors = validate_artifact(art)
    assert any("limitation" in e for e in errors)


def test_cli_valid_file(tmp_path, settings, mixed_df, capsys):
    art = _valid(settings, mixed_df)
    p = tmp_path / "a.json"
    p.write_text(json.dumps(art, default=str), encoding="utf-8")
    code = main([str(p)])
    assert code == 0
    assert "VALID" in capsys.readouterr().out


def test_cli_invalid_file(tmp_path, settings, mixed_df, capsys):
    art = _valid(settings, mixed_df)
    del art["schema_version"]
    p = tmp_path / "b.json"
    p.write_text(json.dumps(art, default=str), encoding="utf-8")
    code = main([str(p)])
    assert code == 1
    assert "INVALID" in capsys.readouterr().out
