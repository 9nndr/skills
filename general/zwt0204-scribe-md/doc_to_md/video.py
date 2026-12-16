#!/usr/bin/env python3
"""video.py - identify local video references and prepare current-agent tasks.

Single-file, stdlib-only. Two jobs:

1. SCAN: from already-extracted text (or directly from a .docx), find video
   references and write them into Markdown as anchors so the addresses stay in
   the body. Sources:
     - URL text inside the extracted full_text / markdown (YouTube, youtu.be,
       Bilibili, Vimeo, and direct .mp4/.webm/.mov/.mkv links).
     - embedded media inside .docx: word/media/*.{mp4,webm,...} and video
       relationships in word/_rels/document.xml.rels (external Target).

Usage:
  python scripts/video.py --text-json <full.json> --out-dir out
  python scripts/video.py --docx x.docx --out-dir out
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import sys
import urllib.request
import urllib.error
import urllib.parse
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any, List, Tuple
from doc_to_md.config import add_config_argument, add_upload_arguments, load_settings, peek_config_path, settings_from_namespace
from doc_to_md.media_upload import MediaUploadError, upload_file
from doc_to_md.local_video import LocalVideoError, prepare_tasks

VIDEO_REL_TYPE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/video"
EMBEDDED_VIDEO_EXTS = (".mp4", ".webm", ".mov", ".mkv", ".avi", ".m4v", ".ogv")
WORD_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
_HYPERLINK_FIELD_RE = re.compile(r'\bHYPERLINK\s+(?:"([^"]+)"|(\S+))', re.IGNORECASE)
_VIDEO_CONTEXT_RE = re.compile(r"\bvideo\b|视频|影片|课程", re.IGNORECASE)

# ordered: the most specific patterns first; captures the whole URL.
_URL_PATTERNS = [
    re.compile(r"https?://(?:www\.)?youtube\.com/watch\?v=[\w\-&=]+", re.IGNORECASE),
    re.compile(r"https?://youtu\.be/[\w\-]+", re.IGNORECASE),
    re.compile(r"https?://(?:www\.)?bilibili\.com/video/[\w\-/?=&]+", re.IGNORECASE),
    re.compile(r"https?://(?:www\.)?vimeo\.com/[\w\-/]+", re.IGNORECASE),
    re.compile(r"https?://[^\s<>()\[\]{}'\"]+\.(?:mp4|webm|mov|mkv|avi|m4v|ogv)(?:[^\s<>()\[\]{}'\"]*)", re.IGNORECASE),
]


class VideoError(RuntimeError):
    pass


def scan_text(text: str) -> List[dict]:
    found, seen = [], set()
    for pat in _URL_PATTERNS:
        for m in pat.finditer(text):
            url = m.group(0).rstrip(".,;)").strip()
            if url and url not in seen:
                seen.add(url)
                found.append({"url": url, "kind": _kind_of(url), "embedded": False})
    return found


def _kind_of(url: str) -> str:
    u = url.lower()
    if "youtube.com" in u or "youtu.be" in u: return "youtube"
    if "bilibili.com" in u: return "bilibili"
    if "vimeo.com" in u: return "vimeo"
    return "direct"


def _word_tag(local_name: str) -> str:
    return "{" + WORD_NS + "}" + local_name


def _field_video_links(zf: zipfile.ZipFile) -> List[dict]:
    """Find video-labelled HYPERLINK fields Word stores outside relationships."""
    try:
        root = ET.fromstring(zf.read("word/document.xml"))
    except KeyError:
        return []
    found, seen = [], set()
    for field in root.iter(_word_tag("instrText")):
        instruction = "".join(field.itertext()).strip()
        match = _HYPERLINK_FIELD_RE.search(instruction)
        if not match or not _VIDEO_CONTEXT_RE.search(instruction):
            continue
        url = (match.group(1) or match.group(2) or "").strip()
        if url and url not in seen:
            seen.add(url)
            found.append({
                "url": url,
                "kind": "document-video-link",
                "embedded": False,
                "source": "word/document.xml HYPERLINK field",
            })
    return found


def scan_docx(source: Path, media_dir: Path | None = None) -> List[dict]:
    found = []
    with zipfile.ZipFile(source) as z:
        names = z.namelist()
        # embedded media files
        for n in names:
            low = n.lower()
            if low.startswith("word/media/") and low.endswith(EMBEDDED_VIDEO_EXTS):
                data = z.read(n)
                rel = "media/" + Path(n).name
                local_path = None
                if media_dir is not None:
                    digest = hashlib.sha256(data).hexdigest()[:16]
                    name = digest + Path(n).suffix.lower()
                    local_file = media_dir / name
                    if not local_file.exists():
                        local_file.write_bytes(data)
                    rel = "media/" + name
                    local_path = str(local_file)
                found.append({"url": None, "local": rel, "kind": "embedded", "embedded": True,
                              "size": len(data), "source": n, "local_path": local_path})
        # external video relationships
        try:
            rels_root = ET.fromstring(z.read("word/_rels/document.xml.rels"))
        except KeyError:
            rels_root = None
        if rels_root is not None:
            seen = set()
            for rel in rels_root:
                t = rel.attrib.get("Type", "")
                if t.endswith("/video") or t == VIDEO_REL_TYPE:
                    target = rel.attrib.get("Target", "")
                    rid = rel.attrib.get("Id", "")
                    key = (target, rid)
                    if target and key not in seen:
                        seen.add(key)
                        found.append({"url": target, "rel_id": rid, "kind": _kind_of(target) if target.startswith("http") else "linked-file", "embedded": False})
        # Word fields can hold a generic web hyperlink (for example, a Yuque
        # video card) rather than a relationship with the /video type.
        existing_urls = {item.get("url") for item in found if item.get("url")}
        for item in _field_video_links(z):
            if item["url"] not in existing_urls:
                existing_urls.add(item["url"])
                found.append(item)
    return found


def scan_local_file(source: Path) -> List[dict]:
    if not source.is_file():
        raise VideoError("video file not found: " + str(source))
    if source.suffix.lower() not in EMBEDDED_VIDEO_EXTS:
        raise VideoError("unsupported local video type: " + source.suffix)
    return [{
        "url": None,
        "local": source.resolve().as_uri(),
        "local_path": str(source),
        "kind": "local-file",
        "embedded": True,
        "size": source.stat().st_size,
        "source": str(source),
    }]


def _attach_uploads(videos: List[dict], args) -> None:
    if not args.upload_media:
        return
    for video in videos:
        local_path = video.get("local_path")
        if not local_path:
            continue
        try:
            video["upload_url"] = upload_file(
                Path(local_path),
                upload_url=args.upload_url,
                upload_auth=args.upload_auth,
                upload_scene=args.upload_scene,
                upload_field=getattr(args, "upload_field", None),
                retries=args.upload_retries,
            )
            video["upload_error"] = ""
        except MediaUploadError as exc:
            video["upload_error"] = str(exc)


def download_direct_videos(videos: List[dict], media_dir: Path, maximum_mb: int = 500) -> None:
    """Download explicit direct-video URLs only; never fetch arbitrary web pages."""
    if maximum_mb < 1:
        raise VideoError("maximum download size must be at least 1 MB")
    limit = maximum_mb * 1024 * 1024
    media_dir.mkdir(parents=True, exist_ok=True)
    for video in videos:
        url = str(video.get("url") or "")
        if video.get("local_path") or _kind_of(url) != "direct":
            continue
        parsed = urllib.parse.urlparse(url)
        suffix = Path(parsed.path).suffix.lower()
        if suffix not in EMBEDDED_VIDEO_EXTS:
            continue
        digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:16]
        destination = media_dir / (digest + suffix)
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "doc-to-md/video-download"})
            with urllib.request.urlopen(request, timeout=60) as response:
                length = int(response.headers.get("Content-Length") or 0)
                if length and length > limit:
                    raise VideoError("remote video exceeds " + str(maximum_mb) + " MB")
                written = 0
                with destination.open("wb") as stream:
                    while True:
                        chunk = response.read(1024 * 1024)
                        if not chunk:
                            break
                        written += len(chunk)
                        if written > limit:
                            raise VideoError("remote video exceeds " + str(maximum_mb) + " MB")
                        stream.write(chunk)
            if not destination.is_file() or destination.stat().st_size == 0:
                raise VideoError("remote video download was empty")
            video.update({
                "local_path": str(destination.resolve()),
                "local": "media/" + destination.name,
                "downloaded": True,
                "size": destination.stat().st_size,
            })
        except (VideoError, urllib.error.URLError, OSError) as exc:
            video["download_error"] = str(exc)


def render_md(videos):
    lines = []
    for i, v in enumerate(videos):
        if v.get("embedded") or v.get("local_path"):
            label = "embedded" if v.get("embedded") else "downloaded"
            lines.append("[video:{i} ({label})]({src})".format(i=i, label=label, src=v.get("upload_url") or v.get("local", "")))
            if v.get("size") is not None:
                lines.append("> {label} video, {n} bytes, source: {s}".format(label=label, n=v["size"], s=v.get("source") or v.get("url", "")))
        else:
            url = v.get("url", "")
            lines.append("[video:{i} {kind}]({url})".format(i=i, kind=v.get("kind", "link"), url=url))
        if v.get("analysis"):
            a = v["analysis"]
            if isinstance(a, dict):
                if a.get("title"): lines.append("> Title: " + str(a["title"]))
                if a.get("summary"): lines.append("> Summary: " + str(a["summary"]))
                if a.get("frames_text"): lines.append("> Frames: " + str(a["frames_text"]))
                if a.get("error"): lines.append("> <!-- analyze error: " + str(a["error"]) + " -->")
            elif isinstance(a, str):
                lines.append("> " + a)
        if v.get("upload_error"):
            lines.append("> <!-- media upload error: " + str(v["upload_error"]) + " -->")
        if v.get("download_error"):
            lines.append("> <!-- video download error: " + str(v["download_error"]) + " -->")
        if v.get("analysis_id"):
            lines.append("<!-- doc-to-md:video-analysis id=" + str(v["analysis_id"]) + " -->")
        lines.append("")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="scan video references and prepare local current-agent tasks")
    add_config_argument(ap)
    settings = load_settings(peek_config_path())
    ap.add_argument("--text-json", help="path to convert_to_md/mineru_tool output JSON (scans full_text)")
    ap.add_argument("--docx", help="path to a .docx (scans embedded + linked video)")
    ap.add_argument("--file", help="path to a local video file for upload/Markdown conversion")
    ap.add_argument("--out-dir", default=".", help="output directory")
    add_upload_arguments(ap, settings)
    ap.add_argument("--local-analysis", choices=["none", "agent"], default="agent", help="extract local-video frames for current-agent analysis")
    ap.add_argument("--video-frames", type=int, default=8, help="maximum sampled frames for each local video")
    ap.add_argument("--transcribe", action="store_true", help="transcribe local video audio with Whisper")
    ap.add_argument("--whisper-model", default=settings.whisper_model)
    ap.add_argument("--download-remote", choices=["none", "direct"], default="none", help="explicitly download direct .mp4/.webm/etc. URLs for local analysis")
    ap.add_argument("--max-download-mb", type=int, default=500)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    resolved = settings_from_namespace(args, load_settings(args.config or None))
    args.upload_url = resolved.upload_url
    args.upload_auth = resolved.upload_auth
    args.upload_scene = resolved.upload_scene
    args.upload_field = resolved.upload_field
    args.whisper_model = resolved.whisper_model
    if args.upload_media and not args.upload_url:
        print("media upload requires DOC_TO_MD_UPLOAD_URL or --upload-url")
        return 2

    out = Path(args.out_dir); out.mkdir(parents=True, exist_ok=True)
    media_dir = out / "media"
    if (args.upload_media or args.local_analysis == "agent") and (args.docx or args.file):
        media_dir.mkdir(parents=True, exist_ok=True)
    videos = []
    if args.docx:
        videos = scan_docx(Path(args.docx), media_dir=media_dir if (args.upload_media or args.local_analysis == "agent") else None)
    if args.file:
        videos = scan_local_file(Path(args.file))
    if args.text_json:
        data = json.loads(Path(args.text_json).read_text(encoding="utf-8"))
        text = data.get("full_text", "") if isinstance(data, dict) else str(data)
        videos = scan_text(text)  # text scan supersedes docx when both given
    if not videos:
        print(json.dumps({"videos": 0}) if args.json else "videos=0")
        return 0

    if args.download_remote == "direct":
        download_direct_videos(videos, media_dir, args.max_download_mb)

    _attach_uploads(videos, args)

    local_tasks = None
    if args.local_analysis == "agent":
        try:
            local_tasks = prepare_tasks(videos, out, args.video_frames, args.transcribe, args.whisper_model)
        except LocalVideoError as exc:
            for video in videos:
                if video.get("local_path"):
                    video["local_analysis_error"] = str(exc)

    manifest = out / "video_manifest.json"
    manifest.write_text(json.dumps({"videos": videos}, ensure_ascii=False, indent=2), encoding="utf-8")
    local_tasks_path = out / "video_analysis_tasks.json"
    if local_tasks is not None:
        local_tasks_path.write_text(json.dumps(local_tasks, ensure_ascii=False, indent=2), encoding="utf-8")
    md = render_md(videos)
    (out / "videos.md").write_text(md, encoding="utf-8")

    if args.json:
        print(json.dumps({
            "videos_md": str(out / "videos.md"), "manifest": str(manifest), "videos": len(videos),
            "uploaded": sum(1 for video in videos if video.get("upload_url")),
            "upload_errors": sum(1 for video in videos if video.get("upload_error")),
            "downloaded": sum(1 for video in videos if video.get("downloaded")),
            "download_errors": sum(1 for video in videos if video.get("download_error")),
            "video_analysis_tasks": str(local_tasks_path) if local_tasks is not None else "",
        }, ensure_ascii=False))
    else:
        print("videos=" + str(len(videos)) + " -> " + str(out / "videos.md"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
