#!/usr/bin/env python3
"""Merge current-agent image analysis results into doc-to-md Markdown."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


class ImageAnalysisMergeError(RuntimeError):
    pass


def _load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ImageAnalysisMergeError("cannot read JSON " + str(path) + ": " + str(exc)) from exc
    if not isinstance(value, dict):
        raise ImageAnalysisMergeError(str(path) + " must contain a JSON object")
    return value


def _as_lines(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    text = str(value or "").strip()
    return [line.strip() for line in text.splitlines() if line.strip()]


def _quote(lines: list[str]) -> list[str]:
    return ["> " + line.replace("\r", "").replace("\n", " ") for line in lines]


def _analysis_block(result: dict[str, Any]) -> str:
    lines = ["> Image analysis (current agent):"]
    description = _as_lines(result.get("description"))
    if description:
        lines.extend(_quote(description))
    summary = _as_lines(result.get("operation_summary"))
    if summary:
        lines.append("> Operation summary: " + " ".join(summary))
    ocr_text = _as_lines(result.get("ocr_text"))
    if ocr_text:
        lines.append("> Visible text:")
        lines.extend(_quote(ocr_text))
    key_elements = _as_lines(result.get("key_elements"))
    if key_elements:
        lines.append("> Key elements: " + "; ".join(key_elements))
    warnings = _as_lines(result.get("warnings"))
    if warnings:
        lines.append("> Warnings: " + "; ".join(warnings))
    confidence = result.get("confidence")
    if confidence not in (None, ""):
        lines.append("> Confidence: " + str(confidence))
    return "\n".join(lines)


def _join_lines(value: Any) -> str:
    return " ".join(_as_lines(value))


def _update_manifest(manifest_path: Path, results: dict[str, dict[str, Any]]) -> int:
    data = _load_json(manifest_path)
    attachments = data.get("attachments")
    if not isinstance(attachments, list):
        raise ImageAnalysisMergeError("manifest must contain an attachments array")
    updated = 0
    for attachment in attachments:
        if not isinstance(attachment, dict) or str(attachment.get("modality") or "") != "image":
            continue
        result = results.get(str(attachment.get("asset_id") or ""))
        if not result:
            continue
        description = _join_lines(result.get("description"))
        summary = _join_lines(result.get("operation_summary"))
        ocr_text = _join_lines(result.get("ocr_text"))
        if description:
            attachment["caption"] = description
        if summary:
            attachment["summary"] = summary
        if ocr_text:
            attachment["ocr_text"] = ocr_text
        for key in ("key_elements", "warnings", "confidence"):
            if result.get(key) not in (None, "", []):
                attachment[key] = result[key]
        attachment["extraction_version"] = "doc-to-md.image-analysis.v1"
        updated += 1
    manifest_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return updated


def merge(
    markdown_path: Path,
    tasks_path: Path,
    results_path: Path,
    output_path: Path,
    strict: bool,
    manifest_path: Path | None = None,
) -> dict[str, Any]:
    tasks_data = _load_json(tasks_path)
    results_data = _load_json(results_path)
    tasks = tasks_data.get("images")
    results = results_data.get("images")
    if not isinstance(tasks, list) or not isinstance(results, list):
        raise ImageAnalysisMergeError("both JSON files must contain an images array")
    task_markers = {str(item.get("id")): str(item.get("marker")) for item in tasks if isinstance(item, dict) and item.get("id") and item.get("marker")}
    by_id = {str(item.get("id")): item for item in results if isinstance(item, dict) and item.get("id")}
    unknown = sorted(set(by_id) - set(task_markers))
    missing = sorted(set(task_markers) - set(by_id))
    if strict and (unknown or missing):
        details = []
        if missing:
            details.append("missing results: " + ", ".join(missing))
        if unknown:
            details.append("unknown result ids: " + ", ".join(unknown))
        raise ImageAnalysisMergeError("; ".join(details))
    try:
        markdown = markdown_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ImageAnalysisMergeError("cannot read Markdown " + str(markdown_path) + ": " + str(exc)) from exc
    applied = []
    for analysis_id, result in by_id.items():
        marker = task_markers.get(analysis_id)
        if not marker or marker not in markdown:
            continue
        markdown = markdown.replace(marker, _analysis_block(result), 1)
        applied.append(analysis_id)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(markdown, encoding="utf-8")
    manifest_updated = _update_manifest(manifest_path, by_id) if manifest_path else 0
    return {
        "markdown": str(output_path),
        "applied": len(applied),
        "pending": len(missing),
        "unknown": unknown,
        "manifest_updated": manifest_updated,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="merge current-agent image analyses into Markdown")
    parser.add_argument("markdown")
    parser.add_argument("tasks")
    parser.add_argument("results")
    parser.add_argument("--out", help="output Markdown path; defaults to replacing the input Markdown")
    parser.add_argument("--manifest", help="update matching image attachments in this manifest")
    parser.add_argument("--strict", action="store_true", help="fail unless every task has one known result")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    markdown_path = Path(args.markdown)
    try:
        result = merge(
            markdown_path,
            Path(args.tasks),
            Path(args.results),
            Path(args.out) if args.out else markdown_path,
            args.strict,
            Path(args.manifest) if args.manifest else None,
        )
    except ImageAnalysisMergeError as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False))
        return 1
    print(json.dumps(result, ensure_ascii=False) if args.json else result["markdown"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
