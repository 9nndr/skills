#!/usr/bin/env python3
"""Merge current-agent local-video analyses into doc-to-md Markdown."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


class VideoAnalysisMergeError(RuntimeError):
    pass


def _load(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise VideoAnalysisMergeError("cannot read JSON " + str(path) + ": " + str(exc)) from exc
    if not isinstance(value, dict):
        raise VideoAnalysisMergeError(str(path) + " must contain a JSON object")
    return value


def _lines(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    return [line.strip() for line in str(value or "").splitlines() if line.strip()]


def _block(result: dict[str, Any]) -> str:
    lines = ["> Video analysis (current agent):"]
    for label, key in (("Summary", "summary"), ("Transcript", "transcript"), ("Key scenes", "key_scenes"), ("Warnings", "warnings")):
        values = _lines(result.get(key))
        if values:
            lines.append("> " + label + ": " + "; ".join(values))
    if result.get("confidence") not in (None, ""):
        lines.append("> Confidence: " + str(result["confidence"]))
    return "\n".join(lines)


def _update_manifest(manifest_path: Path, results: dict[str, dict[str, Any]]) -> int:
    data = _load(manifest_path)
    attachments = data.get("attachments")
    if not isinstance(attachments, list):
        raise VideoAnalysisMergeError("manifest must contain an attachments array")
    updated = 0
    for attachment in attachments:
        if not isinstance(attachment, dict) or str(attachment.get("modality") or "") != "video":
            continue
        result = results.get(str(attachment.get("asset_id") or ""))
        if not result:
            continue
        for key in ("summary", "transcript", "key_scenes", "warnings", "confidence"):
            if result.get(key) not in (None, "", []):
                attachment[key] = result[key]
        attachment["extraction_version"] = "doc-to-md.video-analysis.v1"
        updated += 1
    manifest_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return updated


def merge(
    markdown: Path,
    tasks: Path,
    results: Path,
    output: Path,
    strict: bool,
    manifest_path: Path | None = None,
) -> dict[str, Any]:
    task_data, result_data = _load(tasks), _load(results)
    task_rows, result_rows = task_data.get("videos"), result_data.get("videos")
    if not isinstance(task_rows, list) or not isinstance(result_rows, list):
        raise VideoAnalysisMergeError("both JSON files must contain a videos array")
    markers = {str(item.get("id")): str(item.get("marker")) for item in task_rows if isinstance(item, dict) and item.get("id") and item.get("marker")}
    by_id = {str(item.get("id")): item for item in result_rows if isinstance(item, dict) and item.get("id")}
    unknown, pending = sorted(set(by_id) - set(markers)), sorted(set(markers) - set(by_id))
    if strict and (unknown or pending):
        raise VideoAnalysisMergeError("pending or unknown video analysis IDs")
    try:
        text = markdown.read_text(encoding="utf-8")
    except OSError as exc:
        raise VideoAnalysisMergeError("cannot read Markdown " + str(markdown) + ": " + str(exc)) from exc
    applied = 0
    for analysis_id, result in by_id.items():
        marker = markers.get(analysis_id)
        if marker and marker in text:
            text = text.replace(marker, _block(result), 1)
            applied += 1
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(text, encoding="utf-8")
    manifest_updated = _update_manifest(manifest_path, by_id) if manifest_path else 0
    return {
        "markdown": str(output), "applied": applied, "pending": len(pending), "unknown": unknown,
        "manifest_updated": manifest_updated,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="merge current-agent video analyses into Markdown")
    parser.add_argument("markdown")
    parser.add_argument("tasks")
    parser.add_argument("results")
    parser.add_argument("--out")
    parser.add_argument("--manifest", help="update matching video attachments in this manifest")
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    markdown = Path(args.markdown)
    try:
        result = merge(
            markdown,
            Path(args.tasks),
            Path(args.results), Path(args.out) if args.out else markdown,
            args.strict, Path(args.manifest) if args.manifest else None,
        )
    except VideoAnalysisMergeError as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False))
        return 1
    print(json.dumps(result, ensure_ascii=False) if args.json else result["markdown"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
