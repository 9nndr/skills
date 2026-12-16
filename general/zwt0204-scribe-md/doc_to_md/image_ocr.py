#!/usr/bin/env python3
"""image_ocr.py - local image extraction, multi-format (docx/html/epub).

Stdlib-only inside this skill folder. PDF images are NOT supported locally; for PDF
use the cloud backend (mineru_tool.py) which returns content_items. This module
documents that limitation instead of pretending.

--docx X.docx : OOXML drawings -> word/media.
--html X.html : <img src=> resolved relative to the file location.
--epub X.epub : unzip spine HTML, scan <img src=>, pull from zip.
--full        : interleaved text + image anchors by document order.
"""
from __future__ import annotations
import argparse, hashlib, html, html.parser, io, json
import posixpath, re, sys, urllib.parse
import xml.etree.ElementTree as ET, zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterator, Optional, Tuple
from doc_to_md.config import add_config_argument, add_upload_arguments, load_settings, peek_config_path, settings_from_namespace
from doc_to_md.media_upload import MediaUploadError, upload_file

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}
class ImageOcrError(RuntimeError):
    pass


@dataclass
class ImageRef:
    key: str
    inline_index: int
    src: str = ""


def _w(t): return "{" + NS["w"] + "}" + t
def _a(t): return "{" + NS["a"] + "}" + t
def _r(t): return "{" + NS["r"] + "}" + t


def _guess_extension(data: bytes) -> str:
    if data.startswith(b"\x89PNG"): return ".png"
    if data.startswith(b"\xff\xd8"): return ".jpg"
    if data.startswith(b"GIF8"): return ".gif"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP": return ".webp"
    return ".bin"


def _save_image(data: bytes, media_dir: Path) -> str:
    h = hashlib.sha256(data).hexdigest()
    ext = _guess_extension(data)
    name = h[:16] + ext
    path = media_dir / name
    if not path.exists():
        path.write_bytes(data)
    return name


def _walk_docx(document_root):
    body = None
    for child in document_root:
        if child.tag == _w("body"): body = child; break
    if body is None: body = document_root
    seen, idx = set(), 0
    for p_elem in body.iter(_w("p")):
        drawings = list(p_elem.iter(_w("drawing")))
        if drawings:
            for drawing in drawings:
                for blip in drawing.findall(".//" + _a("blip")):
                    rid = blip.attrib.get(_r("embed")) or blip.attrib.get(_r("link"))
                    if rid and rid not in seen:
                        seen.add(rid); yield ("image_ref", ImageRef(rid, idx)); idx += 1
        else:
            texts = [t.text for t in p_elem.iter(_w("t")) if t.text]
            line = "".join(texts).strip()
            if line: yield ("text", line)


def _resolve_docx(refs, rels, media, media_dir):
    images, by_index = [], {}
    for ref in refs:
        rel = rels.get(ref.key)
        if not rel: continue
        target = rel.get("Target", "")
        if not target: continue
        pkg = target if target.startswith("word/") else "word/" + target.lstrip("/")
        pkg = pkg.replace("\\", "/")
        if pkg not in media: continue
        name = _save_image(media[pkg], media_dir)
        entry = {"index": ref.inline_index, "name": name, "source": pkg}
        by_index[ref.inline_index] = entry; images.append(entry)
    return images, by_index


class _ImgExtractor(html.parser.HTMLParser):
    """Yields ('text', s) | ('image_ref', ImageRef(src, idx)) in document order."""
    SKIP = {"script", "style", "head"}

    def __init__(self, base_url, media_map):
        super().__init__()
        self.base_url = base_url
        self.media_map = media_map      # {resolved_src: bytes or remote-url marker}
        self.blocks = []
        self.in_skip = 0
        self.idx = 0
        self.seen = set()

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP: self.in_skip += 1; return
        if tag == "img":
            src = dict(attrs).get("src") or dict(attrs).get("data-src")
            if src:
                resolved = urllib.parse.urljoin(self.base_url, src)
                if resolved not in self.seen:
                    self.seen.add(resolved)
                    self.blocks.append(("image_ref", ImageRef(resolved, self.idx, src=resolved)))
                    self.idx += 1
        if tag in ("p", "br", "h1", "h2", "h3", "h4", "h5", "h6", "li", "div"):
            self.blocks.append(("text", ""))  # paragraph break marker

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.in_skip: self.in_skip -= 1

    def handle_data(self, data):
        if not self.in_skip:
            self.blocks.append(("text", data))


def _walk_html_text(parser_blocks):
    """Collapse parser blocks into clean ('text', s)|('image_ref', r) stream."""
    cur = []
    out = []
    for kind, payload in parser_blocks:
        if kind == "image_ref":
            if cur:
                t = "".join(cur).strip()
                if t: out.append(("text", t))
                cur = []
            out.append(("image_ref", payload))
        else:
            cur.append(payload)
    if cur:
        t = "".join(cur).strip()
        if t: out.append(("text", t))
    return out


def _load_html_blocks(path: Path, media_dir: Path):
    """Parse an HTML file; resolve <img src> relative to the file. For local
    file refs (relative or absolute file paths that exist), read bytes and save.
    Remote http(s) images are NOT downloaded (kept as href-only anchors, no OCR)."""
    raw = path.read_text(encoding="utf-8", errors="replace")
    base_url = "file:" + str(path.absolute())
    media_map = {}

    def resolve_local(src):
        # try relative to this html file, or absolute local path
        cand = (path.parent / src)
        if cand.exists(): return cand
        p = Path(src)
        if p.exists(): return p
        return None

    extractor = _ImgExtractor(base_url, media_map)
    extractor.feed(raw)
    blocks = _walk_html_text(extractor.blocks)

    images, by_index = [], {}
    seen = set()
    for kind, ref in blocks:
        if kind == "image_ref" and ref.inline_index not in seen:
            seen.add(ref.inline_index)
            is_remote = ref.src.startswith(("http://", "https://"))
            entry = {"index": ref.inline_index, "src": ref.src, "name": None, "origin": "remote" if is_remote else "local-file"}
            if not is_remote:
                # ref.src may be urljoined to "file:<abs path>"; strip the scheme properly
                src_path = ref.src
                if src_path.startswith("file:"):
                    src_path = src_path[len("file:"):]
                elif src_path.startswith("file:///"):
                    src_path = src_path[len("file:///"):]
                local = resolve_local(src_path)
                if local and local.is_file():
                    try:
                        name = _save_image(local.read_bytes(), media_dir)
                        entry["name"] = name
                        entry["origin"] = "local-file"
                    except Exception:
                        pass
            by_index[ref.inline_index] = entry
            images.append(entry)
    return images, by_index, blocks


def _find_opf_path(zf):
    try:
        c = zf.read("META-INF/container.xml").decode("utf-8", errors="replace")
        m = re.search(r'full-path=["\']([^"\']+\.opf)["\']', c)
        if m: return m.group(1)
    except Exception:
        pass
    opfs = [n for n in zf.namelist() if n.endswith(".opf")]
    return opfs[0] if opfs else None


def _load_epub_blocks(path: Path, media_dir: Path):
    """Walk spine HTML files in order; extract <img src>; pull local zip images."""
    images, by_index = [], {}
    all_blocks = []
    seen = set()
    idx = 0
    with zipfile.ZipFile(path) as zf:
        opf_path = _find_opf_path(zf)
        opf_dir = posixpath.dirname(opf_path) if opf_path else ""
        html_files = []
        names = zf.namelist()
        # crude spine: all xhtml/html in manifest order not deduped
        for n in names:
            if n.lower().endswith((".html", ".xhtml")):
                html_files.append(n)
        for html_n in html_files:
            raw = zf.read(html_n).decode("utf-8", errors="replace")
            base_url = "urn:zip:" + html_n
            ext = _ImgExtractor(base_url, {})
            ext.feed(raw)
            file_blocks = _walk_html_text(ext.blocks)
            for kind, ref in file_blocks:
                if kind == "image_ref":
                    if ref.inline_index is None: continue
                    # renumber across the whole epub
                    if ref.src not in seen:
                        seen.add(ref.src)
                        new_index = idx; idx += 1
                        entry = {"index": new_index, "src": ref.src, "name": None}
                        # resolve image bytes inside the zip
                        rel = urllib.parse.urljoin(opf_dir + "/", ref.src) if opf_dir else ref.src
                        rel = posixpath.normpath(rel)
                        try:
                            data = zf.read(rel)
                            entry["name"] = _save_image(data, media_dir)
                            entry["source"] = rel
                        except KeyError:
                            entry["name"] = None  # remote or missing
                        by_index[new_index] = entry
                        images.append(entry)
                        all_blocks.append(("image_ref", ImageRef(ref.src, new_index, src=ref.src)))
                else:
                    all_blocks.append((kind, ref))
    return images, by_index, all_blocks


def render_images_md(images, image_base="media"):
    lines = []
    for idx, im in enumerate(sorted(images, key=lambda x: x["index"])):
        lines.extend(_anchor_lines(im, im["index"] if im.get("index") is not None else idx, image_base))
        lines.append("")
    return "\n".join(lines)


def _anchor_lines(im, index, image_base):
    if im.get("upload_url"):
        out = ["![image-" + str(index) + "](" + im["upload_url"] + ")"]
    elif im.get("name"):
        out = ["![image-" + str(index) + "](" + image_base + "/" + im["name"] + ")"]
    elif im.get("src"):
        out = ["![image-" + str(index) + "](" + im["src"] + ")"]
    else:
        out = ["![image-" + str(index) + "](unknown)"]
    note = im.get("origin", "")
    if note == "remote":
        out.append("> remote image, bytes not downloaded; OCR skipped")
    if im.get("upload_error"):
        out.append("> <!-- media upload error: " + im["upload_error"] + " -->")
    return out


def render_full_md(images, blocks, by_index, image_base="media"):
    lines = []
    for kind, payload in blocks:
        if kind == "text":
            t = str(payload).strip()
            if t:
                lines.append(t); lines.append("")
        else:
            im = by_index.get(payload.inline_index)
            if not im: continue
            lines.extend(_anchor_lines(im, payload.inline_index, image_base))
            lines.append("")
    return "\n".join(lines)


def _attach_uploads(images, args):
    if not args.upload_media:
        return
    uploaded = {}
    for im in images:
        if not im.get("name"):
            continue
        if im["name"] in uploaded:
            im.update(uploaded[im["name"]])
            continue
        try:
            result = {"upload_url": upload_file(
                Path(args.media_dir) / im["name"],
                upload_url=args.upload_url,
                upload_auth=args.upload_auth,
                upload_scene=args.upload_scene,
                upload_field=getattr(args, "upload_field", None),
                retries=args.upload_retries,
            ), "upload_error": ""}
        except MediaUploadError as exc:
            result = {"upload_error": str(exc)}
        uploaded[im["name"]] = result
        im.update(result)


def main() -> int:
    ap = argparse.ArgumentParser(description="DOCX/HTML/EPUB local image extraction")
    add_config_argument(ap)
    settings = load_settings(peek_config_path())
    ap.add_argument("--docx"); ap.add_argument("--html"); ap.add_argument("--epub")
    ap.add_argument("--out-dir", default=".")
    add_upload_arguments(ap, settings)
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--image-base", default="media")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    resolved = settings_from_namespace(args, load_settings(args.config or None))
    args.upload_url = resolved.upload_url
    args.upload_auth = resolved.upload_auth
    args.upload_scene = resolved.upload_scene
    args.upload_field = resolved.upload_field
    if args.upload_media and not args.upload_url:
        print("media upload requires DOC_TO_MD_UPLOAD_URL or --upload-url"); return 2
    if not (args.docx or args.html or args.epub):
        print("one of --docx/--html/--epub is required"); return 2

    out = Path(args.out_dir); out.mkdir(parents=True, exist_ok=True)
    media_dir = out / "media"; media_dir.mkdir(parents=True, exist_ok=True)
    args.media_dir = str(media_dir)

    kind = "docx" if args.docx else ("html" if args.html else "epub")
    src = Path(args.docx or args.html or args.epub)

    if kind == "docx":
        with zipfile.ZipFile(src) as z:
            doc_bytes = z.read("word/document.xml")
            rels_bytes = z.read("word/_rels/document.xml.rels")
            media = {n: z.read(n) for n in z.namelist() if n.startswith("word/media/") and not n.endswith("/")}
        root = ET.fromstring(doc_bytes)
        rels_root = ET.fromstring(rels_bytes)
        rels = {rel.attrib.get("Id"): dict(rel.attrib) for rel in rels_root if rel.attrib.get("Id")}
        blocks = list(_walk_docx(root))
        refs = [r for k, r in blocks if k == "image_ref"]
        images, by_index = _resolve_docx(refs, rels, media, media_dir)
    elif kind == "html":
        images, by_index, blocks = _load_html_blocks(src, media_dir)
    else:
        images, by_index, blocks = _load_epub_blocks(src, media_dir)

    _attach_uploads(images, args)
    manifest = out / "manifest.json"
    manifest.write_text(json.dumps({"kind": kind, "images": images}, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.full:
        md = render_full_md(images, blocks, by_index, args.image_base)
    else:
        md = render_images_md(images, args.image_base)
    md_path = out / (src.stem + ".md")
    md_path.write_text(md, encoding="utf-8")
    if args.json:
        print(json.dumps({
            "md": str(md_path), "manifest": str(manifest), "images": len(images),
            "uploaded": sum(1 for im in images if im.get("upload_url")),
            "upload_errors": sum(1 for im in images if im.get("upload_error")),
        }, ensure_ascii=False))
    else:
        print("images=" + str(len(images)) + " -> " + str(md_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
