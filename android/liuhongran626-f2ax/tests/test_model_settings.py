"""Browser settings contract. All profiles live in a temporary home and all models are fakes."""
import http.client
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest.mock import patch

from f2ax import model_settings as settings
from test_providers import MODEL, SECRET, reply

ROOT = Path(__file__).resolve().parents[1]


class Settings(unittest.TestCase):
    def setUp(self):
        home = tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        self.home = Path(home.name)
        env = patch.dict(os.environ, HOME=home.name, USERPROFILE=home.name)
        env.start()
        self.addCleanup(env.stop)
        self.keys = {}
        def secret(action, account, key=None):
            if action == "write":
                self.keys[account] = key
            elif action == "read":
                if account not in self.keys:
                    raise ValueError("missing")
                return self.keys[account]
            else:
                self.keys.pop(account, None)
        vault = patch.object(settings, "secret", side_effect=secret)
        self.vault = vault.start()
        self.addCleanup(vault.stop)
        self.srv = settings.SettingsServer()
        self.addCleanup(self.srv.server_close)
        thread = threading.Thread(target=self.srv.serve_forever, args=(0.02,), daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(self.srv.shutdown)
        self.origin = "http://127.0.0.1:%d" % self.srv.server_port
        self.headers = {"Content-Type": "application/json", "Origin": self.origin,
                        "X-Mapper-Session": self.srv.token}
        self.form = {"id": "", "model": MODEL, "provider": "openai",
                     "base_url": "https://models.example.test/v1", "auth": "key",
                     "api_key": SECRET, "response_model": "", "env": ""}
        self.version = self.post("state")["version"]

    def request(self, method, path, data=None, **headers):
        con = http.client.HTTPConnection("127.0.0.1", self.srv.server_port, timeout=4)
        try:
            con.request(method, path, json.dumps(data) if data is not None else None, headers)
            r = con.getresponse()
            raw = r.read().decode()
            self.assertNotIn(SECRET, raw)
            self.assertIsNone(r.getheader("Access-Control-Allow-Origin"))
            self.assertIn("no-store", r.getheader("Cache-Control", ""))
            return r.status, raw, r.headers
        finally:
            con.close()

    def post(self, action, data=None, success=True):
        content = {} if data is None else {"version": self.version, **data}
        status, raw, _ = self.request("POST", "/api/" + action, content, **self.headers)
        self.assertEqual(status == 200, success, (status, raw))
        body = json.loads(raw)
        if success and "version" in body:
            self.version = body["version"]
        return body

    def test_settings_serves_chinese_and_english_views_of_the_same_profile(self):
        profile = self.post("save", dict(self.form, model="user-model-01"))
        for path, lang, alternate, save, fetch in (
            ("/", "zh-CN", "/en", "保存并使用", "获取模型列表"),
            ("/en", "en", "/", "Save as default", "Fetch models"),
        ):
            status, page, headers = self.request("GET", path)
            self.assertEqual((status, headers["Content-Language"]), (200, lang))
            self.assertIn(f'<html lang="{lang}">', page)
            self.assertIn(f'id="language" href="{alternate}"', page)
            self.assertIn(f'id="saveText">{save}</span>', page)
            self.assertIn(f'id="fetchText">{fetch}</span>', page)
            self.assertNotIn("{{js:", page)
            self.assertNotIn("{{text:", page)
            self.assertNotIn(self.srv.token, page)
            if lang == "en":
                self.assertNotRegex(page, r"[\u3400-\u9fff]")
            status, data, _ = self.request("POST", "/api/state", {}, **self.headers, **{"Accept-Language": lang})
            self.assertEqual(status, 200)
            self.assertEqual(json.loads(data), profile)

    def test_settings_api_validation_uses_the_page_language(self):
        form = dict(self.form, version=self.version, model="")
        for lang, message in (("en", "Enter a valid model ID."), ("zh-CN", "请输入有效的模型 ID。")):
            status, raw, headers = self.request("POST", "/api/save", form, **self.headers, **{"Accept-Language": lang})
            self.assertEqual((status, headers["Content-Language"]), (400, lang))
            self.assertEqual(json.loads(raw)["error"], message)
        self.assertEqual(self.keys, {})

    def test_session_gate_origin_host_and_json(self):
        self.assertEqual(self.srv.server_address[0], "127.0.0.1")
        status, page, headers = self.request("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn("frame-ancestors 'none'", headers["Content-Security-Policy"])
        self.assertNotIn(self.srv.token, page)
        for changed in ({"Origin":"https://evil.test"}, {"Host":"evil.test"},
                        {"X-Mapper-Session":"wrong"}, {"Origin": "null"}, {"Content-Type":"text/plain"}):
            status, _, _ = self.request("POST", "/api/save", self.form, **{**self.headers, **changed})
            self.assertEqual(status, 403)
        for path in ("/api/state", "/../run.py", "/models.json"):
            self.assertNotEqual(self.request("GET", path)[0], 200)
        self.assertFalse(self.keys)
        self.assertEqual(self.post("state")["profiles"], [])

    def test_existing_installation_keeps_model_key_and_config_location(self):
        active = self.post("save", self.form)["active"]
        new = self.home / ".config/f2ax/models.json"
        old = self.home / ".config/figma-android-mapper/models.json"
        old.parent.mkdir()
        new.rename(old)
        self.assertEqual(settings.profile_path(), old)
        self.assertEqual(settings.default_pipeline().client.api_key, SECRET)
        self.assertEqual(self.post("state")["active"], active)
        self.post("save", dict(self.form, id=active, api_key="", model="updated-model"))
        self.assertFalse(new.exists())
        self.assertEqual(settings.default_pipeline().model, "updated-model")
        self.assertEqual(list(self.keys.values()), [SECRET])
        new.write_text(json.dumps({"version": "a" * 32, "profiles": [], "active": ""}))
        self.assertEqual(settings.profile_path(), new)
        self.assertEqual(settings.load()["profiles"], [])
        self.assertEqual(json.loads(old.read_text())["active"], active)

    def test_persistence_rotation_switch_and_delete(self):
        state = self.post("save", self.form)
        first = state["active"]
        self.assertTrue(first)
        self.assertNotIn("api_key", state["profiles"][0])
        self.assertEqual(list(self.keys.values()), [SECRET])
        config = self.home / ".config/f2ax/models.json"
        self.assertNotIn(SECRET, config.read_text())
        if os.name == "posix":
            self.assertEqual(config.stat().st_mode & 0o777, 0o600)
        self.assertEqual(settings.default_pipeline().client.api_key, SECRET)
        edit = dict(self.form, id=first, api_key="", model="new-model")
        self.post("save", edit)
        self.assertEqual(settings.default_pipeline().client.api_key, SECRET)
        self.post("save", dict(edit, api_key="rotated-secret"))
        self.assertEqual(list(self.keys.values()), ["rotated-secret"])
        state = self.post("save", dict(self.form, model="model-2", provider="anthropic",
                                       base_url="https://other.example.test/v1", api_key="second-secret"))
        self.assertNotEqual(first, state["active"])
        self.assertEqual(settings.default_pipeline().provider, "anthropic")
        self.post("activate", {"id": first})
        self.assertEqual(settings.default_pipeline().model, "new-model")
        self.post("save", dict(edit, auth="none"))
        self.assertEqual(list(self.keys.values()), ["second-secret"])
        self.assertIsNone(settings.default_pipeline().client.api_key)
        self.post("delete", {"id": first})
        with self.assertRaisesRegex(ValueError, "--model"):
            settings.default_pipeline()
        self.post("delete", {"id": state["active"]})
        self.assertFalse(self.keys)
        self.assertFalse(self.post("state")["profiles"])

    def test_no_key_reuse_after_endpoint_or_protocol_change(self):
        first = self.post("save", self.form)["active"]
        self.vault.reset_mock()
        for change in ({"provider": "anthropic"}, {"base_url": self.form["base_url"] + "/other"},
                       {"base_url": "https://elsewhere.example.test/v1"}):
            changed = {**self.form, "id": first, "api_key": "", **change}
            self.post("save", changed, False)
            self.post("test", changed, False)
        self.vault.assert_not_called()
        self.assertEqual(settings.default_pipeline().client.host, "models.example.test")

    def test_stale_form_untrusted_inputs_and_bad_credentials_are_rejected(self):
        stale = self.version
        self.post("save", self.form)
        for change in ({"version": stale}, {"adapter": "/tmp/untrusted.py"}, {"model": "../invalid"},
                       {"provider": "script"}, {"id": "unknown"}, {"response_model": "bad id"},
                       {"base_url": "http://public.invalid/"}, {"api_key": "a\nb"}, {"api_key": ""},
                       {"auth": "env", "env": "FIGMA_TOKEN", "api_key": ""}):
            self.post("save", {**self.form, **change}, False)
        self.assertEqual(len(self.keys), 1)
        self.assertEqual(len(self.post("state")["profiles"]), 1)

    def test_vault_failure_does_not_overwrite_existing_default_or_leak(self):
        first = self.post("save", self.form)["active"]
        self.vault.side_effect = OSError("untrusted message " + SECRET)
        self.post("save", dict(self.form, model="fail"), False)
        self.assertEqual(self.post("state")["active"], first)
        self.assertEqual(len(self.post("state")["profiles"]), 1)

    def test_connection_test_is_explicit_single_synthetic_request(self):
        with patch("http.client.HTTPSConnection") as tls:
            first = self.post("save", self.form)["active"]
            tls.assert_not_called()
            conn = tls.return_value
            resp = conn.getresponse.return_value
            resp.status = 200
            resp.read.return_value = json.dumps({"model": MODEL, "choices": [
                {"message":{"content":'{"ok":true}'}, "finish_reason":"stop"}]}).encode()
            check = self.post("test", dict(self.form, id=first, api_key=""))
            self.assertTrue(check["ok"])
            self.assertEqual(conn.request.call_count, 1)
            _, path, body, headers = conn.request.call_args.args
            self.assertEqual(path, "/v1/chat/completions")
            self.assertEqual(headers["Authorization"], "Bearer " + SECRET)
            self.assertNotIn(SECRET, body.decode())
            self.assertNotIn("nodes", body.decode())
            self.assertNotIn(str(ROOT), body.decode())
            resp.status = 401
            err = self.post("test", dict(self.form, id=first, api_key=""), False)
            self.assertIn("401", err["error"])
            self.assertEqual(self.post("state")["active"], first)

    def test_model_list_is_get_only_before_choosing_a_model(self):
        with patch("http.client.HTTPSConnection") as tls:
            conn = tls.return_value
            resp = conn.getresponse.return_value
            resp.status = 200
            resp.read.return_value = json.dumps({"data": [
                {"id": "demo-a", "custom_detail": SECRET}, {"id": "demo-a"}, {"id": "b:2"},
                {"id": SECRET}, {"id": "not a valid id"}, {"id": "<script>"}, None, 1
            ]}).encode()
            result = self.post("models", dict(self.form, model="", base_url="https://models.example.test/v1/"))
            self.assertEqual(result, {"models": ["demo-a", "b:2"], "more": False})
            method, path, body, headers = conn.request.call_args.args
            self.assertEqual((method, path, body), ("GET", "/v1/models", None))
            self.assertEqual(headers["Authorization"], "Bearer " + SECRET)
            self.assertEqual(conn.request.call_count, 1)
            self.assertFalse(self.keys)
            self.assertFalse(settings.profile_path().exists())
            conn.close.assert_called_once()

    def test_model_list_uses_same_saved_route_only(self):
        profile = dict(self.form, provider="anthropic")
        active = self.post("save", profile)["active"]
        query = dict(profile, id=active, api_key="", model="")
        with patch("http.client.HTTPSConnection") as tls:
            self.post("models", dict(query, base_url="https://elsewhere.example.test/v1"), False)
            self.post("models", dict(query, provider="openai"), False)
            tls.assert_not_called()
            conn = tls.return_value
            resp = conn.getresponse.return_value
            resp.status = 200
            resp.read.return_value = b'{"data":[{"id":"text-v3"}],"has_more":true}'
            result = self.post("models", query)
            self.assertEqual(result, {"models":["text-v3"], "more":True})
            method, path, body, headers = conn.request.call_args.args
            self.assertEqual((method, path, body), ("GET", "/v1/models", None))
            self.assertNotIn("Authorization", headers)
            self.assertEqual(headers["x-api-key"], SECRET)
            self.assertIn("anthropic-version", headers)
            self.assertEqual(self.post("state")["active"], active)

    def test_model_list_errors_do_not_replace_saved_models(self):
        old = self.post("save", self.form)
        with patch("http.client.HTTPSConnection") as tls:
            conn = tls.return_value
            resp = conn.getresponse.return_value
            for code, data in [(307, {}), (401, {"error":SECRET}), (404, {}),
                               (200, {"data":[]}), (200, {"data":SECRET}), (200, {})]:
                with self.subTest(code=code):
                    resp.status = code
                    resp.read.return_value = json.dumps(data).encode()
                    self.assertIn("error", self.post("models", self.form, False))
                    self.assertEqual(self.post("state"), old)
            self.assertEqual(conn.request.call_count, 6)

    def test_listing_requires_neither_model_nor_key_for_anonymous_provider(self):
        with patch("f2ax.provider.http.client.HTTPSConnection") as tls:
            conn = tls.return_value
            resp = conn.getresponse.return_value
            resp.status = 200
            resp.read.return_value = b'{"data":[{"id":"org/local-model:7b"}]}'
            result = self.post("models", dict(self.form, model="", auth="none", api_key=""))
            self.assertEqual(result["models"], ["org/local-model:7b"])
            self.assertNotIn("Authorization", conn.request.call_args.args[3])
            self.post("save", dict(self.form, model="", auth="none", api_key=""), False)
            self.post("test", dict(self.form, model=""), False)
            self.assertEqual(conn.request.call_count, 1)

    def test_cli_uses_saved_profile_only_for_explicit_ai(self):
        calls = []
        class Fake(BaseHTTPRequestHandler):
            def do_POST(s):
                data = json.loads(s.rfile.read(int(s.headers["Content-Length"])))
                calls.append((data["model"], s.headers.get("Authorization")))
                s.send_response(200)
                s.end_headers()
                s.wfile.write(json.dumps(reply("openai", (len(calls)-1) % 3, data["model"])).encode())
            def log_message(s, *args):
                pass
        model = HTTPServer(("127.0.0.1", 0), Fake)
        self.addCleanup(model.server_close)
        threading.Thread(target=model.serve_forever, args=(0.02,), daemon=True).start()
        self.addCleanup(model.shutdown)
        url = "http://127.0.0.1:%d/v1" % model.server_port
        self.post("save", dict(self.form, base_url=url, auth="env", env="TEST_MAPPER_API_KEY", api_key=""))
        def run(*args, success=True):
            cmd = [sys.executable, "-B", str(ROOT / "run.py"), "--repo", str(ROOT / "examples/reader"),
                   "--input", str(ROOT / "examples/semantic_card.json"), *args]
            p = subprocess.run(cmd, cwd=self.home, text=True, capture_output=True, timeout=10,
                               env=dict(os.environ, TEST_MAPPER_API_KEY=SECRET))
            self.assertNotIn(SECRET, p.stdout + p.stderr)
            self.assertEqual(p.returncode == 0, success, p.stderr)
            return json.loads(p.stdout) if success else p.stderr
        self.assertEqual(run()["decision"], "rules")
        run("--ai", "--base-url", url, success=False)
        self.assertFalse(calls)
        out = self.home / "generated"
        saved = run("--ai", "--generate", str(out))
        self.assertEqual(saved["generation"]["reused"], 1)
        self.assertIn("dev.example.reader.ShelfButton", (out/"res/layout/figma_screen.xml").read_text())
        self.assertEqual(calls, [(MODEL, "Bearer " + SECRET)]*3)
        self.assertEqual(run("--ai","--model","custom","--base-url",url)["ai"]["model"], "custom")
        self.assertEqual(calls[3:], [("custom",None)]*3)
