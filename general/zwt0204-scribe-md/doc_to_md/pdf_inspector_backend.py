"""Optional local PDF routing through Firecrawl pdf-inspector."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from doc_to_md.book_to_skill.sanitize import sanitize_extracted_text
from doc_to_md.book_to_skill.utils import estimate_tokens


MIN_AUTO_CONFIDENCE = 0.80


class PdfInspectorError(RuntimeError):
    pass


def _value(result: Any, name: str, default: Any = None) -> Any:
    return getattr(result, name, default)


def _classification(result: Any) -> dict[str, Any]:
    return {
        "pdf_type": str(_value(result, "pdf_type", "unknown")).lower(),
        "confidence": float(_value(result, "confidence", 0.0) or 0.0),
        "pages_needing_ocr": list(_value(result, "pages_needing_ocr", []) or []),
        "page_count": int(_value(result, "page_count", 0) or 0),
    }


def extract_pdf(path: Path, engine: str) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    """Return Markdown metadata or a local-fallback routing decision.

    ``auto`` only accepts high-confidence native-text PDFs. ``inspector`` is
    explicit and returns a clear error instead of silently selecting another
    engine. The caller owns the legacy fallback.
    """
    try:
        import pdf_inspector  # type: ignore
    except ImportError as exc:
        if engine == "inspector":
            raise PdfInspectorError(
                "pdf-inspector is not installed; run: python -m pip install pdf-inspector"
            ) from exc
        return None, {"requested": engine, "effective": "legacy", "reason": "pdf-inspector unavailable"}

    try:
        detection = _classification(pdf_inspector.detect_pdf(str(path)))
    except Exception as exc:
        if engine == "inspector":
            raise PdfInspectorError("pdf-inspector detection failed: " + str(exc)) from exc
        return None, {"requested": engine, "effective": "legacy", "reason": "detection failed: " + str(exc)}

    pdf_type = detection["pdf_type"]
    if engine == "auto" and (pdf_type != "text_based" or detection["confidence"] < MIN_AUTO_CONFIDENCE):
        reason = "requires OCR" if pdf_type in {"scanned", "image_based", "mixed"} else "low classification confidence"
        return None, {"requested": engine, "effective": "legacy", "reason": reason, **detection}

    try:
        result = pdf_inspector.process_pdf(str(path))
    except Exception as exc:
        if engine == "inspector":
            raise PdfInspectorError("pdf-inspector extraction failed: " + str(exc)) from exc
        return None, {"requested": engine, "effective": "legacy", "reason": "extraction failed: " + str(exc), **detection}

    text = str(_value(result, "markdown", "") or "")
    has_encoding_issues = bool(_value(result, "has_encoding_issues", False))
    if not text.strip() or has_encoding_issues:
        reason = "broken font encoding" if has_encoding_issues else "no Markdown output"
        if engine == "inspector":
            raise PdfInspectorError("pdf-inspector cannot safely extract this PDF: " + reason)
        return None, {"requested": engine, "effective": "legacy", "reason": reason, **detection}

    text, removed_invisible = sanitize_extracted_text(text)
    if not text.strip():
        raise PdfInspectorError("pdf-inspector output contained no visible content after sanitization")
    page_count = int(_value(result, "page_count", detection["page_count"]) or detection["page_count"])
    metadata = {
        "source_file": str(path.resolve()),
        "filename": path.name,
        "format": "pdf",
        "extraction_method": "pdf-inspector",
        "pdf_engine": "inspector",
        "file_size_mb": round(os.path.getsize(path) / (1024 * 1024), 2),
        "pages_label": "pages",
        "pages": page_count,
        "chars": len(text),
        "words": len(text.split()),
        "estimated_tokens": estimate_tokens(text),
        "pdf_inspector": {
            "requested": engine,
            "effective": "inspector",
            "pdf_type": str(_value(result, "pdf_type", pdf_type)).lower(),
            "confidence": float(_value(result, "confidence", detection["confidence"]) or 0.0),
            "pages_needing_ocr": list(_value(result, "pages_needing_ocr", detection["pages_needing_ocr"]) or []),
            "has_encoding_issues": has_encoding_issues,
            "is_complex_layout": bool(_value(result, "is_complex_layout", False)),
            "pages_with_tables": list(_value(result, "pages_with_tables", []) or []),
            "pages_with_columns": list(_value(result, "pages_with_columns", []) or []),
            "removed_invisible": removed_invisible,
        },
    }
    return {"full_text": text, "metadata": metadata}, metadata["pdf_inspector"]
