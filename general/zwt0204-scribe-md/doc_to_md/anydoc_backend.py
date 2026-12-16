"""Optional local office-document extraction through Firecrawl anydoc."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from doc_to_md.book_to_skill.sanitize import sanitize_extracted_text
from doc_to_md.book_to_skill.utils import estimate_tokens


ANYDOC_EXTENSIONS = {
    ".doc", ".docx", ".docm", ".odt", ".rtf", ".epub", ".csv",
    ".ppt", ".pps", ".pot", ".pptx", ".pptm", ".ppsx", ".ppsm", ".odp",
    ".xls", ".xlsx", ".xlsm", ".xlsb", ".ods",
}


class AnyDocError(RuntimeError):
    pass


def _detected_format(module: Any, path: Path) -> str:
    try:
        detected = module.format_from_path(str(path))
    except Exception:
        detected = None
    return str(detected or path.suffix.lstrip(".")).lower()


def extract_document(path: Path, engine: str) -> tuple[dict[str, Any] | None, dict[str, Any]]:
    """Return AnyDoc Markdown or an explicit legacy-fallback decision."""
    extension = path.suffix.lower()
    if extension not in ANYDOC_EXTENSIONS:
        if engine == "anydoc":
            raise AnyDocError("anydoc does not support " + (extension or "this extension"))
        return None, {"requested": engine, "effective": "legacy", "reason": "format not supported by anydoc"}
    try:
        import anydoc  # type: ignore
    except ImportError as exc:
        if engine == "anydoc":
            raise AnyDocError("firecrawl-anydoc is not installed; run: python -m pip install firecrawl-anydoc") from exc
        return None, {"requested": engine, "effective": "legacy", "reason": "firecrawl-anydoc unavailable"}
    try:
        text = str(anydoc.to_markdown(str(path)) or "")
    except Exception as exc:
        if engine == "anydoc":
            raise AnyDocError("anydoc extraction failed: " + str(exc)) from exc
        return None, {"requested": engine, "effective": "legacy", "reason": "extraction failed: " + str(exc)}
    text, removed_invisible = sanitize_extracted_text(text)
    if not text.strip():
        if engine == "anydoc":
            raise AnyDocError("anydoc returned no visible Markdown")
        return None, {"requested": engine, "effective": "legacy", "reason": "no visible Markdown output"}
    metadata = {
        "source_file": str(path.resolve()),
        "filename": path.name,
        "format": _detected_format(anydoc, path),
        "extraction_method": "anydoc",
        "local_engine": "anydoc",
        "file_size_mb": round(os.path.getsize(path) / (1024 * 1024), 2),
        "pages_label": "sections",
        "pages": 0,
        "chars": len(text),
        "words": len(text.split()),
        "estimated_tokens": estimate_tokens(text),
        "anydoc": {
            "requested": engine,
            "effective": "anydoc",
            "format_detected": _detected_format(anydoc, path),
            "removed_invisible": removed_invisible,
            "assets": "not extracted by the text-only adapter",
        },
    }
    return {"full_text": text, "metadata": metadata}, metadata["anydoc"]

