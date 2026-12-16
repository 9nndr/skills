"""Validate EDA report artifacts against the shared ``eda-report-artifact/v1`` schema.

The validator combines two layers:

1. **JSON Schema** validation against ``assets/eda-report-schema.json`` (via
   the ``jsonschema`` library when available) for structural conformance.
2. **Semantic quality-gate** checks (hand-written) that enforce the skill's
   non-skippable gates: at least one named framework cited, every data-quality
   flag carries a severity, descriptive statistics has the expected shape,
   confidence is consistent with the limitations surfaced, etc.

It degrades gracefully: if ``jsonschema`` is unavailable, only the semantic
checks run and a note is added. Both layers return a list of error strings;
an empty list means valid.
"""

from __future__ import annotations

import json
import logging
import sys
from pathlib import Path
from typing import Any

from config import get_settings

logger = logging.getLogger(__name__)

SCHEMA_VERSION = "eda-report-artifact/v1"
ALLOWED_SEVERITIES = {"info", "warning", "critical"}
ALLOWED_CONFIDENCE = {"high", "medium", "low"}
ALLOWED_PRIORITY = {"high", "medium", "low"}

try:
    import jsonschema  # type: ignore

    _HAS_JSONSCHEMA = True
except Exception:  # pragma: no cover - optional dependency
    _HAS_JSONSCHEMA = False


def _is_mapping(value: Any) -> bool:
    return isinstance(value, dict)


def _load_schema(path: Path | None = None) -> dict[str, Any]:
    path = path or get_settings().report_schema_path
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    return data


def validate_with_jsonschema(data: Any, schema_path: Path | None = None) -> list[str]:
    """Validate ``data`` against the JSON schema; returns error strings."""
    if not _HAS_JSONSCHEMA:
        return ["jsonschema library unavailable; structural validation skipped."]
    try:
        schema = _load_schema(schema_path)
    except Exception as exc:  # noqa: BLE001
        return [f"Could not load schema file: {exc}"]

    validator_cls = jsonschema.Draft202012Validator
    validator = validator_cls(schema)
    errors: list[str] = []
    for err in sorted(validator.iter_errors(data), key=lambda e: list(e.path)):
        loc = "/".join(str(p) for p in err.path) or "<root>"
        errors.append(f"{loc}: {err.message}")
    return errors


def validate_semantic(data: Any) -> list[str]:
    """Cross-field semantic quality-gate validation."""
    errors: list[str] = []
    if not _is_mapping(data):
        return ["Artifact must be a JSON object"]

    if data.get("schema_version") != SCHEMA_VERSION:
        errors.append(
            f"schema_version must be {SCHEMA_VERSION!r}, got {data.get('schema_version')!r}"
        )

    if data.get("skill_id") != get_settings().skill_id:
        errors.append(f"skill_id must be {get_settings().skill_id}, got {data.get('skill_id')!r}")
    if data.get("skill_slug") != get_settings().skill_slug:
        errors.append(f"skill_slug must be {get_settings().skill_slug!r}")

    frameworks = data.get("frameworks_cited")
    if not isinstance(frameworks, list) or len(frameworks) < 1:
        errors.append("frameworks_cited must list at least one named framework")

    key_findings = data.get("key_findings")
    if not isinstance(key_findings, list) or len(key_findings) < 1:
        errors.append("key_findings must be a non-empty list")

    flags = data.get("data_quality_flags")
    if not isinstance(flags, list):
        errors.append("data_quality_flags must be a list")
    else:
        for i, flag in enumerate(flags):
            if not _is_mapping(flag):
                errors.append(f"data_quality_flags[{i}] must be an object")
                continue
            if not flag.get("id"):
                errors.append(f"data_quality_flags[{i}].id must be non-empty")
            sev = flag.get("severity")
            if sev not in ALLOWED_SEVERITIES:
                errors.append(f"data_quality_flags[{i}].severity invalid: {sev!r}")
            if not flag.get("message"):
                errors.append(f"data_quality_flags[{i}].message must be non-empty")

    confidence = data.get("confidence")
    if confidence not in ALLOWED_CONFIDENCE:
        errors.append(f"confidence must be one of {sorted(ALLOWED_CONFIDENCE)}, got {confidence!r}")

    suggestions = data.get("modeling_suggestions")
    if not isinstance(suggestions, list):
        errors.append("modeling_suggestions must be a list")
    else:
        for i, s in enumerate(suggestions):
            if not _is_mapping(s):
                errors.append(f"modeling_suggestions[{i}] must be an object")
                continue
            if not s.get("suggestion"):
                errors.append(f"modeling_suggestions[{i}].suggestion must be non-empty")
            if not s.get("rationale"):
                errors.append(f"modeling_suggestions[{i}].rationale must be non-empty")
            pr = s.get("priority")
            if pr is not None and pr not in ALLOWED_PRIORITY:
                errors.append(f"modeling_suggestions[{i}].priority invalid: {pr!r}")

    # Descriptive statistics shape.
    ds = data.get("descriptive_statistics")
    if not _is_mapping(ds):
        errors.append("descriptive_statistics must be an object")
    else:
        if not _is_mapping(ds.get("summary")):
            errors.append("descriptive_statistics.summary must be an object")
        if not _is_mapping(ds.get("columns")):
            errors.append("descriptive_statistics.columns must be an object")

    # Confidence/limitations consistency: low confidence should surface limitations.
    if confidence == "low":
        limitations = data.get("limitations", [])
        if not isinstance(limitations, list) or len(limitations) < 1:
            errors.append("confidence='low' requires at least one explicit limitation")

    return errors


def validate_artifact(data: Any, schema_path: Path | None = None) -> list[str]:
    """Full validation: JSON Schema + semantic quality gates. Empty == valid."""
    errors = validate_with_jsonschema(data, schema_path)
    errors.extend(validate_semantic(data))
    # Drop the informational jsonschema-unavailable note when semantic checks
    # would otherwise duplicate confusion; keep it only if it is the only entry.
    if len(errors) > 1:
        errors = [e for e in errors if "jsonschema library unavailable" not in e]
    return errors


def main(argv: list[str] | None = None) -> int:
    """CLI entry point: validate one or more JSON artifact files."""
    argv = argv or sys.argv[1:]
    if not argv:
        print("Usage: python -m tools.schema_validator <artifact.json> [...]", file=sys.stderr)
        return 1

    exit_code = 0
    for path_str in argv:
        path = Path(path_str)
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            print(f"{path}: ERROR reading/parsing JSON: {exc}")
            exit_code = 1
            continue
        errors = validate_artifact(data)
        if errors:
            print(f"{path}: INVALID")
            for err in errors:
                print(f"  - {err}")
            exit_code = 1
        else:
            print(f"{path}: VALID")
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
