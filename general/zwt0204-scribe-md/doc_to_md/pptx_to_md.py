"""Local, dependency-free PPTX to Markdown extraction with in-flow media."""
from __future__ import annotations

import hashlib
import os
import posixpath
import re
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from doc_to_md.book_to_skill.sanitize import sanitize_extracted_text
from doc_to_md.book_to_skill.utils import estimate_tokens
from doc_to_md.image_ocr import _anchor_lines
from doc_to_md.video import EMBEDDED_VIDEO_EXTS, _kind_of, render_md as render_videos_md, scan_text


NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
}
REL_ID = "{" + NS["r"] + "}id"
REL_EMBED = "{" + NS["r"] + "}embed"
REL_LINK = "{" + NS["r"] + "}link"
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".tif", ".tiff", ".svg", ".emf", ".wmf"}


class PptxError(RuntimeError):
    pass


@dataclass
class PptxDocument:
    source: Path
    slides: list[list[tuple[str, Any]]] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    images: list[dict[str, Any]] = field(default_factory=list)
    videos: list[dict[str, Any]] = field(default_factory=list)


def _package_target(source_part: str, target: str) -> str:
    return posixpath.normpath(posixpath.join(posixpath.dirname(source_part), target)).lstrip("/")


def _rels(archive: zipfile.ZipFile, source_part: str) -> dict[str, dict[str, str]]:
    rels_part = posixpath.join(posixpath.dirname(source_part), "_rels", posixpath.basename(source_part) + ".rels")
    try:
        root = ET.fromstring(archive.read(rels_part))
    except KeyError:
        return {}
    output = {}
    for rel in root.findall("rel:Relationship", NS):
        rel_id = rel.attrib.get("Id")
        target = rel.attrib.get("Target", "")
        if rel_id and target:
            output[rel_id] = dict(rel.attrib)
    return output


def _slide_parts(archive: zipfile.ZipFile) -> list[str]:
    presentation = "ppt/presentation.xml"
    try:
        root = ET.fromstring(archive.read(presentation))
    except KeyError as exc:
        raise PptxError("PPTX is missing ppt/presentation.xml") from exc
    rels = _rels(archive, presentation)
    parts = []
    for slide_id in root.findall(".//p:sldId", NS):
        rel = rels.get(slide_id.attrib.get(REL_ID, ""))
        if rel and rel.get("TargetMode") != "External":
            parts.append(_package_target(presentation, rel["Target"]))
    if not parts:
        raise PptxError("PPTX contains no slides")
    return parts


def _paragraphs(element: ET.Element) -> list[str]:
    lines = []
    for paragraph in element.findall(".//a:p", NS):
        text = "".join(node.text or "" for node in paragraph.findall(".//a:t", NS)).strip()
        if not text:
            continue
        properties = paragraph.find("a:pPr", NS)
        level = int((properties.attrib.get("lvl", "0") if properties is not None else "0") or 0)
        bullet = properties is not None and (
            properties.find("a:buChar", NS) is not None or properties.find("a:buAutoNum", NS) is not None
        )
        lines.append(("  " * level + ("- " if bullet else "") + text).rstrip())
    return lines


def _table_lines(table: ET.Element) -> list[str]:
    rows = []
    for row in table.findall("a:tr", NS):
        cells = []
        for cell in row.findall("a:tc", NS):
            value = " ".join(_paragraphs(cell)).replace("|", "\\|").strip()
            cells.append(value)
        if cells:
            rows.append(cells)
    if not rows:
        return []
    width = max(len(row) for row in rows)
    normalised = [row + [""] * (width - len(row)) for row in rows]
    lines = ["| " + " | ".join(cell or " " for cell in normalised[0]) + " |"]
    lines.append("|" + "|".join("---" for _ in range(width)) + "|")
    lines.extend("| " + " | ".join(row) + " |" for row in normalised[1:])
    return lines


def _save_asset(data: bytes, suffix: str, media_dir: Path) -> str:
    name = hashlib.sha256(data).hexdigest()[:16] + suffix.lower()
    destination = media_dir / name
    if not destination.is_file():
        destination.write_bytes(data)
    return name


def _video_entry(archive: zipfile.ZipFile, rel: dict[str, str], source_part: str, media_dir: Path, index: int) -> dict[str, Any] | None:
    target = rel.get("Target", "")
    if rel.get("TargetMode") == "External" or target.startswith(("http://", "https://")):
        return {"url": target, "kind": _kind_of(target), "embedded": False, "source": source_part, "index": index}
    package_name = _package_target(source_part, target)
    suffix = Path(package_name).suffix.lower()
    if suffix not in EMBEDDED_VIDEO_EXTS or package_name not in archive.namelist():
        return None
    data = archive.read(package_name)
    name = _save_asset(data, suffix, media_dir)
    path = media_dir / name
    return {
        "url": None, "local": "media/" + name, "local_path": str(path.resolve()), "kind": "embedded",
        "embedded": True, "size": len(data), "source": package_name, "index": index,
    }


def _notes_text(archive: zipfile.ZipFile, rels: dict[str, dict[str, str]], source_part: str) -> str:
    for rel in rels.values():
        if not rel.get("Type", "").endswith("/notesSlide") or rel.get("TargetMode") == "External":
            continue
        try:
            root = ET.fromstring(archive.read(_package_target(source_part, rel["Target"])))
        except (KeyError, ET.ParseError):
            return ""
        return "\n".join(_paragraphs(root))
    return ""


def parse_pptx(source: Path, media_dir: Path | None, include_images: bool, include_videos: bool) -> PptxDocument:
    if source.suffix.lower() != ".pptx":
        raise PptxError("local presentation extraction supports .pptx only; use MinerU or convert .ppt first")
    if not source.is_file():
        raise PptxError("PPTX file not found: " + str(source))
    if (include_images or include_videos) and media_dir is None:
        raise PptxError("media_dir is required when media extraction is enabled")
    document = PptxDocument(source=source)
    seen_videos: set[str] = set()
    with zipfile.ZipFile(source) as archive:
        for slide_number, slide_part in enumerate(_slide_parts(archive), start=1):
            try:
                root = ET.fromstring(archive.read(slide_part))
            except (KeyError, ET.ParseError) as exc:
                raise PptxError("cannot read slide " + str(slide_number) + ": " + str(exc)) from exc
            relationships = _rels(archive, slide_part)
            events: list[tuple[str, Any]] = []
            image_index = len(document.images)
            video_index = len(document.videos)
            for shape in root.findall(".//p:spTree/*", NS):
                if shape.tag == "{" + NS["p"] + "}sp":
                    lines = _paragraphs(shape)
                    placeholder = shape.find(".//p:ph", NS)
                    placeholder_type = placeholder.attrib.get("type", "") if placeholder is not None else ""
                    if lines:
                        events.append(("title" if placeholder_type in {"title", "ctrTitle"} else "text", lines))
                    if include_videos:
                        for node in shape.iter():
                            for rel_id in (node.attrib.get(REL_EMBED), node.attrib.get(REL_LINK), node.attrib.get(REL_ID)):
                                rel = relationships.get(rel_id or "")
                                if not rel:
                                    continue
                                video = _video_entry(archive, rel, slide_part, media_dir, video_index)
                                key = str(video.get("url") or video.get("local")) if video else ""
                                if video and key not in seen_videos:
                                    seen_videos.add(key); document.videos.append(video); events.append(("video", video)); video_index += 1
                            if node.tag == "{" + NS["a"] + "}hlinkClick":
                                rel = relationships.get(node.attrib.get(REL_ID, ""))
                                target = rel.get("Target", "") if rel else ""
                                for video in scan_text(target):
                                    if video["url"] not in seen_videos:
                                        video.update({"source": slide_part, "index": video_index})
                                        seen_videos.add(video["url"]); document.videos.append(video); events.append(("video", video)); video_index += 1
                elif shape.tag == "{" + NS["p"] + "}pic" and include_images:
                    blip = shape.find(".//a:blip", NS)
                    rel = relationships.get((blip.attrib.get(REL_EMBED) or blip.attrib.get(REL_LINK)) if blip is not None else "")
                    if rel:
                        target = rel.get("Target", "")
                        if rel.get("TargetMode") == "External" or target.startswith(("http://", "https://")):
                            image = {"index": image_index, "src": target, "origin": "remote", "source": slide_part}
                        else:
                            package_name = _package_target(slide_part, target)
                            suffix = Path(package_name).suffix.lower()
                            if package_name not in archive.namelist() or suffix not in IMAGE_EXTS:
                                continue
                            image = {"index": image_index, "name": _save_asset(archive.read(package_name), suffix, media_dir), "source": package_name}
                        document.images.append(image); events.append(("image", image)); image_index += 1
                elif shape.tag == "{" + NS["p"] + "}graphicFrame":
                    table = shape.find(".//a:tbl", NS)
                    if table is not None:
                        events.append(("table", _table_lines(table)))
            document.slides.append(events)
            document.notes.append(_notes_text(archive, relationships, slide_part))
    return document


def render_pptx(document: PptxDocument, image_marker: Callable[[dict[str, Any]], str] | None = None) -> str:
    lines = ["# " + document.source.stem, ""]
    for slide_number, events in enumerate(document.slides, start=1):
        lines.extend(["## Slide " + str(slide_number), ""])
        for kind, value in events:
            if kind == "title":
                lines.extend("### " + item for item in value)
            elif kind == "text":
                lines.extend(value)
            elif kind == "table":
                lines.extend(value)
            elif kind == "image":
                lines.extend(_anchor_lines(value, value["index"], "media"))
                marker = image_marker(value) if image_marker else ""
                if marker:
                    lines.append(marker)
            elif kind == "video":
                lines.extend(render_videos_md([value]).rstrip().splitlines())
            lines.append("")
        note = document.notes[slide_number - 1].strip()
        if note:
            lines.append("> Speaker notes:")
            lines.extend("> " + item for item in note.splitlines())
            lines.append("")
    text, _ = sanitize_extracted_text("\n".join(lines).rstrip() + "\n")
    return text


def metadata_for(document: PptxDocument, text: str) -> dict[str, Any]:
    return {
        "source_file": str(document.source.resolve()),
        "filename": document.source.name,
        "format": "pptx",
        "extraction_method": "pptx-ooxml",
        "file_size_mb": round(os.path.getsize(document.source) / (1024 * 1024), 2),
        "pages_label": "slides",
        "pages": len(document.slides),
        "slides": len(document.slides),
        "chars": len(text),
        "words": len(text.split()),
        "estimated_tokens": estimate_tokens(text),
    }
