#!/usr/bin/env python3
"""Extract PDF raster assets locally with optional page-render fallback."""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any


class PdfMediaError(RuntimeError):
    pass


def _save(data: bytes, media_dir: Path, suffix: str) -> str:
    digest = hashlib.sha256(data).hexdigest()[:16]
    suffix = suffix if suffix.startswith(".") else "." + suffix
    path = media_dir / (digest + suffix.lower())
    if not path.is_file():
        path.write_bytes(data)
    return path.name


def extract_pdf_images(source: Path, media_dir: Path, page_images: str = "when-no-images", maximum_pages: int = 20, dpi: int = 144) -> tuple[list[dict[str, Any]], str]:
    """Return embedded raster images, or rendered pages for vector/scanned fallback."""
    if page_images not in {"none", "when-no-images", "all"}:
        raise PdfMediaError("unsupported page image mode: " + page_images)
    if maximum_pages < 1 or dpi < 72:
        raise PdfMediaError("maximum_pages must be positive and dpi must be at least 72")
    try:
        import fitz
    except ImportError:
        return [], "PyMuPDF is not installed; run: python -m pip install PyMuPDF"
    try:
        document = fitz.open(source)
    except Exception as exc:
        return [], "cannot open PDF: " + str(exc)
    images: list[dict[str, Any]] = []
    seen_xrefs: set[int] = set()
    try:
        for page_number, page in enumerate(document, start=1):
            for image_info in page.get_images(full=True):
                xref = int(image_info[0])
                if xref in seen_xrefs:
                    continue
                seen_xrefs.add(xref)
                try:
                    extracted = document.extract_image(xref)
                    data = extracted.get("image", b"")
                    width, height = int(extracted.get("width", 0)), int(extracted.get("height", 0))
                    if not data or width < 16 or height < 16:
                        continue
                    extension = str(extracted.get("ext") or "png")
                    name = _save(data, media_dir, extension)
                    images.append({"index": len(images), "name": name, "source": "pdf/page-" + str(page_number) + "/xref-" + str(xref), "page": page_number, "width": width, "height": height})
                except Exception:
                    continue
        should_render = page_images == "all" or (page_images == "when-no-images" and not images)
        if should_render:
            matrix = fitz.Matrix(dpi / 72, dpi / 72)
            render_count = min(len(document), maximum_pages)
            for page_number in range(1, render_count + 1):
                page = document[page_number - 1]
                pixmap = page.get_pixmap(matrix=matrix, alpha=False)
                data = pixmap.tobytes("png")
                name = _save(data, media_dir, ".png")
                images.append({"index": len(images), "name": name, "source": "pdf/page-" + str(page_number) + "/render", "page": page_number, "width": pixmap.width, "height": pixmap.height, "origin": "page-render"})
            if len(document) > render_count:
                return images, "page rendering limited to first " + str(render_count) + " of " + str(len(document)) + " pages"
    finally:
        document.close()
    return images, ""
