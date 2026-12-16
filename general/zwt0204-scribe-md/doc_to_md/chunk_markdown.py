#!/usr/bin/env python3
"""Write section-aware Markdown chunks as portable JSONL rows."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
from pathlib import Path
from typing import Any


CHUNK_SCHEMA = "doc-to-md.chunks.v1"
DEFAULT_INGEST_MAX_CHARS = 2000
DEFAULT_MERCHANT_ID = os.environ.get("DOC_MERCHANT_ID", "doc_merchant")
DEFAULT_BRAND_ID = os.environ.get("DOC_BRAND_ID", "doc_brand")
_SENTENCE_BOUNDARY_RE = re.compile(r"(?<=[。．.!?！？\n])\s*")
_PARAGRAPH_BOUNDARY = "\n\n"
_MARKDOWN_HEADING_RE = re.compile(r"^(#{1,6})[ \t]+\S.*$")
_MARKDOWN_FENCE_RE = re.compile(r"^[ \t]*(`{3,}|~{3,})(.*)$")
_MARKDOWN_TABLE_SEPARATOR_RE = re.compile(
    r"^[ \t]*\|?[ \t]*:?-{3,}:?[ \t]*(?:\|[ \t]*:?-{3,}:?[ \t]*)+\|?[ \t]*$"
)


def _safe_id(value: str) -> str:
    result = re.sub(r"[^a-zA-Z0-9_-]+", "-", value.strip()).strip("-").lower()
    return result or "document"


def _hint_values(value: Any) -> list[str]:
    if isinstance(value, str):
        values = value.split(",")
    elif isinstance(value, (list, tuple, set)):
        values = value
    else:
        return []
    result: list[str] = []
    seen: set[str] = set()
    for item in values:
        text = str(item).strip()
        if text and text not in seen:
            seen.add(text)
            result.append(text)
    return result


def _owner_value(value: str) -> int | str:
    text = str(value).strip()
    return int(text) if text.isdigit() else text


def _source_modality(metadata: dict[str, Any], explicit: str) -> str:
    if explicit.strip():
        return explicit.strip()
    media = metadata.get("media")
    if isinstance(media, dict) and int(media.get("images") or 0) > 0:
        return "text+image"
    return "text"


def _attachment_uris(attachment: dict[str, Any]) -> list[str]:
    return [
        str(attachment.get(key) or "").strip()
        for key in ("source_uri", "source_url", "url", "uri", "local")
        if str(attachment.get(key) or "").strip()
    ]


def _attachments_for_text(text: str, attachments: list[dict[str, Any]]) -> list[dict[str, Any]]:
    selected: list[dict[str, Any]] = []
    for attachment in attachments:
        if not isinstance(attachment, dict):
            continue
        uris = _attachment_uris(attachment)
        if uris and any(uri in text for uri in uris):
            selected.append(dict(attachment))
    return selected


def split_markdown(markdown: str, max_chars: int = DEFAULT_INGEST_MAX_CHARS) -> list[str]:
    """Match the application's Markdown drawer splitting for answer bodies.

    ``max_chars`` is the final ingest drawer limit.  The app reserves three
    characters for its ``A: `` prefix, so this standalone JSONL keeps its
    ``answer_text`` body within the same effective budget.
    """
    if max_chars < 120:
        raise ValueError("max_chars must be at least 120")
    body_budget = max_chars - len("A: ")
    return _chunk_markdown(markdown.strip(), max_chars=body_budget, overlap=80)


def _chunk_markdown(text: str, *, max_chars: int, overlap: int) -> list[str]:
    if len(text) <= max_chars:
        return [text]
    sections = _split_markdown_sections(text)
    segments: list[str] = []
    buffer = ""
    for section in sections:
        rendered = _render_markdown_section(section)
        if len(rendered) <= max_chars:
            candidate = f"{buffer}\n\n{rendered}" if buffer else rendered
            if len(candidate) <= max_chars:
                buffer = candidate
            else:
                segments.append(buffer)
                buffer = rendered
            continue
        if buffer:
            segments.append(buffer)
            buffer = ""
        segments.extend(_chunk_markdown_section(section, max_chars=max_chars, overlap=overlap))
    if buffer:
        segments.append(buffer)
    return segments or _chunk_text(text, max_chars=max_chars, overlap=overlap)


def _split_markdown_sections(text: str) -> list[tuple[tuple[str, ...], tuple[str, ...]]]:
    sections: list[tuple[tuple[str, ...], tuple[str, ...]]] = []
    heading_stack: list[tuple[int, str]] = []
    current_path: tuple[str, ...] = ()
    current_lines: list[str] = []
    active_fence = ""

    def flush() -> None:
        nonlocal current_lines
        if current_lines and any(line.strip() for line in current_lines):
            sections.append((current_path, tuple(_trim_blank_lines(current_lines))))
        current_lines = []

    for line in text.splitlines():
        fence_match = _MARKDOWN_FENCE_RE.match(line)
        if active_fence:
            current_lines.append(line)
            if _closes_markdown_fence(fence_match, active_fence):
                active_fence = ""
            continue
        if fence_match:
            active_fence = fence_match.group(1)
            current_lines.append(line)
            continue
        heading_match = _MARKDOWN_HEADING_RE.match(line)
        if not heading_match:
            current_lines.append(line)
            continue
        flush()
        level = len(heading_match.group(1))
        heading_stack = [item for item in heading_stack if item[0] < level]
        heading_stack.append((level, line.rstrip()))
        current_path = tuple(heading for _level, heading in heading_stack)
        current_lines = [line]
    flush()
    return sections or [((), tuple(text.splitlines()))]


def _render_markdown_section(section: tuple[tuple[str, ...], tuple[str, ...]]) -> str:
    heading_path, section_lines = section
    lines = list(section_lines)
    ancestors = list(heading_path[:-1]) if _section_starts_with_heading(lines) else list(heading_path)
    ancestor_text = "\n\n".join(_non_empty_markdown_parts(ancestors))
    section_text = "\n".join(lines).strip()
    if ancestor_text and section_text:
        return f"{ancestor_text}\n\n{section_text}"
    return ancestor_text or section_text


def _chunk_markdown_section(
    section: tuple[tuple[str, ...], tuple[str, ...]], *, max_chars: int, overlap: int,
) -> list[str]:
    heading_path, section_lines = section
    lines = list(section_lines)
    starts_with_heading = _section_starts_with_heading(lines)
    header = "\n\n".join(_non_empty_markdown_parts(list(heading_path)))
    body = "\n".join(lines[1:] if starts_with_heading else lines).strip()
    if not body:
        return _chunk_text(header, max_chars=max_chars, overlap=overlap)
    separator = "\n\n" if header else ""
    body_budget = max_chars - len(header) - len(separator)
    if body_budget <= 0:
        return _chunk_text(_render_markdown_section(section), max_chars=max_chars, overlap=overlap)
    body_segments = _chunk_markdown_blocks(body, max_chars=body_budget, overlap=overlap)
    return [f"{header}{separator}{segment}" if header else segment for segment in body_segments]


def _section_starts_with_heading(lines: list[str]) -> bool:
    return bool(lines and _MARKDOWN_HEADING_RE.match(lines[0]))


def _chunk_markdown_blocks(text: str, *, max_chars: int, overlap: int) -> list[str]:
    segments: list[str] = []
    buffer = ""
    for block in _markdown_blocks(text):
        candidate = f"{buffer}\n\n{block}" if buffer else block
        if len(candidate) <= max_chars:
            buffer = candidate
            continue
        if buffer:
            segments.append(buffer)
            buffer = ""
        if len(block) <= max_chars:
            buffer = block
        else:
            segments.extend(_split_oversized_markdown_block(block, max_chars=max_chars, overlap=overlap))
    if buffer:
        segments.append(buffer)
    return segments or [text]


def _markdown_blocks(text: str) -> list[str]:
    blocks: list[str] = []
    current: list[str] = []
    active_fence = ""

    def flush() -> None:
        nonlocal current
        if current and any(line.strip() for line in current):
            blocks.append("\n".join(_trim_blank_lines(current)))
        current = []

    for line in text.splitlines():
        fence_match = _MARKDOWN_FENCE_RE.match(line)
        if active_fence:
            current.append(line)
            if _closes_markdown_fence(fence_match, active_fence):
                active_fence = ""
        elif fence_match:
            active_fence = fence_match.group(1)
            current.append(line)
        elif not line.strip():
            flush()
        else:
            current.append(line)
    flush()
    return blocks


def _split_oversized_markdown_block(block: str, *, max_chars: int, overlap: int) -> list[str]:
    lines = block.splitlines()
    if _is_fenced_code_block(lines):
        return _split_fenced_code_block(lines, max_chars=max_chars)
    if _is_markdown_table(lines):
        return _split_markdown_table(lines, max_chars=max_chars)
    return _chunk_text(block, max_chars=max_chars, overlap=overlap)


def _is_fenced_code_block(lines: list[str]) -> bool:
    if len(lines) < 2:
        return False
    opener = _MARKDOWN_FENCE_RE.match(lines[0])
    closer = _MARKDOWN_FENCE_RE.match(lines[-1])
    return bool(opener and closer and opener.group(1)[0] == closer.group(1)[0] and len(closer.group(1)) >= len(opener.group(1)))


def _closes_markdown_fence(match: re.Match[str] | None, active_fence: str) -> bool:
    if match is None or not active_fence:
        return False
    fence = match.group(1)
    return fence.startswith(active_fence[0]) and len(fence) >= len(active_fence)


def _split_fenced_code_block(lines: list[str], *, max_chars: int) -> list[str]:
    opener, closer = lines[0], lines[-1]
    body_budget = max_chars - len(opener) - len(closer) - 2
    if body_budget <= 0:
        return _hard_chunk("\n".join(lines), max_chars=max_chars, overlap=0)
    return [f"{opener}\n{segment}\n{closer}" for segment in _chunk_lines("\n".join(lines[1:-1]), max_chars=body_budget)]


def _chunk_lines(text: str, *, max_chars: int) -> list[str]:
    segments: list[str] = []
    buffer = ""
    for line in text.splitlines():
        candidate = f"{buffer}\n{line}" if buffer else line
        if len(candidate) <= max_chars:
            buffer = candidate
        else:
            if buffer:
                segments.append(buffer)
            buffer = line if len(line) <= max_chars else ""
            if not buffer:
                segments.extend(_hard_chunk(line, max_chars=max_chars, overlap=0))
    if buffer or not segments:
        segments.append(buffer)
    return segments


def _is_markdown_table(lines: list[str]) -> bool:
    return len(lines) >= 2 and bool(_MARKDOWN_TABLE_SEPARATOR_RE.match(lines[1]))


def _split_markdown_table(lines: list[str], *, max_chars: int) -> list[str]:
    header = "\n".join(lines[:2])
    row_budget = max_chars - len(header) - 1
    if row_budget <= 0:
        return _hard_chunk("\n".join(lines), max_chars=max_chars, overlap=0)
    segments: list[str] = []
    buffer: list[str] = []
    for row in lines[2:]:
        candidate_rows = [*buffer, row]
        if len(f"{header}\n" + "\n".join(candidate_rows)) <= max_chars:
            buffer = candidate_rows
        else:
            if buffer:
                segments.append(f"{header}\n" + "\n".join(buffer))
            buffer = [row] if len(row) <= row_budget else []
            if not buffer:
                segments.extend(f"{header}\n{fragment}" for fragment in _hard_chunk(row, max_chars=row_budget, overlap=0))
    if buffer:
        segments.append(f"{header}\n" + "\n".join(buffer))
    return segments or [header]


def _trim_blank_lines(lines: list[str]) -> list[str]:
    start, end = 0, len(lines)
    while start < end and not lines[start].strip():
        start += 1
    while end > start and not lines[end - 1].strip():
        end -= 1
    return lines[start:end]


def _non_empty_markdown_parts(lines: list[str]) -> list[str]:
    return [line.rstrip() for line in lines if line.strip()]


def _chunk_text(text: str, *, max_chars: int, overlap: int) -> list[str]:
    if max_chars <= 0:
        return [text]
    if len(text) <= max_chars:
        return [text]
    paragraphs = [paragraph.strip() for paragraph in text.split(_PARAGRAPH_BOUNDARY) if paragraph.strip()]
    if not paragraphs:
        return _hard_chunk(text, max_chars=max_chars, overlap=overlap)
    segments: list[str] = []
    buffer = ""
    for paragraph in paragraphs:
        candidate = f"{buffer}{_PARAGRAPH_BOUNDARY}{paragraph}" if buffer else paragraph
        if len(candidate) <= max_chars:
            buffer = candidate
        else:
            if buffer:
                segments.append(buffer)
            buffer = ""
            if len(paragraph) <= max_chars:
                buffer = paragraph
            else:
                segments.extend(_chunk_by_sentence(paragraph, max_chars=max_chars, overlap=overlap))
    if buffer:
        segments.append(buffer)
    return segments


def _chunk_by_sentence(text: str, *, max_chars: int, overlap: int) -> list[str]:
    sentences = [sentence for sentence in _SENTENCE_BOUNDARY_RE.split(text) if sentence.strip()]
    if not sentences:
        return _hard_chunk(text, max_chars=max_chars, overlap=overlap)
    segments: list[str] = []
    buffer = ""
    for sentence in sentences:
        candidate = f"{buffer}{sentence}" if buffer else sentence
        if len(candidate) <= max_chars:
            buffer = candidate
        else:
            if buffer:
                segments.append(buffer)
            buffer = sentence if len(sentence) <= max_chars else ""
            if not buffer:
                segments.extend(_hard_chunk(sentence, max_chars=max_chars, overlap=overlap))
    if buffer:
        segments.append(buffer)
    return segments


def _hard_chunk(text: str, *, max_chars: int, overlap: int) -> list[str]:
    if max_chars <= 0:
        return [text]
    overlap = min(max(0, overlap), max_chars - 1)
    step = max(1, max_chars - overlap)
    return [text[cursor:cursor + max_chars] for cursor in range(0, len(text), step)]


def _chunk_id(doc_id: str, index: int, text: str) -> str:
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]
    return doc_id + ":chunk-" + str(index + 1).zfill(4) + ":" + digest


def build_rows(
    markdown: str,
    source: Path,
    metadata: dict[str, Any] | None = None,
    *,
    max_chars: int = DEFAULT_INGEST_MAX_CHARS,
    base_id: str = "",
    doc_id: str = "",
    session_id: str = "",
    source_title: str = "",
    source_uri: str = "",
    merchant_id: str = DEFAULT_MERCHANT_ID,
    brand_id: str = DEFAULT_BRAND_ID,
    account_id: str = "",
    shop_id: str = "",
    source_modality: str = "",
    doc_tags: str | list[str] = "",
    entity_hints: str | list[str] = "",
    concept_hints: str | list[str] = "",
    attachments: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    metadata = metadata or {}
    document_id = doc_id or _safe_id(str(metadata.get("filename") or source.stem))
    namespace = base_id or _safe_id(source.stem)
    session = session_id or "doc:" + document_id
    title = source_title or str(metadata.get("filename") or source.stem)
    source_type = str(metadata.get("format") or source.suffix.lstrip(".") or "document")
    media_attachments = [dict(item) for item in attachments or [] if isinstance(item, dict)]
    resolved_source_modality = _source_modality(metadata, source_modality)
    if not source_modality.strip() and media_attachments:
        resolved_source_modality = (
            "text+image_ocr"
            if any(item.get("ocr_text") or item.get("ocrText") for item in media_attachments)
            else "text+image"
        )
    rows = []
    for index, text in enumerate(split_markdown(markdown, max_chars=max_chars)):
        text = text.strip()
        if not text:
            continue
        chunk_id = _chunk_id(document_id, index, text)
        row = {
            "schema": CHUNK_SCHEMA,
            "chunk_id": chunk_id,
            "index": index,
            "answer_text": text,
            "splitter_strategy": "markdown",
            "char_count": len(text),
            "base_id": namespace,
            "doc_id": document_id,
            "session_id": session,
            "run_id": chunk_id,
            "source_title": title,
            "source_type": source_type,
            "source_modality": resolved_source_modality,
            "source_file": str(source.resolve()),
        }
        if str(account_id).strip() or str(shop_id).strip():
            row["account_id"] = _owner_value(account_id or merchant_id)
            row["shop_id"] = _owner_value(shop_id or brand_id)
        else:
            row["merchant_id"] = str(merchant_id).strip()
            row["brand_id"] = str(brand_id).strip()
        for key, value in (
            ("doc_tags", doc_tags),
            ("entity_hints", entity_hints),
            ("concept_hints", concept_hints),
        ):
            hints = _hint_values(value)
            if hints:
                row[key] = hints
        row_attachments = _attachments_for_text(text, media_attachments)
        if row_attachments:
            row["attachments"] = row_attachments
            # Image/video analysis is already rendered in ``answer_text`` when
            # final chunks are generated. Keep ingestion from prepending the
            # same extracted text a second time while preserving attachments
            # as first-class metadata for retrieval.
            row["media_text_already_appended"] = True
        if source_uri:
            row["source_uri"] = source_uri
        rows.append(row)
    return rows


def write_chunks(
    markdown_path: Path,
    output_path: Path,
    metadata: dict[str, Any] | None = None,
    *,
    max_chars: int = DEFAULT_INGEST_MAX_CHARS,
    base_id: str = "",
    doc_id: str = "",
    session_id: str = "",
    source_title: str = "",
    source_uri: str = "",
    merchant_id: str = DEFAULT_MERCHANT_ID,
    brand_id: str = DEFAULT_BRAND_ID,
    account_id: str = "",
    shop_id: str = "",
    source_modality: str = "",
    doc_tags: str | list[str] = "",
    entity_hints: str | list[str] = "",
    concept_hints: str | list[str] = "",
    attachments: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    markdown = markdown_path.read_text(encoding="utf-8")
    source_file = Path(str((metadata or {}).get("source_file") or markdown_path))
    rows = build_rows(
        markdown, source_file, metadata, max_chars=max_chars,
        base_id=base_id, doc_id=doc_id, session_id=session_id, source_title=source_title, source_uri=source_uri,
        merchant_id=merchant_id, brand_id=brand_id, account_id=account_id, shop_id=shop_id,
        source_modality=source_modality, doc_tags=doc_tags, entity_hints=entity_hints, concept_hints=concept_hints,
        attachments=attachments,
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")
    return {"chunks": str(output_path), "count": len(rows), "schema": CHUNK_SCHEMA}


def main() -> int:
    parser = argparse.ArgumentParser(description="split final Markdown into section-aware JSONL chunks")
    parser.add_argument("markdown")
    parser.add_argument("--out", help="defaults to <markdown stem>.chunks.jsonl")
    parser.add_argument("--manifest", help="optional doc-to-md manifest.json for source metadata")
    parser.add_argument("--max-chars", type=int, default=DEFAULT_INGEST_MAX_CHARS)
    parser.add_argument("--base-id", default="")
    parser.add_argument("--doc-id", default="")
    parser.add_argument("--session-id", default="")
    parser.add_argument("--source-title", default="")
    parser.add_argument("--source-uri", default="")
    parser.add_argument("--merchant-id", default=DEFAULT_MERCHANT_ID)
    parser.add_argument("--brand-id", default=DEFAULT_BRAND_ID)
    parser.add_argument("--account-id", default="")
    parser.add_argument("--shop-id", default="")
    parser.add_argument("--source-modality", default="")
    parser.add_argument("--doc-tags", default="", help="comma-separated document tags")
    parser.add_argument("--entity-hints", default="", help="comma-separated entity hints")
    parser.add_argument("--concept-hints", default="", help="comma-separated concept hints")
    parser.add_argument("--attachments-json", help="optional JSON array of media attachment objects")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    markdown_path = Path(args.markdown)
    metadata: dict[str, Any] = {}
    manifest_attachments: list[dict[str, Any]] = []
    if args.manifest:
        try:
            manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
            if isinstance(manifest, dict):
                metadata = dict(manifest.get("metadata") or {})
                manifest_attachments = [
                    item for item in manifest.get("attachments") or [] if isinstance(item, dict)
                ]
        except (OSError, json.JSONDecodeError) as exc:
            print(json.dumps({"error": "cannot read manifest: " + str(exc)}, ensure_ascii=False))
            return 1
    output = Path(args.out) if args.out else markdown_path.with_suffix(".chunks.jsonl")
    attachments = list(manifest_attachments)
    try:
        if args.attachments_json:
            value = json.loads(Path(args.attachments_json).read_text(encoding="utf-8"))
            if not isinstance(value, list):
                raise ValueError("attachments JSON must contain an array")
            attachments = [item for item in value if isinstance(item, dict)]
        result = write_chunks(
            markdown_path, output, metadata, max_chars=args.max_chars,
            base_id=args.base_id, doc_id=args.doc_id, session_id=args.session_id,
            source_title=args.source_title, source_uri=args.source_uri,
            merchant_id=args.merchant_id, brand_id=args.brand_id,
            account_id=args.account_id, shop_id=args.shop_id,
            source_modality=args.source_modality, doc_tags=args.doc_tags,
            entity_hints=args.entity_hints, concept_hints=args.concept_hints,
            attachments=attachments,
        )
    except (OSError, ValueError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False))
        return 1
    print(json.dumps(result, ensure_ascii=False) if args.json else result["chunks"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
