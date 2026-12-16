#!/usr/bin/env python3
"""convert_to_md.py — local backend wrapper for the doc-to-md skill.

Self-contained relative to this folder. If the `book_to_skill` Python package
is importable (pip-installed or on PYTHONPATH), this reuses its full multi-format
extraction chain (encoding sniff, XXE scan, sanitization, fallback ladders).
If it is NOT importable, it prints a precise message and exits non-zero: the
local backend cannot run without those parsers (use mineru_tool.py for cloud).

Emits one JSON object on stdout (same shape as mineru_tool.py):
  {"full_text": "...", "metadata": {...}, "hints": {...}}

No network. Run from the skill root:
  python scripts/convert_to_md.py <path> [--mode technical|text] --json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
import contextlib
from doc_to_md.anydoc_backend import AnyDocError, extract_document
from doc_to_md.book_to_skill import resolve_input_files, extract_single_file, ExtractionError  # type: ignore
from doc_to_md.book_to_skill.utils import _chapter_number  # type: ignore  # reuse heading logic
from doc_to_md.pdf_inspector_backend import PdfInspectorError, extract_pdf
from doc_to_md.pptx_to_md import PptxError, metadata_for as pptx_metadata_for, parse_pptx, render_pptx
from doc_to_md.tabular import DEFAULT_MAX_ROWS, extract_tabular

_MIN_TABLE_ROWS = 3
_TAB_SPLIT = re.compile(r"\t+")
_SPACE_SPLIT = re.compile(r" {2,}")
_FENCE_RE = re.compile(r"^\s*(```|~~~)")
_TABULAR_EXTENSIONS = {".csv", ".tsv", ".xlsx", ".xls", ".xlsm"}


def _heading_candidates(text: str, limit: int = 500) -> list:
    seen, out = set(), []
    for line in text.splitlines():
        if len(out) >= limit:
            break
        num = _chapter_number(line)
        if num is None:
            continue
        s = line.strip()
        if s and s not in seen:
            seen.add(s); out.append(s)
    return out


def _table_ranges(text: str):
    lines = text.splitlines(); ranges = []; start = None; count = 0
    for idx, line in enumerate(lines):
        if _FENCE_RE.match(line):
            if start is not None and count >= _MIN_TABLE_ROWS:
                ranges.append((start, idx - 1))
            start, count = None, 0; continue
        stripped = line.strip()
        if stripped.startswith("|") and stripped.endswith("|"):
            cells = len(stripped.split("|")) - 2
        else:
            cells = len([c for c in _TAB_SPLIT.split(line) if c]) if "\t" in line else \
                    len([c for c in _SPACE_SPLIT.split(line.rstrip()) if c])
        if cells >= 2:
            if start is None:
                start, count = idx, 1
            else:
                count += 1
        else:
            if start is not None and count >= _MIN_TABLE_ROWS:
                ranges.append((start, idx - 1))
            start, count = None, 0
    if start is not None and count >= _MIN_TABLE_ROWS:
        ranges.append((start, len(lines) - 1))
    return ranges


def _fenced_candidates(text: str):
    lines = text.splitlines(); ranges = []; in_fence = False; start = -1
    for idx, line in enumerate(lines):
        if _FENCE_RE.match(line):
            if in_fence:
                ranges.append((start, idx)); in_fence = False
            else:
                start = idx; in_fence = True
    return ranges


def _hints(text: str) -> dict:
    return {
        "heading_candidates": _heading_candidates(text),
        "table_ranges": _table_ranges(text),
        "fenced_candidates": _fenced_candidates(text),
    }


def process(
    path: Path,
    mode: str,
    install_mode: str,
    max_rows: int = DEFAULT_MAX_ROWS,
    header_row: bool = True,
    delimiter: str | None = None,
    pdf_engine: str = "auto",
    local_engine: str = "auto",
) -> dict:
    extension = path.suffix.lower()
    if extension in _TABULAR_EXTENSIONS and local_engine != "anydoc":
        text, metadata = extract_tabular(
            path,
            delimiter=delimiter,
            max_rows=max_rows,
            header_row=header_row,
        )
        metadata.update({
            "extraction_mode": mode,
            "install_mode": install_mode,
            "words": len(text.split()),
        })
        return {"full_text": text, "metadata": metadata, "hints": _hints(text)}

    if extension == ".pptx" and local_engine == "legacy":
        presentation = parse_pptx(path, None, include_images=False, include_videos=False)
        text = render_pptx(presentation)
        metadata = pptx_metadata_for(presentation, text)
        metadata.update({"extraction_mode": mode, "install_mode": install_mode})
        return {"full_text": text, "metadata": metadata, "hints": _hints(text)}
    if extension == ".ppt" and local_engine == "legacy":
        raise ExtractionError("local presentation extraction supports .pptx only; use MinerU or convert the .ppt file first")

    anydoc_route = None
    if extension != ".pdf" and local_engine != "legacy":
        anydoc_result, anydoc_route = extract_document(path, local_engine)
        if anydoc_result is not None:
            text = anydoc_result["full_text"]
            metadata = dict(anydoc_result["metadata"])
            metadata.update({"extraction_mode": mode, "install_mode": install_mode})
            return {"full_text": text, "metadata": metadata, "hints": _hints(text)}

    if extension == ".pptx":
        presentation = parse_pptx(path, None, include_images=False, include_videos=False)
        text = render_pptx(presentation)
        metadata = pptx_metadata_for(presentation, text)
        metadata.update({"extraction_mode": mode, "install_mode": install_mode})
        if anydoc_route:
            metadata["anydoc"] = anydoc_route
        return {"full_text": text, "metadata": metadata, "hints": _hints(text)}
    if extension == ".ppt":
        raise ExtractionError("local presentation extraction supports .pptx only; use MinerU or convert the .ppt file first")

    inspector_route = None
    if path.suffix.lower() == ".pdf" and pdf_engine != "legacy" and (pdf_engine == "inspector" or mode == "text"):
        inspector_result, inspector_route = extract_pdf(path, pdf_engine)
        if inspector_result is not None:
            text = inspector_result["full_text"]
            metadata = dict(inspector_result["metadata"])
            metadata.update({"extraction_mode": mode, "install_mode": install_mode})
            return {"full_text": text, "metadata": metadata, "hints": _hints(text)}

    files = resolve_input_files([str(path)])
    if not files:
        raise ExtractionError(f"No supported file found for: {path}")
    with contextlib.redirect_stdout(sys.stderr):
        res = extract_single_file(files[0], mode, install_mode)
    text = res["text"]; metadata = dict(res); metadata.pop("text", None)
    if inspector_route:
        metadata["pdf_inspector"] = inspector_route
    if anydoc_route:
        metadata["anydoc"] = anydoc_route
    return {"full_text": text,
            "metadata": {**metadata, "extraction_mode": mode, "install_mode": install_mode},
            "hints": _hints(text)}


def main() -> int:
    ap = argparse.ArgumentParser(description="local doc-to-md wrapper (reuses book_to_skill)")
    ap.add_argument("path")
    ap.add_argument("--mode", choices=["technical", "text"], default="text")
    ap.add_argument("--install-missing", choices=["ask", "yes", "no"], default="no")
    ap.add_argument("--max-rows", type=int, default=DEFAULT_MAX_ROWS,
                    help="maximum rows per CSV or sheet (default: 500)")
    ap.add_argument("--no-header", action="store_true",
                    help="for tabular input, generate Column A/B headers and retain first row")
    ap.add_argument("--delimiter", default=None,
                    help="for CSV input; auto-detected when omitted")
    ap.add_argument("--pdf-engine", choices=["auto", "inspector", "legacy"], default="auto",
                    help="PDF local backend: auto routes native-text PDFs to pdf-inspector when installed")
    ap.add_argument("--local-engine", choices=["auto", "anydoc", "legacy"], default="auto",
                    help="non-PDF local backend: auto uses firecrawl-anydoc when installed")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()


    try:
        result = process(
            Path(args.path), args.mode, args.install_missing,
            max_rows=args.max_rows,
            header_row=not args.no_header,
            delimiter=args.delimiter,
            pdf_engine=args.pdf_engine,
            local_engine=args.local_engine,
        )
    except Exception as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False)); return 1

    if args.json:
        print(json.dumps(result, ensure_ascii=False))
    else:
        print(result["metadata"].get("extraction_method", "unknown"))
        print(f"words={result['metadata'].get('words', 0)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

