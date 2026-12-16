"""Local model profiles. The settings page can never select an executable adapter."""

import hashlib
import hmac
import json
import os
import re
import secrets
import tempfile
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from f2ax.ai_mapping import Pipeline, decode
from f2ax.model_settings_i18n import display_error, render_page
from f2ax.model_vault import VaultError, secret
from f2ax.provider import MODEL_ID, ChatModel, ProviderError, endpoint, read_api_key

PROFILE_FIELDS = ("id", "model", "base_url", "provider", "response_model", "auth", "env")
ID = re.compile("[0-9a-f]{32}")
TIMEOUT = 30 * 60


class FormError(ValueError):
    """Controlled, user-readable messages only."""


def profile_path():
    config = Path.home() / ".config"
    current = config / "f2ax" / "models.json"
    previous = config / "figma-android-mapper" / "models.json"
    return previous if not current.exists() and previous.is_file() else current


def validate(profile, *, listing=False):
    if any(not isinstance(profile.get(k), str) for k in PROFILE_FIELDS):
        raise FormError("配置不完整，请重新填写。")
    if not ID.fullmatch(profile["id"]) or (not listing and not MODEL_ID.fullmatch(profile["model"])):
        raise FormError("请输入有效的模型 ID。")
    if not listing and profile["response_model"] and not MODEL_ID.fullmatch(profile["response_model"]):
        raise FormError("请检查实际返回的模型 ID。")
    if profile["provider"] not in ("openai", "anthropic"):
        raise FormError("请选择支持的接口协议。")
    try:
        if len(profile["base_url"]) > 512:
            raise ValueError
        endpoint(profile["base_url"])
    except ValueError:
        raise FormError("请填写 HTTPS 基础地址，去掉密钥、查询参数和请求方法。本机可用 HTTP。") from None
    if profile["auth"] not in ("key", "none", "env"):
        raise FormError("请选择密钥来源。")
    if profile["auth"] == "env":
        name = profile["env"]
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,80}_API_KEY", name) or name.upper().startswith("FIGMA_"):
            raise FormError("请填写以 _API_KEY 结尾的专用模型密钥变量名。")
    elif profile["env"]:
        raise FormError("当前认证方式无需环境变量。")


def load():
    file = profile_path()
    if not file.exists():
        return {"active": "", "version": "", "profiles": []}
    try:
        if file.is_symlink() or file.stat().st_size > 256 * 1024:
            raise ValueError
        state = json.loads(file.read_text(encoding="utf-8"))
        if not ID.fullmatch(state["version"]) or not isinstance(state["profiles"], list):
            raise ValueError
        for p in state["profiles"]:
            validate(p)
            if p["auth"] == "key" and not ID.fullmatch(p["slot"]):
                raise ValueError
        if state["active"] and not any(p["id"] == state["active"] for p in state["profiles"]):
            raise ValueError
        return state
    except (ValueError, AttributeError, KeyError, TypeError, RecursionError):
        raise FormError("模型配置无效。请检查用户目录中的配置或用 --model 指定模型。") from None


def commit(state):
    file = profile_path()
    file.parent.mkdir(mode=0o700, exist_ok=True, parents=True)
    if file.parent.is_symlink() or file.is_symlink():
        raise FormError("请将模型配置保存在普通目录。")
    state["version"] = secrets.token_hex(16)
    with tempfile.TemporaryDirectory(dir=file.parent) as tmp:
        staged = Path(tmp) / "models.json"
        with staged.open("x", encoding="utf-8") as f:
            os.chmod(staged, 0o600)
            json.dump(state, f, ensure_ascii=False, indent=2)
        staged.replace(file)


def public(state):
    return {"active": state["active"], "version": state["version"],
            "profiles": [{k: p[k] for k in PROFILE_FIELDS} for p in state["profiles"]]}


def account(p):
    # A changed address, protocol or profile cannot retrieve a previously saved credential.
    scope = json.dumps([p["provider"], p["base_url"], p["id"], p["slot"]])
    return hashlib.sha256(scope.encode()).hexdigest()


def valid_key(key):
    if not isinstance(key, str) or not re.fullmatch(r"[!-~]{1,8192}", key):
        raise FormError("请输入有效的 API Key，不能包含空白或换行。")
    return key


def credential(p):
    if p["auth"] == "key":
        return valid_key(secret("read", account(p)))
    if p["auth"] == "env":
        try:
            return read_api_key(p["env"])
        except ValueError:
            raise FormError("未读取到模型密钥，请检查启动程序时的环境变量。") from None
    return None


def default_pipeline():
    state = load()
    p = next((v for v in state["profiles"] if v["id"] == state["active"]), None)
    if not p:
        raise FormError("请先运行 --settings 保存默认模型，或为 --ai 指定 --model。")
    return Pipeline(p["model"], None, None, base_url=p["base_url"], provider=p["provider"],
                    api_key=credential(p), response_model=p["response_model"] or None)


def prepare(form, previous, *, listing=False):
    if set(form) != set(PROFILE_FIELDS) | {"version", "api_key"}:
        raise FormError("请检查表单字段。")
    p = {k: form[k] for k in PROFILE_FIELDS}
    if not previous:
        p["id"] = secrets.token_hex(16)
    validate(p, listing=listing)
    p["base_url"] = p["base_url"].rstrip("/")
    key = form["api_key"]
    if p["auth"] == "key":
        if key == "":
            if not previous or previous["auth"] != "key" or any(
                previous[k] != p[k] for k in ("provider", "base_url")
            ):
                raise FormError("请为这个服务输入 API Key。")
            p["slot"] = previous["slot"]
        else:
            valid_key(key)
            p["slot"] = secrets.token_hex(16)
    elif key != "":
        raise FormError("请确认密钥来源。")
    return p, key


def probe(p, key):
    client = ChatModel(p["model"], p["base_url"], p["provider"], key or credential(p),
                       p["response_model"] or None)
    client.timeout = 25
    text = client.complete("Return exactly the requested JSON object, no other text.", '{"ok":true}')
    try:
        result = decode(text)
        if not isinstance(result, dict) or result.get("ok") is not True:
            raise ValueError
    except (TypeError, ValueError, RecursionError):
        raise FormError("服务已响应，但没有返回有效的测试 JSON。请检查模型的指令遵循能力。") from None
    return {"ok": True}


def handle(action, form):
    state = load()
    if action == "state":
        return public(state)
    if not isinstance(form, dict) or form.get("version") != state["version"]:
        raise FormError("设置已在其他页面更新，请刷新后重试。")
    profiles = state["profiles"]
    old = next((p for p in profiles if p["id"] == form.get("id")), None)
    if not old and (form.get("id") != "" or action in ("activate", "delete")):
        raise FormError("找不到对应配置，请刷新后重试。")
    new = None
    key = ""
    if action == "activate":
        state["active"] = old["id"]
        commit(state)
        return public(state)
    if action == "delete":
        profiles.remove(old)
        if old["id"] == state["active"]:
            state["active"] = ""
    elif action in ("save", "test", "models"):
        new, key = prepare(form, old, listing=action == "models")
        if action == "models":
            client = ChatModel(None, new["base_url"], new["provider"], key or credential(new))
            client.timeout = 12
            return client.list_models()
        if action == "test":
            return probe(new, key)
        if old:
            profiles[profiles.index(old)] = new
        else:
            if len(profiles) >= 50:
                raise FormError("已保存 50 个模型，请先删除不用的配置。")
            profiles.append(new)
        state["active"] = new["id"]
        if key:
            secret("write", account(new), key)
    else:
        raise FormError("未知操作。")
    try:
        commit(state)
    except Exception:
        if key:
            secret("delete", account(new))
        raise
    result = public(state)
    if old and old["auth"] == "key" and (not new or new.get("slot") != old["slot"]):
        try:
            secret("delete", account(old))
        except Exception:
            result["warning"] = "配置已更新，旧密钥未能从系统凭据库移除，请在系统中清理。"
    return result


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def setup(self):
        super().setup()
        self.connection.settimeout(8)

    def send(self, status, obj, nonce=None, language=None):
        if language is None:
            language = "en" if self.headers.get("Accept-Language") == "en" else "zh-CN"
        if not nonce and language == "en":
            for field in ("error", "warning"):
                if isinstance(obj.get(field), str):
                    obj = {**obj, field: display_error(obj[field], language)}
        body = obj.encode() if nonce else json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", ("text/html" if nonce else "application/json") + "; charset=utf-8")
        self.send_header("Content-Language", language)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'; "
                         f"style-src 'nonce-{nonce}'; script-src 'nonce-{nonce}'; connect-src 'self'; img-src data:")
        self.end_headers()
        self.wfile.write(body)

    def valid_host(self):
        return self.headers.get_all("Host") == [self.server.origin[7:]]

    def do_GET(self):
        if not self.valid_host() or self.path not in ("/", "/en"):
            return self.send(404, {})
        nonce = secrets.token_hex(16)
        html = Path(__file__).with_name("model_settings.html").read_text(encoding="utf-8")
        language = "en" if self.path == "/en" else "zh-CN"
        self.send(200, render_page(html, language, nonce), nonce, language)

    def do_POST(self):
        srv = self.server
        if (not self.valid_host() or self.headers.get_all("Origin") != [srv.origin]
                or self.headers.get_content_type() != "application/json"
                or not hmac.compare_digest(self.headers.get("X-Mapper-Session", "").encode(), srv.token.encode())):
            return self.send(403, {"error": "会话无效，请重新打开模型设置。"})
        if self.path not in ("/api/state", "/api/save", "/api/activate", "/api/delete", "/api/test", "/api/models", "/api/close"):
            return self.send(404, {})
        if "Transfer-Encoding" in self.headers or len(self.headers.get_all("Content-Length", [])) != 1:
            return self.send(400, {})
        try:
            length = int(self.headers["Content-Length"])
            if not 0 < length <= 16384:
                return self.send(413, {"error": "表单内容过长。"})
            data = json.loads(self.rfile.read(length))
            srv.activity = time.monotonic()
            if self.path == "/api/close":
                self.send(200, {"ok": True})
                srv.shutdown()
                return
            with srv.lock:
                result = handle(self.path[5:], data)
        except (FormError, ProviderError, VaultError) as error:
            return self.send(400, {"error": str(error)})
        except (OSError, ValueError, TypeError, RecursionError, KeyError):
            return self.send(400, {"error": "操作未完成，请检查系统凭据库、文件权限和配置。"})
        self.send(200, result)


class SettingsServer(ThreadingHTTPServer):
    def __init__(self):
        super().__init__(("127.0.0.1", 0), Handler)
        self.origin = "http://127.0.0.1:%d" % self.server_port
        self.token = secrets.token_urlsafe(32)
        self.activity = time.monotonic()
        self.lock = threading.Lock()

    def service_actions(self):
        if time.monotonic() - self.activity > TIMEOUT:
            self.activity = time.monotonic()
            threading.Thread(target=self.shutdown, daemon=True).start()


def open_settings(no_browser=False):
    with SettingsServer() as srv:
        # URL fragments are not sent in HTTP requests. Only the local page can extract the session.
        url = srv.origin + "/#" + srv.token
        if no_browser or not webbrowser.open(url):
            print(url, flush=True)
        else:
            print("F2AX 模型设置已打开。可在网页中退出，或在此按 Ctrl+C。", flush=True)
        try:
            srv.serve_forever(poll_interval=0.25)
        except KeyboardInterrupt:
            pass
