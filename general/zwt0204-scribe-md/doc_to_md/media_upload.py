"""media_upload.py - optional multipart uploader for extracted local media."""
from __future__ import annotations

import http.client
import json
import mimetypes
import time
import urllib.parse
import uuid
from pathlib import Path

from doc_to_md.config import Settings, load_settings


class MediaUploadError(RuntimeError):
    pass


def upload_file(
    path: Path,
    upload_url: str | None = None,
    upload_auth: str | None = None,
    upload_scene: str | None = None,
    upload_field: str | None = None,
    retries: int = 3,
    timeout: int = 60,
    settings: Settings | None = None,
) -> str:
    """Upload one local media file and return the URL from the JSON response."""
    path = Path(path)
    if not path.is_file():
        raise MediaUploadError("media file not found: " + str(path))
    resolved = settings or load_settings()
    auth = (upload_auth if upload_auth is not None else resolved.upload_auth).strip()
    endpoint = (upload_url if upload_url is not None else resolved.upload_url).strip()
    scene = (upload_scene if upload_scene is not None else resolved.upload_scene).strip()
    field = (upload_field if upload_field is not None else resolved.upload_field).strip() or "upload"
    parsed = urllib.parse.urlsplit(endpoint)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise MediaUploadError(
            "media upload URL is not configured; set DOC_TO_MD_UPLOAD_URL or pass --upload-url"
        )

    boundary = "----doc-to-md-" + uuid.uuid4().hex
    mime = mimetypes.guess_type(str(path))[0] or "application/octet-stream"
    disposition = 'Content-Disposition: form-data; name="{}"; filename="{}"'.format(
        field.replace('"', ""),
        path.name.replace('"', ""),
    )
    prefix = ("--" + boundary + "\r\n" + disposition + "\r\n" +
              "Content-Type: " + mime + "\r\n\r\n").encode("utf-8")
    suffix = ("\r\n--" + boundary + "--\r\n").encode("ascii")
    target = parsed.path or "/"
    if parsed.query:
        target += "?" + parsed.query
    total_size = len(prefix) + path.stat().st_size + len(suffix)

    last_error = ""
    for attempt in range(max(1, retries)):
        connection = None
        try:
            port = parsed.port
            connection_type = http.client.HTTPSConnection if parsed.scheme == "https" else http.client.HTTPConnection
            connection = connection_type(parsed.hostname, port=port, timeout=timeout)
            connection.putrequest("POST", target)
            if auth:
                connection.putheader("Authorization", auth)
            if scene:
                connection.putheader("scene", scene)
            connection.putheader("Content-Type", "multipart/form-data; boundary=" + boundary)
            connection.putheader("Content-Length", str(total_size))
            connection.endheaders()
            connection.send(prefix)
            with path.open("rb") as media_file:
                while chunk := media_file.read(1024 * 1024):
                    connection.send(chunk)
            connection.send(suffix)
            response = connection.getresponse()
            body = response.read().decode("utf-8", "replace")
            try:
                payload = json.loads(body)
            except json.JSONDecodeError:
                payload = {}
            if 200 <= response.status < 300:
                raw_data = payload.get("data")
                data = raw_data if isinstance(raw_data, dict) else {}
                url = str(
                    data.get("url") or data.get("fileUrl") or data.get("downloadUrl") or
                    payload.get("url") or payload.get("fileUrl") or
                    (raw_data if isinstance(raw_data, str) else "") or ""
                ).strip()
                if url:
                    return url
            last_error = "status={} body={}".format(response.status, body[:300])
        except (OSError, http.client.HTTPException) as exc:
            last_error = "network: " + str(exc)
        finally:
            if connection is not None:
                connection.close()
        if attempt + 1 < max(1, retries):
            time.sleep(0.5 * (attempt + 1))
    raise MediaUploadError("media upload failed: " + last_error)
