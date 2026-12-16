"""Resolve a single Figma region. The shared link is never used as an HTTP destination."""
import http.client
import json
import os
from pathlib import Path
import re
import stat
from urllib.parse import parse_qs, urlencode, urlsplit

MAX_BYTES = 32 * 1024 * 1024
KEY = re.compile(r"[A-Za-z0-9_-]{1,100}")


def normalize_id(value):
    if not isinstance(value, str) or len(value) > 250 or not re.fullmatch(
            r"I?[0-9]+[:-][0-9]+(?:;I?[0-9]+[:-][0-9]+)*", value):
        raise ValueError("Figma node-id 无效。请在画布中选中一个画框后复制选区链接。")
    result = value.replace("-", ":")
    if result == "0:0":
        raise ValueError("Figma 文档根节点过大，请选择单个画框的 node-id。")
    return result


def link(url, explicit=None):
    error = "请提供 HTTPS 的 Figma Design 选区链接，包含 node-id。"
    if len(url) > 8192 or any(ord(c) < 32 for c in url):
        raise ValueError(error)
    try:
        parts = urlsplit(url)
        params = parse_qs(parts.query, keep_blank_values=True, max_num_fields=64)
    except ValueError:
        raise ValueError(error) from None
    if parts.scheme != "https" or parts.netloc.lower() not in ("www.figma.com", "figma.com"):
        raise ValueError(error)
    path = parts.path.split("/")
    if len(path) < 3 or path[1] not in ("design", "file", "proto") or not KEY.fullmatch(path[2]):
        raise ValueError(error)
    key = path[2]
    if len(path) >= 4 and path[3] == "branch":
        if len(path) < 5 or not KEY.fullmatch(path[4]):
            raise ValueError(error)
        key = path[4]
    ids = params.get("node-id", [])
    if len(ids) > 1 or (not ids and not explicit):
        raise ValueError(error)
    node = normalize_id(ids[0] if ids else explicit)
    if explicit and node != normalize_id(explicit):
        raise ValueError("Figma 链接中的 node-id 与 --node-id 不一致。")
    return key, node


def prepare(url, explicit=None):
    """Reuse the desktop extractor without its UI or side effects."""
    key, node = link(url, explicit)
    plugin = Path(__file__).resolve().parents[1] / "figma-export/code.js"
    source, marker, _ = plugin.read_text(encoding="utf-8").partition("// Desktop entry point")
    if not marker:
        raise ValueError("Figma 选区读取脚本缺失，请重新安装。")
    code = source + "\nconst data = selectedDesign(await figma.getNodeByIdAsync(" + json.dumps(node) + "));\n"
    code += 'if (JSON.stringify(data).length > 30000) throw Error("请选择更小的画框。");\nreturn data;'
    return {"fileKey": key, "nodeId": node, "code": code}


def _http_error(response):
    status = response.status
    if status == 429:
        delay = response.getheader("Retry-After", "")
        wait = delay + " 秒后" if re.fullmatch(r"[0-9]{1,9}", delay) else "稍后"
        detail = "请求限流，请" + wait + "重试，或改用离线选区 JSON。"
    elif status in (401, 403):
        detail = "检查令牌有效期、file_content:read 权限和文件访问权限。也可以在 Codex 里贴选区 PNG。"
    elif status == 404:
        detail = "请核对文件、分支、节点及访问权限。"
    elif 300 <= status < 400:
        detail = "已拒绝重定向。请使用 Figma 原始选区链接。"
    else:
        detail = "请求失败。请检查网络，稍后重试或传入本地 JSON。"
    return ValueError(f"Figma HTTP {status}。{detail}")


def configured_token():
    value = os.environ.get("FIGMA_TOKEN") or os.environ.get("FIGMA_ACCESS_TOKEN")
    filename = os.environ.get("FIGMA_TOKEN_FILE")
    if value or not filename:
        return value
    path = Path(filename).expanduser()
    try:
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_size > 4100:
            raise ValueError("FIGMA_TOKEN_FILE 需要指向一个只包含令牌的普通文件。")
        if os.name == "posix" and (info.st_uid != os.getuid() or info.st_mode & 0o077):
            raise ValueError("FIGMA_TOKEN_FILE 应仅本人可读，请检查文件归属及 chmod 600 权限。")
        return path.read_text(encoding="utf-8").strip()
    except (OSError, UnicodeError):
        raise ValueError("无法读取 FIGMA_TOKEN_FILE，请检查路径与编码。") from None


def fetch(key, node, token=None):
    secret = configured_token() if token is None else token
    if not secret:
        raise ValueError("未找到 FIGMA_TOKEN。使用已连接的 Figma Skill、终端 --ask-token 或本地 --input JSON。请勿在对话中粘贴令牌。")
    if not re.fullmatch(r"[!-~]{1,4096}", secret):
        raise ValueError("FIGMA_TOKEN 格式无效，请重新设置。")
    if not KEY.fullmatch(key) or normalize_id(node) != node:
        raise ValueError("Figma 文件或节点无效。")
    request = f"/v1/files/{key}/nodes?" + urlencode({"ids": node})
    connection = http.client.HTTPSConnection("api.figma.com", timeout=30)
    try:
        connection.request("GET", request, headers={"X-Figma-Token": secret, "Accept":"application/json"})
        response = connection.getresponse()
        if response.status != 200:
            raise _http_error(response)
        length = response.getheader("Content-Length", "")
        if length.isdecimal() and (len(length) > 10 or int(length) > MAX_BYTES):
            raise ValueError("Figma 响应超过 32 MiB，请选择更小的画框。")
        data = response.read(MAX_BYTES + 1)
    except (http.client.HTTPException, OSError):
        raise ValueError("无法连接 Figma API。请检查网络或改用本地 JSON。") from None
    finally:
        connection.close()
    if len(data) > MAX_BYTES:
        raise ValueError("Figma 响应超过 32 MiB，请选择更小的画框。")
    try:
        root = json.loads(data)["nodes"][node]["document"]
    except (ValueError, KeyError, TypeError, RecursionError):
        raise ValueError("Figma 未返回所选节点，请确认访问权限或重新复制链接。") from None
    if not isinstance(root, dict) or root.get("id") != node:
        raise ValueError("Figma 返回的节点不一致，已停止匹配。")
    return root
