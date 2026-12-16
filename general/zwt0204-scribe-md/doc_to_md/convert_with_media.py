#!/usr/bin/env python3
"""convert_with_media.py - unified document-to-Markdown media orchestrator.

For DOCX, text, tables, images, and video-labelled HYPERLINK fields are
rendered from one OOXML body walk. Other formats retain convert_to_md.py text
extraction and add media as an explicit appendix when a safe in-flow position
is not available.
"""
from __future__ import annotations

import argparse
import contextlib
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from doc_to_md.apply_image_analysis import merge as merge_image_analysis
from doc_to_md.chunk_markdown import write_chunks
from doc_to_md.config import (
    add_config_argument,
    add_llm_arguments,
    add_mineru_arguments,
    add_upload_arguments,
    load_settings,
    peek_config_path,
    settings_from_namespace,
)
from doc_to_md.convert_to_md import _hints, process
from doc_to_md.image_ocr import (
    NS,
    _a,
    _anchor_lines,
    _attach_uploads,
    _load_epub_blocks,
    _load_html_blocks,
    _r,
    _save_image,
    _w,
)
from doc_to_md.llm_client import LlmError, analyze_image_tasks
from doc_to_md.local_video import LocalVideoError, prepare_tasks
from doc_to_md.mineru_tool import MinerUError, extract_local_file
from doc_to_md.pdf_media import PdfMediaError, extract_pdf_images
from doc_to_md.pptx_to_md import PptxError, metadata_for as pptx_metadata_for, parse_pptx, render_pptx
from doc_to_md.video import (
    _HYPERLINK_FIELD_RE,
    _VIDEO_CONTEXT_RE,
    _attach_uploads as _attach_video_uploads,
    download_direct_videos,
    render_md as render_videos_md,
    scan_docx,
    scan_text,
)


class MediaConvertError(RuntimeError):
    pass


def _analysis_marker(image: dict) -> str:
    analysis_id = image.get("analysis_id")
    return "<!-- doc-to-md:image-analysis id=" + str(analysis_id) + " -->" if analysis_id else ""


def _assign_analysis_ids(images: list[dict], enabled: bool) -> None:
    if not enabled:
        return
    candidates = [image for image in sorted(images, key=lambda item: item.get("index", 0)) if not image.get("pdf_warning")]
    for position, image in enumerate(candidates):
        image["analysis_id"] = "image-" + str(position + 1).zfill(4)


def _image_tasks(images: list[dict], media_dir: Path, enabled: bool) -> dict | None:
    if not enabled:
        return None
    tasks = []
    for image in sorted(images, key=lambda item: item.get("index", 0)):
        if image.get("pdf_warning"):
            continue
        marker = _analysis_marker(image)
        if not marker:
            continue
        local_path = ""
        if image.get("name"):
            candidate = media_dir / str(image["name"])
            if candidate.is_file():
                local_path = str(candidate.resolve())
        tasks.append({
            "id": image["analysis_id"],
            "local_path": local_path,
            "media_url": image.get("upload_url") or image.get("src") or "",
            "source": image.get("source") or image.get("origin") or "",
            "index": image.get("index"),
            "marker": marker,
        })
    return {"schema": "doc-to-md.image-analysis.v1", "images": tasks}


def _media_attachment_id(item: dict, *, modality: str, index: int) -> str:
    value = str(item.get("analysis_id") or item.get("name") or "").strip()
    if value:
        return value.rsplit(".", 1)[0]
    return f"{modality}-{index + 1:04d}"


def _media_source_uri(item: dict) -> str:
    return str(
        item.get("upload_url")
        or item.get("url")
        or item.get("src")
        or item.get("local")
        or ("media/" + str(item["name"]) if item.get("name") else "")
    ).strip()


def _media_attachments(images: list[dict], videos: list[dict]) -> list[dict]:
    """Map conversion assets to the document-ingest attachment contract."""
    attachments: list[dict] = []
    for index, image in enumerate(images):
        if image.get("pdf_warning"):
            continue
        source_uri = _media_source_uri(image)
        if not source_uri:
            continue
        attachment: dict[str, Any] = {
            "modality": "image",
            "asset_id": _media_attachment_id(image, modality="image", index=index),
            "source_uri": source_uri,
            "extraction_version": "doc-to-md.image.v1",
        }
        for key in ("summary", "caption", "ocr_text", "ocrText"):
            if image.get(key) not in (None, ""):
                attachment["ocr_text" if key == "ocrText" else key] = image[key]
        attachments.append(attachment)
    for index, video in enumerate(videos):
        source_uri = _media_source_uri(video)
        if not source_uri:
            continue
        attachment = {
            "modality": "video",
            "asset_id": _media_attachment_id(video, modality="video", index=index),
            "source_uri": source_uri,
            "extraction_version": "doc-to-md.video.v1",
        }
        analysis = video.get("analysis")
        if isinstance(analysis, dict):
            if analysis.get("summary"):
                attachment["summary"] = analysis["summary"]
            if analysis.get("transcript"):
                attachment["transcript"] = analysis["transcript"]
        attachments.append(attachment)
    return attachments


def _selected(value: str) -> set[str]:
    selected = {item.strip().lower() for item in value.split(",") if item.strip()}
    if not selected or selected == {"none"}:
        return set()
    invalid = selected - {"images", "videos"}
    if invalid:
        raise MediaConvertError("unsupported --with-media value: " + ", ".join(sorted(invalid)))
    return selected


def _media_args(args: argparse.Namespace, media_dir: Path) -> SimpleNamespace:
    return SimpleNamespace(
        media_dir=str(media_dir),
        upload_media=args.upload_media,
        upload_url=args.upload_url,
        upload_auth=args.upload_auth,
        upload_scene=args.upload_scene,
        upload_field=getattr(args, "upload_field", "upload"),
        upload_retries=args.upload_retries,
    )


def _image_analysis_enabled(mode: str) -> bool:
    return mode in {"agent", "llm"}


def _escape_cell(value: str) -> str:
    return value.replace("\n", " ").replace("\r", " ").replace("|", "\\|").strip()


def _render_table(rows: list[list[str]]) -> list[str]:
    if not rows:
        return []
    width = max(len(row) for row in rows)
    if not width:
        return []
    normalised = [row + [""] * (width - len(row)) for row in rows]
    lines = ["| " + " | ".join(_escape_cell(cell) or " " for cell in normalised[0]) + " |"]
    lines.append("|" + "|".join("---" for _ in range(width)) + "|")
    lines.extend("| " + " | ".join(_escape_cell(cell) for cell in row) + " |" for row in normalised[1:])
    return lines


def _paragraph_events(paragraph: ET.Element) -> list[tuple[str, str]]:
    events: list[tuple[str, str]] = []
    text_parts: list[str] = []

    def flush() -> None:
        text = "".join(text_parts).strip()
        if text:
            events.append(("text", text))
        text_parts.clear()

    for node in paragraph.iter():
        if node.tag == _w("t") and node.text:
            text_parts.append(node.text)
        elif node.tag == _w("tab"):
            text_parts.append("\t")
        elif node.tag == _w("br"):
            text_parts.append("\n")
        elif node.tag == _a("blip"):
            rel_id = node.attrib.get(_r("embed")) or node.attrib.get(_r("link"))
            if rel_id:
                flush()
                events.append(("image", rel_id))
    flush()
    return events


def _video_urls_in_paragraph(paragraph: ET.Element) -> list[str]:
    urls = []
    for field in paragraph.iter(_w("instrText")):
        instruction = "".join(field.itertext()).strip()
        match = _HYPERLINK_FIELD_RE.search(instruction)
        if match and _VIDEO_CONTEXT_RE.search(instruction):
            url = (match.group(1) or match.group(2) or "").strip()
            if url and url not in urls:
                urls.append(url)
    return urls


def _body_blocks(body: ET.Element):
    for child in body:
        if child.tag == _w("p"):
            yield "paragraph", child
        elif child.tag == _w("tbl"):
            yield "table", child
        elif child.tag != _w("sectPr"):
            yield from _body_blocks(child)


def _table_rows(table: ET.Element) -> list[list[str]]:
    rows = []
    for row in table.findall(_w("tr")):
        cells = []
        for cell in row.findall(_w("tc")):
            cells.append("".join(node.text or "" for node in cell.iter(_w("t"))).strip())
        if any(cells):
            rows.append(cells)
    return rows


def _load_docx_parts(source: Path):
    with zipfile.ZipFile(source) as archive:
        document = ET.fromstring(archive.read("word/document.xml"))
        try:
            rels_root = ET.fromstring(archive.read("word/_rels/document.xml.rels"))
        except KeyError:
            rels_root = ET.Element("rels")
        media = {
            name: archive.read(name)
            for name in archive.namelist()
            if name.startswith("word/media/") and not name.endswith("/")
        }
    rels = {relation.attrib.get("Id"): dict(relation.attrib) for relation in rels_root if relation.attrib.get("Id")}
    body = next((child for child in document if child.tag == _w("body")), document)
    return body, rels, media


def _resolve_docx_image(rel_id: str, index: int, rels: dict, media: dict, media_dir: Path, cache: dict) -> dict | None:
    relation = rels.get(rel_id)
    if not relation:
        return None
    target = str(relation.get("Target") or "")
    if relation.get("TargetMode") == "External" or target.startswith(("http://", "https://")):
        return {"index": index, "src": target, "origin": "remote"}
    package_name = target if target.startswith("word/") else "word/" + target.lstrip("/")
    package_name = package_name.replace("\\", "/")
    if package_name not in media:
        return None
    if package_name not in cache:
        cache[package_name] = _save_image(media[package_name], media_dir)
    return {"index": index, "name": cache[package_name], "source": package_name}


def _prepare_videos(source: Path, args: argparse.Namespace, media_dir: Path, enabled: bool) -> list[dict]:
    if not enabled:
        return []
    videos = scan_docx(source, media_dir=media_dir if (args.upload_media or args.video_analysis == "agent") else None)
    if args.download_remote == "direct":
        download_direct_videos(videos, media_dir, args.max_download_mb)
    video_args = _media_args(args, media_dir)
    _attach_video_uploads(videos, video_args)
    if args.video_analysis == "agent":
        try:
            prepare_tasks(videos, media_dir.parent, args.video_frames, args.transcribe, args.whisper_model)
        except LocalVideoError as exc:
            for video in videos:
                if video.get("local_path"):
                    video["local_analysis_error"] = str(exc)
    return videos


def _render_docx(source: Path, args: argparse.Namespace, selected: set[str], media_dir: Path) -> tuple[str, list[dict], list[dict]]:
    body, rels, media = _load_docx_parts(source)
    videos = _prepare_videos(source, args, media_dir, "videos" in selected)
    video_by_url = {video.get("url"): video for video in videos if video.get("url")}
    images: list[dict] = []
    image_cache: dict[str, str] = {}
    blocks = []
    image_index = 0
    for block_type, element in _body_blocks(body):
        if block_type == "paragraph":
            events = []
            for event_type, value in _paragraph_events(element):
                if event_type == "image" and "images" in selected:
                    image = _resolve_docx_image(value, image_index, rels, media, media_dir, image_cache)
                    image_index += 1
                    if image:
                        images.append(image)
                        events.append(("image", image))
                elif event_type == "text":
                    events.append(("text", value))
            blocks.append(("paragraph", events, _video_urls_in_paragraph(element)))
        else:
            blocks.append(("table", _table_rows(element), []))

    image_args = _media_args(args, media_dir)
    _attach_uploads(images, image_args)
    _assign_analysis_ids(images, _image_analysis_enabled(args.image_analysis))
    lines: list[str] = []
    used_video_urls = set()
    for block_type, payload, block_video_urls in blocks:
        if block_type == "table":
            table_lines = _render_table(payload)
            if table_lines:
                lines.extend(table_lines)
                lines.append("")
            continue
        for event_type, value in payload:
            if event_type == "text":
                lines.append(value)
            else:
                lines.extend(_anchor_lines(value, value["index"], "media"))
                marker = _analysis_marker(value)
                if marker:
                    lines.append(marker)
            lines.append("")
        for url in block_video_urls:
            video = video_by_url.get(url)
            if video:
                lines.extend(render_videos_md([video]).splitlines())
                used_video_urls.add(url)
    remaining = [video for video in videos if video.get("url") not in used_video_urls]
    if remaining:
        lines.extend(["## Video References", ""])
        lines.extend(render_videos_md(remaining).splitlines())
    return "\n".join(lines).rstrip() + "\n", images, videos


def _render_pptx(source: Path, args: argparse.Namespace, selected: set[str], media_dir: Path) -> tuple[str, list[dict], list[dict], dict]:
    presentation = parse_pptx(source, media_dir if selected else None, "images" in selected, "videos" in selected)
    images, videos = presentation.images, presentation.videos
    if images:
        image_args = _media_args(args, media_dir)
        _attach_uploads(images, image_args)
        _assign_analysis_ids(images, _image_analysis_enabled(args.image_analysis))
    if videos:
        if args.download_remote == "direct":
            download_direct_videos(videos, media_dir, args.max_download_mb)
        _attach_video_uploads(videos, _media_args(args, media_dir))
        if args.video_analysis == "agent":
            try:
                prepare_tasks(videos, media_dir.parent, args.video_frames, args.transcribe, args.whisper_model)
            except LocalVideoError as exc:
                for video in videos:
                    if video.get("local_path"):
                        video["local_analysis_error"] = str(exc)
    text = render_pptx(presentation, _analysis_marker if _image_analysis_enabled(args.image_analysis) else None)
    return text, images, videos, pptx_metadata_for(presentation, text)


def _append_non_docx_media(source: Path, text: str, args: argparse.Namespace, selected: set[str], media_dir: Path):
    images: list[dict] = []
    videos: list[dict] = []
    ext = source.suffix.lower()
    if "images" in selected and ext in {".html", ".htm"}:
        images, _, _ = _load_html_blocks(source, media_dir)
    elif "images" in selected and ext == ".epub":
        images, _, _ = _load_epub_blocks(source, media_dir)
    elif "images" in selected and ext == ".pdf":
        try:
            images, pdf_warning = extract_pdf_images(source, media_dir, args.pdf_page_images, args.pdf_max_pages, args.pdf_render_dpi)
        except PdfMediaError as exc:
            images, pdf_warning = [], str(exc)
        if pdf_warning:
            images.append({"index": len(images), "src": "", "origin": "pdf-warning", "pdf_warning": pdf_warning})
    if images:
        image_args = _media_args(args, media_dir)
        _attach_uploads(images, image_args)
        _assign_analysis_ids(images, _image_analysis_enabled(args.image_analysis))
        image_lines = []
        for image in sorted(images, key=lambda item: item.get("index", 0)):
            if image.get("pdf_warning"):
                image_lines.append("> PDF media note: " + str(image["pdf_warning"]))
                image_lines.append("")
                continue
            image_lines.extend(_anchor_lines(image, image.get("index", 0), "media"))
            marker = _analysis_marker(image)
            if marker:
                image_lines.append(marker)
            image_lines.append("")
        text = text.rstrip() + "\n\n## Extracted Images\n\n" + "\n".join(image_lines)
    if "videos" in selected:
        videos = scan_text(text)
        if args.download_remote == "direct":
            download_direct_videos(videos, media_dir, args.max_download_mb)
        _attach_video_uploads(videos, _media_args(args, media_dir))
        if args.video_analysis == "agent":
            try:
                prepare_tasks(videos, media_dir.parent, args.video_frames, args.transcribe, args.whisper_model)
            except LocalVideoError as exc:
                for video in videos:
                    if video.get("local_path"):
                        video["local_analysis_error"] = str(exc)
    if videos:
        text = text.rstrip() + "\n\n## Video References\n\n" + render_videos_md(videos)
    return text.rstrip() + "\n", images, videos


def _inject_mineru_image_markers(text: str, images: list[dict]) -> str:
    for image in images:
        analysis_id = image.get("analysis_id")
        name = image.get("name")
        if not analysis_id or not name:
            continue
        marker = _analysis_marker(image)
        local_link = re.escape("media/" + str(name))
        markdown_image = r"!\[[^\]]*\]\(\s*<?" + local_link + r">?(?:\s+[^)]*)?\)"
        html_image = r"<img\b[^>]*?\bsrc\s*=\s*[\"']" + local_link + r"[\"'][^>]*>"
        image_pattern = r"(" + markdown_image + r"|" + html_image + r")"
        caption_pattern = image_pattern + r"([ \t]*\r?\n[ \t]*(?:(?:Figure|Fig\.|Table)\b|[图表])[^\r\n]*)"
        text, replaced = re.subn(caption_pattern, r"\1\2\n" + marker, text, count=1)
        if not replaced:
            text, replaced = re.subn(image_pattern, r"\1\n" + marker, text, count=1)
        if not replaced:
            image.pop("analysis_id", None)
    return text


def _replace_uploaded_image_links(text: str, images: list[dict]) -> str:
    for image in images:
        if image.get("name") and image.get("upload_url"):
            text = text.replace("media/" + str(image["name"]), str(image["upload_url"]))
    return text


def _render_mineru_pdf(source: Path, args: argparse.Namespace, selected: set[str], media_dir: Path) -> tuple[str, list[dict], list[dict], dict]:
    cloud = extract_local_file(
        source,
        model=args.mineru_model,
        language=args.mineru_language,
        is_ocr=args.mineru_ocr,
        progress=sys.stderr,
        media_dir=media_dir,
        settings=getattr(args, "settings", None),
    )
    text = str(cloud["text"]).rstrip() + "\n"
    images = list(cloud.get("media") or [])
    if "images" in selected:
        image_args = _media_args(args, media_dir)
        _attach_uploads(images, image_args)
        _assign_analysis_ids(images, _image_analysis_enabled(args.image_analysis))
        text = _inject_mineru_image_markers(text, images)
        text = _replace_uploaded_image_links(text, images)
    videos = scan_text(text) if "videos" in selected else []
    if videos:
        if args.download_remote == "direct":
            download_direct_videos(videos, media_dir, args.max_download_mb)
        _attach_video_uploads(videos, _media_args(args, media_dir))
        if args.video_analysis == "agent":
            try:
                prepare_tasks(videos, media_dir.parent, args.video_frames, args.transcribe, args.whisper_model)
            except LocalVideoError as exc:
                for video in videos:
                    if video.get("local_path"):
                        video["local_analysis_error"] = str(exc)
        text = text.rstrip() + "\n\n## Video References\n\n" + render_videos_md(videos)
    return text.rstrip() + "\n", images, videos, cloud


def convert(source: Path, args: argparse.Namespace) -> dict[str, Any]:
    if args.upload_media and not str(getattr(args, "upload_url", "") or "").strip():
        raise MediaConvertError("media upload requires DOC_TO_MD_UPLOAD_URL or --upload-url")
    if args.image_analysis == "llm":
        settings = getattr(args, "settings", None) or load_settings()
        if not settings.llm_configured():
            raise MediaConvertError(
                "image analysis LLM is not configured; set DOC_TO_MD_LLM_API_KEY / "
                "DOC_TO_MD_LLM_BASE_URL / DOC_TO_MD_LLM_MODEL or pass --llm-* flags"
            )
        args.settings = settings
    selected = _selected(args.with_media)
    output = Path(args.out)
    output.mkdir(parents=True, exist_ok=True)
    media_dir = output / "media"
    media_dir.mkdir(parents=True, exist_ok=True)
    cloud_error = ""
    cloud_result = None
    local_presentation = False
    extension = source.suffix.lower()
    cloud_presentation = extension in {".ppt", ".pptx"} and args.presentation_engine == "mineru"
    cloud_pdf = extension == ".pdf" and args.layout_fidelity == "high"
    if cloud_pdf or cloud_presentation:
        try:
            text, images, videos, cloud_result = _render_mineru_pdf(source, args, selected, media_dir)
            base = {"metadata": {
                "source_file": str(source), "filename": source.name, "format": extension.lstrip("."),
                "extraction_method": cloud_result["extraction_method"], "model": cloud_result["model"],
                "pages_label": "slides" if cloud_presentation else "pages",
                "pages": max((item.get("page_idx", -1) for item in cloud_result.get("content_items", []) if isinstance(item, dict)), default=-1) + 1,
            }}
            if cloud_presentation:
                base["metadata"]["slides"] = base["metadata"]["pages"]
            placement = "mineru-in-flow"
        except MinerUError as exc:
            cloud_error = str(exc)
            fallback = args.presentation_fallback if cloud_presentation else args.layout_fallback
            if fallback == "error":
                raise MediaConvertError("cloud document conversion failed: " + cloud_error) from exc
            cloud_result = None
    if cloud_result is None:
        if extension == ".pptx" and selected:
            text, images, videos, metadata = _render_pptx(source, args, selected, media_dir)
            base = {"metadata": metadata}
            placement = "in-flow-pptx"
            local_presentation = True
        elif extension == ".ppt" and args.local_engine == "legacy":
            raise MediaConvertError("local presentation extraction supports .pptx only; use --presentation-engine mineru or convert the .ppt file first")
        else:
            with contextlib.redirect_stdout(sys.stderr):
                local_engine = "legacy" if extension == ".docx" and selected else args.local_engine
                base = process(source, args.mode, args.install_missing, args.max_rows, not args.no_header, args.delimiter, args.pdf_engine, local_engine)
    if cloud_result is not None:
        pass
    elif local_presentation:
        pass
    elif source.suffix.lower() == ".docx" and selected:
        text, images, videos = _render_docx(source, args, selected, media_dir)
        placement = "in-flow-docx"
    else:
        text, images, videos = _append_non_docx_media(source, base["full_text"], args, selected, media_dir)
        placement = "appendix" if selected else "none"
    metadata = dict(base["metadata"])
    metadata["media"] = {
        "placement": placement,
        "images": sum(1 for image in images if not image.get("pdf_warning")),
        "uploaded_images": sum(1 for image in images if not image.get("pdf_warning") and image.get("upload_url")),
        "image_upload_errors": sum(1 for image in images if not image.get("pdf_warning") and image.get("upload_error")),
        "videos": len(videos),
        "uploaded_videos": sum(1 for video in videos if video.get("upload_url")),
        "video_upload_errors": sum(1 for video in videos if video.get("upload_error")),
        "downloaded_videos": sum(1 for video in videos if video.get("downloaded")),
        "video_download_errors": sum(1 for video in videos if video.get("download_error")),
    }
    media_attachments = _media_attachments(images, videos)
    if extension == ".pdf":
        metadata["layout_fidelity"] = {
            "requested": args.layout_fidelity,
            "effective": "high" if cloud_result is not None else "local",
            "fallback_error": cloud_error,
        }
    if extension in {".ppt", ".pptx"}:
        metadata["presentation_engine"] = {
            "requested": args.presentation_engine,
            "effective": "mineru" if cloud_result is not None else "local",
            "fallback_error": cloud_error,
        }
    final_path = output / (source.stem + ".md")
    manifest_path = output / "manifest.json"
    image_tasks = _image_tasks(images, media_dir, _image_analysis_enabled(args.image_analysis) and "images" in selected)
    image_tasks_path = output / "image_analysis_tasks.json"
    video_tasks = {"schema": "doc-to-md.video-analysis.v1", "videos": [video["analysis_task"] for video in videos if video.get("analysis_task")]}
    video_tasks_path = output / "video_analysis_tasks.json"
    final_path.write_text(text, encoding="utf-8")
    image_results_path = output / "image_analysis_results.json"
    image_results_file = ""
    if image_tasks is not None:
        image_tasks_path.write_text(json.dumps(image_tasks, ensure_ascii=False, indent=2), encoding="utf-8")
        metadata["media"]["agent_image_tasks"] = len(image_tasks["images"])
    if args.video_analysis == "agent":
        video_tasks_path.write_text(json.dumps(video_tasks, ensure_ascii=False, indent=2), encoding="utf-8")
        metadata["media"]["agent_video_tasks"] = len(video_tasks["videos"])
    manifest_path.write_text(json.dumps({
        "metadata": metadata, "images": images, "videos": videos, "attachments": media_attachments,
        "content_items": (cloud_result or {}).get("content_items", []),
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    if image_tasks is not None and args.image_analysis == "llm":
        settings = getattr(args, "settings", None) or load_settings()
        llm_results = analyze_image_tasks(image_tasks, settings)
        image_results_path.write_text(json.dumps(llm_results, ensure_ascii=False, indent=2), encoding="utf-8")
        image_results_file = str(image_results_path)
        merge_image_analysis(final_path, image_tasks_path, image_results_path, final_path, False, manifest_path)
        text = final_path.read_text(encoding="utf-8")
        metadata["media"]["llm_image_results"] = len(llm_results.get("images") or [])
        try:
            manifest_data = json.loads(manifest_path.read_text(encoding="utf-8"))
            if isinstance(manifest_data.get("attachments"), list):
                media_attachments = [item for item in manifest_data["attachments"] if isinstance(item, dict)]
        except (OSError, json.JSONDecodeError):
            pass
    chunk_result: dict[str, Any] | None = None
    if args.emit_chunks:
        chunk_path = output / (source.stem + ".chunks.jsonl")
        chunk_result = write_chunks(
            final_path, chunk_path, metadata, max_chars=args.chunk_max_chars,
            base_id=args.chunk_base_id,
            doc_id=args.chunk_doc_id, session_id=args.chunk_session_id,
            source_title=args.chunk_source_title, source_uri=args.chunk_source_uri,
            merchant_id=args.chunk_merchant_id, brand_id=args.chunk_brand_id,
            account_id=args.chunk_account_id, shop_id=args.chunk_shop_id,
            source_modality=args.chunk_source_modality, doc_tags=args.chunk_doc_tags,
            entity_hints=args.chunk_entity_hints, concept_hints=args.chunk_concept_hints,
            attachments=media_attachments,
        )
        metadata["chunks"] = {
            **chunk_result,
            "pending_analysis_markers": text.count("<!-- doc-to-md:image-analysis") + text.count("<!-- doc-to-md:video-analysis"),
        }
    manifest_path.write_text(json.dumps({
        "metadata": metadata, "images": images, "videos": videos, "attachments": media_attachments,
        "content_items": (cloud_result or {}).get("content_items", []),
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    return {
        "markdown": str(final_path),
        "manifest": str(manifest_path),
        "image_analysis_tasks": str(image_tasks_path) if image_tasks is not None else "",
        "image_analysis_results": image_results_file,
        "video_analysis_tasks": str(video_tasks_path) if args.video_analysis == "agent" else "",
        "chunks": chunk_result["chunks"] if chunk_result else "",
        "full_text": text,
        "metadata": metadata,
        "hints": _hints(text),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="convert documents into one Markdown file with integrated media")
    add_config_argument(parser)
    settings = load_settings(peek_config_path())
    parser.add_argument("path")
    parser.add_argument("--out", default="scribe-md-output")
    parser.add_argument("--mode", choices=["technical", "text"], default="text")
    parser.add_argument("--pdf-engine", choices=["auto", "inspector", "legacy"], default="auto",
                        help="PDF local backend; auto uses pdf-inspector for eligible native-text PDFs")
    parser.add_argument("--local-engine", choices=["auto", "anydoc", "legacy"], default="auto",
                        help="non-PDF local backend; auto uses firecrawl-anydoc when installed")
    parser.add_argument("--install-missing", choices=["ask", "yes", "no"], default="no")
    parser.add_argument("--with-media", default="images,videos", help="images,videos, or none")
    add_upload_arguments(parser, settings)
    add_llm_arguments(parser, settings)
    add_mineru_arguments(parser, settings, with_extract_flags=True)
    parser.add_argument("--image-analysis", choices=["none", "agent", "llm"], default="agent",
                        help="none keeps image links; agent writes a task file; llm calls a configured vision API")
    parser.add_argument("--video-analysis", choices=["none", "agent"], default="agent", help="emit local-video frame tasks for current-agent analysis")
    parser.add_argument("--video-frames", type=int, default=8, help="maximum sampled frames for each local video")
    parser.add_argument("--transcribe", action="store_true", help="transcribe local video audio with Whisper")
    parser.add_argument("--whisper-model", default=settings.whisper_model)
    parser.add_argument("--download-remote", choices=["none", "direct"], default="none", help="explicitly download direct video URLs for local analysis")
    parser.add_argument("--max-download-mb", type=int, default=500)
    parser.add_argument("--pdf-page-images", choices=["none", "when-no-images", "all"], default="when-no-images", help="PDF page rendering fallback for image/chart analysis")
    parser.add_argument("--pdf-max-pages", type=int, default=20, help="maximum PDF pages to render when fallback is used")
    parser.add_argument("--pdf-render-dpi", type=int, default=144)
    parser.add_argument("--layout-fidelity", choices=["local", "high"], default="local", help="use MinerU layout blocks for high-fidelity PDFs")
    parser.add_argument("--layout-fallback", choices=["local", "error"], default="local", help="behavior if high-fidelity MinerU conversion fails")
    parser.add_argument("--presentation-engine", choices=["local", "mineru"], default="local", help="PPT/PPTX backend; mineru is the opt-in high-fidelity cloud route")
    parser.add_argument("--presentation-fallback", choices=["local", "error"], default="local", help="behavior if MinerU presentation conversion fails")
    parser.add_argument("--max-rows", type=int, default=500)
    parser.add_argument("--no-header", action="store_true")
    parser.add_argument("--delimiter", default=None)
    parser.add_argument("--emit-chunks", action="store_true", help="write section-aware <stem>.chunks.jsonl alongside Markdown")
    parser.add_argument("--chunk-max-chars", type=int, default=2000)
    parser.add_argument("--chunk-base-id", default="")
    parser.add_argument("--chunk-doc-id", default="")
    parser.add_argument("--chunk-session-id", default="")
    parser.add_argument("--chunk-source-title", default="")
    parser.add_argument("--chunk-source-uri", default="")
    parser.add_argument("--chunk-merchant-id", default=os.environ.get("DOC_MERCHANT_ID", "doc_merchant"))
    parser.add_argument("--chunk-brand-id", default=os.environ.get("DOC_BRAND_ID", "doc_brand"))
    parser.add_argument("--chunk-account-id", default="")
    parser.add_argument("--chunk-shop-id", default="")
    parser.add_argument("--chunk-source-modality", default="")
    parser.add_argument("--chunk-doc-tags", default="", help="comma-separated document tags")
    parser.add_argument("--chunk-entity-hints", default="", help="comma-separated entity hints")
    parser.add_argument("--chunk-concept-hints", default="", help="comma-separated concept hints")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    args.settings = settings_from_namespace(args, load_settings(args.config or None))
    args.upload_url = args.settings.upload_url
    args.upload_auth = args.settings.upload_auth
    args.upload_scene = args.settings.upload_scene
    args.upload_field = args.settings.upload_field
    args.whisper_model = args.settings.whisper_model
    try:
        result = convert(Path(args.path), args)
    except (LlmError, MediaConvertError, Exception) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False))
        return 1
    if args.json:
        print(json.dumps(result, ensure_ascii=False))
    else:
        print(result["markdown"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
