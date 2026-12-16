#!/usr/bin/env python3
"""Optional OpenAI-compatible vision client for image analysis."""
from __future__ import annotations

import base64
import json
import mimetypes
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from doc_to_md.config import Settings

DEFAULT_TIMEOUT = 120
_ANALYSIS_PROMPT = """Analyze this document image. Return JSON only with this shape:
{
  "description": "what is visibly present",
  "ocr_text": "visible text, verbatim",
  "operation_summary": "short summary of the visible operation or figure",
  "key_elements": ["visible element", "..."],
  "warnings": ["uncertainty or unreadable region"],
  "confidence": 0.0
}
Rules: describe only what is visible. Do not invent hidden text, numbers, or labels.
Use an empty string or empty array when a field is unavailable. confidence is 0 to 1.
"""


class LlmError(RuntimeError):
    pass


def analyze_image_file(path: Path, settings: Settings, timeout: int = DEFAULT_TIMEOUT) -> dict[str, Any]:
    if not settings.llm_configured():
        raise LlmError(
            "image analysis LLM is not configured; set DOC_TO_MD_LLM_API_KEY, "
            "DOC_TO_MD_LLM_BASE_URL, and DOC_TO_MD_LLM_MODEL (or pass --llm-* flags)"
        )
    path = Path(path)
    if not path.is_file():
        raise LlmError("image file not found: " + str(path))
    mime = mimetypes.guess_type(str(path))[0] or "application/octet-stream"
    payload = {
        "model": settings.llm_model.strip(),
        "temperature": 0,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": _ANALYSIS_PROMPT},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": "data:" + mime + ";base64," + base64.b64encode(path.read_bytes()).decode("ascii"),
                        },
                    },
                ],
            }
        ],
    }
    text = _chat_completions(settings, payload, timeout)
    parsed = _parse_json_object(text)
    return _normalize_result(parsed, text)


def analyze_image_tasks(tasks: dict[str, Any], settings: Settings, timeout: int = DEFAULT_TIMEOUT) -> dict[str, Any]:
    images = tasks.get("images") if isinstance(tasks, dict) else None
    if not isinstance(images, list):
        raise LlmError("image analysis tasks must contain an images array")
    results = []
    for item in images:
        if not isinstance(item, dict) or not item.get("id"):
            continue
        local_path = str(item.get("local_path") or "").strip()
        result: dict[str, Any] = {"id": str(item["id"])}
        if not local_path:
            result["warnings"] = ["no local image path; skipped LLM analysis"]
            result["confidence"] = 0
            results.append(result)
            continue
        try:
            analyzed = analyze_image_file(Path(local_path), settings, timeout)
        except LlmError as exc:
            result["warnings"] = [str(exc)]
            result["confidence"] = 0
            results.append(result)
            continue
        analyzed["id"] = str(item["id"])
        results.append(analyzed)
    return {"schema": "doc-to-md.image-analysis.v1", "images": results}


def _chat_completions(settings: Settings, payload: dict[str, Any], timeout: int) -> str:
    endpoint = settings.llm_base_url.rstrip("/") + "/chat/completions"
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(endpoint, data=body, method="POST")
    request.add_header("Content-Type", "application/json")
    request.add_header("Authorization", "Bearer " + settings.llm_api_key.strip())
    request.add_header("User-Agent", "doc-to-md")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read()
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:500]
        raise LlmError("LLM HTTP " + str(exc.code) + " " + exc.reason + ": " + detail) from exc
    except urllib.error.URLError as exc:
        raise LlmError("LLM network error: " + str(exc.reason)) from exc
    try:
        data = json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeDecodeError) as exc:
        raise LlmError("unparseable LLM response") from exc
    try:
        content = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise LlmError("LLM response missing choices[0].message.content") from exc
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict) and item.get("text"):
                parts.append(str(item["text"]))
            elif isinstance(item, str):
                parts.append(item)
        content = "\n".join(parts)
    if not isinstance(content, str) or not content.strip():
        raise LlmError("LLM returned empty content")
    return content.strip()


def _parse_json_object(text: str) -> dict[str, Any] | None:
    candidates = [text]
    if "```" in text:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end > start:
            candidates.append(text[start:end + 1])
    else:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end > start:
            candidates.append(text[start:end + 1])
    for candidate in candidates:
        try:
            value = json.loads(candidate)
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict):
            return value
    return None


def _normalize_result(parsed: dict[str, Any] | None, raw_text: str) -> dict[str, Any]:
    if parsed is None:
        return {"description": raw_text, "ocr_text": "", "warnings": ["model did not return JSON"], "confidence": 0}
    result: dict[str, Any] = {}
    for key in ("description", "ocr_text", "operation_summary"):
        value = parsed.get(key)
        if value not in (None, ""):
            result[key] = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    for key in ("key_elements", "warnings"):
        value = parsed.get(key)
        if isinstance(value, list):
            result[key] = [str(item).strip() for item in value if str(item).strip()]
        elif value not in (None, ""):
            result[key] = [str(value)]
    confidence = parsed.get("confidence")
    if isinstance(confidence, (int, float)):
        result["confidence"] = max(0.0, min(1.0, float(confidence)))
    return result
