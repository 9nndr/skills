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
  - The API token is read from MINERU_API_KEY / --mineru-api-key / a config
    file. It is never logged, written to disk, or embedded in code/docs.
  - No telemetry, no credential echo.

Reference: https://mineru.net/apiManage/docs (precise-parse API v4).
Limits documented by the service: file <= 200MB, <= 200 pages.
"""
from __future__ import annotations

import io
import json
import os
import sys
import time
import urllib.request
import urllib.error
import zipfile
from pathlib import Path
from typing import Any

DEFAULT_MINERU_BASE = "https://mineru.net"
DEFAULT_MODEL = "vlm"          # recommended by the docs
DEFAULT_LANGUAGE = "ch"
DEFAULT_POLL_INTERVAL = 5      # seconds
DEFAULT_POLL_TIMEOUT = 600     # seconds (10 min) per file
DEFAULT_CONNECT_TIMEOUT = 30


class MinerUError(RuntimeError):
    pass


def _settings():
    try:
        from doc_to_md.config import load_settings
        return load_settings()
    except Exception:
        return None


def _token() -> str:
    settings = _settings()
    tok = (settings.mineru_api_key if settings is not None else os.environ.get("MINERU_API_KEY", "")).strip()
    if not tok:
        raise MinerUError(
            "MINERU_API_KEY is not set. Create a token at "
            "https://mineru.net/apiManage/docs and export it as MINERU_API_KEY."
        )
    return tok


def _base_url() -> str:
    settings = _settings()
    if settings is not None and settings.mineru_base_url.strip():
        return settings.mineru_base_url.rstrip("/")
    return os.environ.get("MINERU_BASE_URL", DEFAULT_MINERU_BASE).rstrip("/")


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


def _post_json(path: str, payload: dict[str, Any]) -> dict[str, Any]:
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    body = _http(
        "POST",
        _base_url() + path,
        headers={
            "Authorization": f"Bearer {_token()}",
            "Content-Type": "application/json",
        },
        body=data,
    )
    return _decode(body)


def _get_json(path: str) -> dict[str, Any]:
    body = _http(
        "GET",
        _base_url() + path,
        headers={"Authorization": f"Bearer {_token()}"},
    )
    return _decode(body)


def _decode(body: bytes) -> dict[str, Any]:
    try:
        return json.loads(body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError) as e:
        raise MinerUError(f"unparseable response: {e}; head={body[:200]!r}") from e


def _put_file(signed_url: str, path: Path) -> None:
    # Backend is S3-style; content-type drives behavior so keep it generic.
    ctype = "application/octet-stream"
    raw = path.read_bytes()
    _http("PUT", signed_url, headers={"Content-Type": ctype}, body=raw, timeout=120)


def _zip_full_md(zip_bytes: bytes) -> str:
    """Locate full.md inside a result zip. Prefer 'full.md'; fall back to any
    path ending in full.md, else the largest .md in a 'auto'/'markdown' dir."""
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        names = zf.namelist()
        for n in names:
            if n.endswith("full.md"):
                return zf.read(n).decode("utf-8", errors="replace")
        # Fallback: largest single .md file, to survive layout changes.
        md = [n for n in names if n.endswith(".md")]
        if not md:
            raise MinerUError("result zip contained no .md file")
        md.sort(key=lambda n: -zf.getinfo(n).file_size)
        return zf.read(md[0]).decode("utf-8", errors="replace")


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
) -> dict[str, Any]:
    """Submit a local file to MinerU and return its markdown + metadata.

    Keyword args mirror the docs' per-file options (pipeline/vlm). Returns:
      {"text": <markdown>, "extraction_method": "mineru-cloud",
       "model": <model>, "state": "done"}
    Raises MinerUError on unreachable / failed / timed-out tasks.
    """
    if not path.exists():
        raise MinerUError(f"file not found: {path}")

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
        res = _get_json(f"/api/v4/extract-results/batch/{batch_id}")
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
                md = _zip_full_md(zip_bytes)
                return {
                    "text": md,
                    "extraction_method": "mineru-cloud",
                    "model": model,
                    "state": "done",
                    "batch_id": batch_id,
                }
            if str(state).lower() == "failed":
                msg = t.get("err_msg") or t.get("err") or "unknown error"
                raise MinerUError(f"MinerU task failed: {msg}")
        time.sleep(poll_interval)

    raise MinerUError(f"timed out (state={last_state}, batch_id={batch_id})")


def is_available() -> bool:
    """True when a token is configured; the actual cloud still probed at call."""
    settings = _settings()
    if settings is not None:
        return settings.mineru_configured()
    return bool(os.environ.get("MINERU_API_KEY", "").strip())
