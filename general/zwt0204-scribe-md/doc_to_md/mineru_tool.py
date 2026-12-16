"""MinerU cloud extraction client (optional, opt-in only).

Local file flow (no public URL needed):
  1. POST /api/v4/file-urls/batch  with files:[{"name": <basename>}]
       -> { "data": { "batch_id": "...", "file_urls": ["<presigned PUT url>"] } }
  2. PUT raw file bytes to the presigned URL (no auth header on the PUT).
  3. Poll GET /api/v4/extract-results/batch/{batch_id}
       -> data.tasks[*] with state done/failed; on done read full_zip_url.
  4. Download full_zip_url, unzip, read full.md -> return markdown text.

Security:
  - Network is used ONLY when the caller explicitly requests the cloud path.
  - The API token is read from MINERU_API_KEY, a config file, or --mineru-api-key.
    It is never logged, written to disk, or embedded in code/docs.
  - The API origin defaults to https://mineru.net and can be overridden with
    MINERU_BASE_URL / --mineru-base-url.
  - No telemetry, no credential echo.

Reference: https://mineru.net/apiManage/docs (precise-parse API v4).
Limits documented by the service: file <= 200MB, <= 200 pages.
"""
from __future__ import annotations

import io
import hashlib
import http.client
import json
import posixpath
import re
import sys
import time
import urllib.request
import urllib.error
import urllib.parse
import zipfile
from pathlib import Path
from typing import Any

from doc_to_md.config import Settings, add_config_argument, add_mineru_arguments, load_settings, peek_config_path, settings_from_namespace

DEFAULT_MODEL = "vlm"          # recommended by the docs
DEFAULT_LANGUAGE = "ch"
DEFAULT_POLL_INTERVAL = 5      # seconds
DEFAULT_POLL_TIMEOUT = 600     # seconds (10 min) per file
DEFAULT_CONNECT_TIMEOUT = 30


class MinerUError(RuntimeError):
    pass


def _require_settings(settings: Settings | None = None) -> Settings:
    resolved = settings or load_settings()
    if not resolved.mineru_configured():
        raise MinerUError(
            "MINERU_API_KEY is not set. Create a token at "
            "https://mineru.net/apiManage/docs and export it as MINERU_API_KEY, "
            "or pass --mineru-api-key / a config file."
        )
    return resolved


def _token(settings: Settings | None = None) -> str:
    return _require_settings(settings).mineru_api_key.strip()


def _base_url(settings: Settings | None = None) -> str:
    return _require_settings(settings).mineru_base_url.rstrip("/")


def _http(
    method: str,
    url: str,
    *,
    headers: dict[str, str] | None = None,
    body: bytes | None = None,
    timeout: int = DEFAULT_CONNECT_TIMEOUT,
) -> bytes:
    req = urllib.request.Request(url=url, data=body, method=method)
    req.add_header("User-Agent", "doc-to-md")
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="replace")[:500]
        raise MinerUError(f"HTTP {e.code} {e.reason} for {method} {url}: {detail}") from e
    except urllib.error.URLError as e:
        raise MinerUError(f"network error for {method} {url}: {e.reason}") from e


def _post_json(path: str, payload: dict[str, Any], settings: Settings | None = None) -> dict[str, Any]:
    resolved = _require_settings(settings)
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    body = _http(
        "POST",
        _base_url(resolved) + path,
        headers={
            "Authorization": f"Bearer {_token(resolved)}",
            "Content-Type": "application/json",
        },
        body=data,
    )
    return _decode(body)


def _get_json(path: str, settings: Settings | None = None) -> dict[str, Any]:
    resolved = _require_settings(settings)
    body = _http(
        "GET",
        _base_url(resolved) + path,
        headers={"Authorization": f"Bearer {_token(resolved)}"},
    )
    return _decode(body)


def _decode(body: bytes) -> dict[str, Any]:
    try:
        return json.loads(body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError) as e:
        raise MinerUError(f"unparseable response: {e}; head={body[:200]!r}") from e


def _put_file(signed_url: str, path: Path) -> None:
    raw = path.read_bytes()
    parts = urllib.parse.urlsplit(signed_url)
    connection_cls = http.client.HTTPSConnection if parts.scheme == "https" else http.client.HTTPConnection
    target = parts.path + ("?" + parts.query if parts.query else "")
    connection = connection_cls(parts.hostname, parts.port, timeout=120)
    try:
        # Do not send Content-Type: MinerU's pre-signed OSS URL signs an empty
        # content-type, while urllib.request injects one for byte request bodies.
        connection.request("PUT", target, body=raw, headers={"Content-Length": str(len(raw))})
        response = connection.getresponse()
        body = response.read()
        if not 200 <= response.status < 300:
            detail = body.decode("utf-8", "replace")[:500]
            raise MinerUError("upload HTTP " + str(response.status) + " " + response.reason + ": " + detail)
    except OSError as exc:
        raise MinerUError("upload network error: " + str(exc)) from exc
    finally:
        connection.close()


_FIELD_ALIASES = {
    "img_caption": "image_caption",
    "img_footnote": "image_footnote",
}


def _normalize_content_items(content_list):
    """Normalize MinerU 1.x -> 2.0 field names and keep only the fields the
    doc-to-md skill uses for reorganization context. Mirrors parser.py behavior."""
    if not isinstance(content_list, list):
        return []
    items = []
    for raw in content_list:
        if not isinstance(raw, dict):
            continue
        item = dict(raw)
        for old, new in _FIELD_ALIASES.items():
            if old in item and new not in item:
                item[new] = item[old]
        keep = {}
        for k in ("type", "page_idx", "text", "text_level",
                  "image_caption", "table_caption",
                  "img_path", "table_body", "image_path"):
            if k in item:
                keep[k] = item[k]
        items.append(keep)
    return items


def _extract_media(zf: zipfile.ZipFile, markdown_name: str, markdown: str, media_dir: Path | None) -> tuple[str, list[dict[str, Any]]]:
    if media_dir is None:
        return markdown, []
    media_dir.mkdir(parents=True, exist_ok=True)
    image_suffixes = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tif", ".tiff"}
    markdown_dir = posixpath.dirname(markdown_name)
    media = []
    for name in zf.namelist():
        if name.endswith("/") or Path(name).suffix.lower() not in image_suffixes:
            continue
        data = zf.read(name)
        if not data:
            continue
        suffix = Path(name).suffix.lower()
        filename = hashlib.sha256(data).hexdigest()[:16] + suffix
        output = media_dir / filename
        if not output.is_file():
            output.write_bytes(data)
        relative = posixpath.relpath(name, markdown_dir) if markdown_dir else name
        local_link = "media/" + filename
        references = {relative, "./" + relative}
        references.update(urllib.parse.quote(reference, safe="/") for reference in tuple(references))
        references.update(urllib.parse.unquote(reference) for reference in tuple(references))
        for reference in references:
            escaped = re.escape(reference)
            markdown = re.sub(
                r"(\]\(\s*<?)" + escaped + r"(>?)(?=\s|\))",
                lambda match: match.group(1) + local_link + match.group(2),
                markdown,
            )
            markdown = re.sub(
                r"(<img\b[^>]*?\bsrc\s*=\s*[\"'])" + escaped + r"([\"'])",
                lambda match: match.group(1) + local_link + match.group(2),
                markdown,
                flags=re.IGNORECASE,
            )
        media.append({"name": filename, "source": "mineru/" + name, "original_link": relative})
    return markdown, media


def _parse_zip(zip_bytes: bytes, media_dir: Path | None = None):
    """Return (markdown_text, content_items, media). content_items is a list of
    normalized dicts (type/page_idx/text_level/text/captions) from MinerU's
    *_content_list.json when present, useful for structured reorganization."""
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        names = zf.namelist()
        md_text = None
        markdown_name = ""
        for n in names:
            if n.endswith("full.md"):
                md_text = zf.read(n).decode("utf-8", errors="replace")
                markdown_name = n
                break
        if md_text is None:
            md = [n for n in names if n.endswith(".md")]
            if not md:
                raise MinerUError("result zip contained no .md file")
            md.sort(key=lambda n: -zf.getinfo(n).file_size)
            markdown_name = md[0]
            md_text = zf.read(markdown_name).decode("utf-8", errors="replace")

        content_items = []
        cl_name = None
        cands = [n for n in names if n.endswith("_content_list.json")]
        if cands:
            cands.sort(key=lambda n: -zf.getinfo(n).file_size)
            cl_name = cands[0]
        if cl_name:
            try:
                content_items = _normalize_content_items(json.loads(zf.read(cl_name).decode("utf-8", errors="replace")))
            except Exception as e:  # never let optional structured payload fail the run
                import sys as _sys
                print(f"  [warn] content_list parse failed: {e}", file=_sys.stderr)
        md_text, media = _extract_media(zf, markdown_name, md_text, media_dir)
        return md_text, content_items, media


def extract_local_file(
    path: Path,
    *,
    model: str = DEFAULT_MODEL,
    language: str = DEFAULT_LANGUAGE,
    is_ocr: bool = False,
    enable_formula: bool = True,
    enable_table: bool = True,
    page_ranges: str | None = None,
    poll_interval: int = DEFAULT_POLL_INTERVAL,
    poll_timeout: int = DEFAULT_POLL_TIMEOUT,
    progress: Any = None,
    media_dir: Path | None = None,
    settings: Settings | None = None,
) -> dict[str, Any]:
    """Submit a local file to MinerU and return its markdown + metadata.

    Keyword args mirror the docs' per-file options (pipeline/vlm). Returns:
      {"text": <markdown>, "extraction_method": "mineru-cloud",
       "model": <model>, "state": "done"}
    Raises MinerUError on unreachable / failed / timed-out tasks.
    """
    if not path.exists():
        raise MinerUError(f"file not found: {path}")
    resolved = _require_settings(settings)

    # 1. Request upload url(s).
    file_entry: dict[str, Any] = {"name": path.name, "is_ocr": is_ocr}
    if page_ranges:
        file_entry["page_ranges"] = page_ranges
    submit = _post_json(
        "/api/v4/file-urls/batch",
        {
            "enable_formula": enable_formula,
            "enable_table": enable_table,
            "language": language,
            "model": model,
            "files": [file_entry],
        },
        resolved,
    )
    data = submit.get("data") or {}
    batch_id = data.get("batch_id")
    file_urls = data.get("file_urls") or []
    if not batch_id or not file_urls:
        raise MinerUError(f"unexpected batch response: {submit}")

    # 2. Upload the file to the presigned URL.
    if progress:
        print(f"  [cloud] uploading {path.name} ...", file=progress)
    _put_file(file_urls[0], path)

    # 3. Poll the batch result endpoint.
    deadline = time.time() + poll_timeout
    last_state = None
    while time.time() < deadline:
        res = _get_json(f"/api/v4/extract-results/batch/{batch_id}", resolved)
        rdata = res.get("data") or {}
        tasks = rdata.get("tasks") or rdata.get("extract_result") or []
        if tasks:
            t = tasks[0]
            state = t.get("state") or t.get("status") or ""
            last_state = state
            if str(state).lower() == "done":
                zip_url = t.get("full_zip_url")
                if not zip_url:
                    raise MinerUError(f"done but no full_zip_url: {t}")
                if progress:
                    print("  [cloud] downloading result zip ...", file=progress)
                zip_bytes = _http("GET", zip_url, timeout=120)
                md, content_items, media = _parse_zip(zip_bytes, media_dir)
                return {
                    "text": md,
                    "content_items": content_items,
                    "extraction_method": "mineru-cloud",
                    "model": model,
                    "state": "done",
                    "batch_id": batch_id,
                    "media": media,
                }
            if str(state).lower() == "failed":
                msg = t.get("err_msg") or t.get("err") or "unknown error"
                raise MinerUError(f"MinerU task failed: {msg}")
        time.sleep(poll_interval)

    raise MinerUError(f"timed out (state={last_state}, batch_id={batch_id})")


def is_available(settings: Settings | None = None) -> bool:
    """True when a token is configured; the actual cloud still probed at call."""
    return (settings or load_settings()).mineru_configured()

def main():
    import argparse
    ap = argparse.ArgumentParser(description="MinerU cloud extractor (single-file, stdlib-only)")
    add_config_argument(ap)
    settings = load_settings(peek_config_path())
    add_mineru_arguments(ap, settings)
    ap.add_argument("path")
    ap.add_argument("--model", choices=["vlm", "pipeline", "MinerU-HTML"], default="vlm")
    ap.add_argument("--language", default="ch")
    ap.add_argument("--ocr", action="store_true")
    ap.add_argument("--page-ranges", default=None)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        resolved = settings_from_namespace(a, load_settings(a.config or None))
        r = extract_local_file(Path(a.path), model=a.model, language=a.language,
                               is_ocr=a.ocr, page_ranges=a.page_ranges, progress=sys.stderr,
                               settings=resolved)
    except MinerUError as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False))
        return 1
    if a.json:
        print(json.dumps({"full_text": r["text"],
                          "metadata": {"extraction_method": r["extraction_method"],
                                       "model": r["model"], "words": len(r["text"].split())}},
                         ensure_ascii=False))
    else:
        print(r["extraction_method"]); print(f"words={len(r['text'].split())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
