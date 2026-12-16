"""Provider integration runs entirely against a loopback server or a simulated TLS transport."""
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest
from contextlib import redirect_stderr, redirect_stdout
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest.mock import patch

import run


ROOT = Path(__file__).resolve().parents[1]
MODEL = "vendor/reader:small"
SECRET = "local-fake-model-credential"
ENV = {"TEST_PROVIDER_KEY": SECRET, "FIGMA_TOKEN": "do-not-forward", "UNRELATED_KEY": "unrelated"}
ANSWERS = [
    {"queries": ["bookmark"]},
    {"candidates": ["C1"]},
    {"bindings": [{"node": "1:6", "candidate": "C1",
                   "properties": {"text": "design", "textSize": "design", "layout_height": "component"}}]},
]


def reply(protocol, i, model=MODEL):
    text = json.dumps(ANSWERS[i])
    if protocol == "anthropic":
        return {"model": model, "stop_reason": "end_turn",
                "content": [{"type": "thinking", "thinking": "private_thought"},
                            {"type": "text", "text": text}],
                "usage": {"input_tokens": 41, "output_tokens": 7, "cache_read_input_tokens": 6}}
    return {"model": model, "choices": [{"message": {"content": text}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 41, "completion_tokens": 7}}


class Providers(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dest = Path(temp.name) / "result"
        self.base = ["--repo", str(ROOT / "examples/reader"), "--input",
                     str(ROOT / "examples/semantic_card.json"), "--generate", str(self.dest)]
        self.ai = ["--ai", "--model", MODEL]
        self.protocol = "openai"
        self.status = 200
        self.requests = []
        case = self

        class Server(BaseHTTPRequestHandler):
            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                i = len(case.requests)
                case.requests.append((self.path, self.headers, body))
                self.send_response(case.status)
                if case.status in (301, 307):
                    self.send_header("Location", "/never")
                self.end_headers()
                value = reply(case.protocol, i) if case.status == 200 else {"error": SECRET}
                self.wfile.write(json.dumps(value).encode())

            def log_message(self, *args):
                pass

        server = HTTPServer(("127.0.0.1", 0), Server)
        th = threading.Thread(target=server.serve_forever, args=(0.02,), daemon=True)
        th.start()
        self.addCleanup(server.server_close)
        self.addCleanup(th.join)
        self.addCleanup(server.shutdown)
        self.url = "http://127.0.0.1:%d/gateway/v1/" % server.server_port

    def cli(self, flags, ok=True):
        env = dict(os.environ, **ENV)
        p = subprocess.run([sys.executable, "-B", str(ROOT / "run.py"), *self.base, *flags],
                           capture_output=True, text=True, cwd=self.dest.parent, env=env, timeout=10)
        self.assertNotIn(SECRET, p.stdout + p.stderr)
        self.assertNotIn("Traceback", p.stderr)
        if not ok:
            self.assertNotEqual(p.returncode, 0)
            self.assertFalse(self.dest.exists())
            return p.stderr
        self.assertEqual(p.returncode, 0, p.stderr)
        report = json.loads((self.dest / "report.json").read_text())
        self.assertEqual(report, json.loads(p.stdout))
        self.assertNotIn(self.url, p.stdout)
        return report

    def check_mapping(self, report):
        self.assertEqual(report["ai"]["provider"], self.protocol)
        self.assertEqual(report["ai"]["stop"], "mapped")
        self.assertEqual(report["generation"]["reused"], 1)
        xml = (self.dest / "res/layout/figma_screen.xml").read_text()
        self.assertIn("dev.example.reader.ShelfButton", xml)
        self.assertIn('android:layout_height="48dp"', xml)
        self.assertIn('android:textSize="18sp"', xml)
        self.assertNotIn(SECRET, xml)
        self.assertNotIn("private_thought", json.dumps(report))
        self.assertEqual(len(self.requests), 3)
        for (path, headers, body), stage in zip(self.requests, ["planner", "selector", "generate"]):
            self.assertEqual(body["model"], MODEL)
            self.assertFalse(body["stream"])
            self.assertEqual(json.loads(body["messages"][-1]["content"])["stage"], stage)
            self.assertNotIn(SECRET, json.dumps(body))
            self.assertNotIn("do-not-forward", str(headers) + json.dumps(body))
            self.assertNotIn(str(ROOT), json.dumps(body))
        self.assertEqual(report["ai"]["stages"][0]["usage"]["output_tokens"], 7)

    def test_compatible_gateway_maps_all_three_stages(self):
        report = self.cli(self.ai + ["--base-url", self.url, "--api-key-env", "TEST_PROVIDER_KEY"])
        self.check_mapping(report)
        for path, headers, body in self.requests:
            self.assertEqual(path, "/gateway/v1/chat/completions")
            self.assertEqual(headers["Authorization"], "Bearer " + SECRET)
            self.assertNotIn("x-api-key", headers)
            self.assertEqual([m["role"] for m in body["messages"]], ["system", "user"])

    def test_anthropic_uses_messages_auth_and_text_blocks(self):
        self.protocol = "anthropic"
        report = self.cli(self.ai + ["--provider", self.protocol, "--base-url", self.url,
                                     "--api-key-env", "TEST_PROVIDER_KEY"])
        self.check_mapping(report)
        for path, headers, body in self.requests:
            self.assertEqual(path, "/gateway/v1/messages")
            self.assertNotIn("Authorization", headers)
            self.assertEqual(headers["x-api-key"], SECRET)
            self.assertEqual(headers["anthropic-version"], "2023-06-01")
            self.assertTrue(body["system"])
            self.assertGreater(body["max_tokens"], 0)
            self.assertEqual([m["role"] for m in body["messages"]], ["user"])
        self.assertEqual(report["ai"]["stages"][1]["usage"]["cache_read_input_tokens"], 6)

    def test_no_key_attached_without_named_variable(self):
        self.cli(self.ai + ["--base-url", self.url, "--provider", "openai"])
        self.assertTrue(self.requests)
        for _, headers, _ in self.requests:
            self.assertNotIn("Authorization", headers)
            self.assertNotIn("x-api-key", headers)

    def test_credential_and_route_errors_stop_before_network(self):
        for flags in (["--api-key-env", "MAPPER_TEST_KEY_THAT_DOES_NOT_EXIST"],
                      ["--api-key-env", "FIGMA_TOKEN"], ["--api-key-env", "bad-name"],
                      ["--port", "11434"], ["--adapter", "/tmp/demo.py"]):
            with self.subTest(flags=flags):
                self.cli(self.ai + ["--base-url", self.url] + flags, ok=False)
        self.cli(["--model", MODEL, "--base-url", self.url], ok=False)
        for option in ("--provider", "--api-key-env", "--response-model"):
            self.cli(self.ai + [option, "openai"], ok=False)
        self.assertFalse(self.requests)

    def test_unsafe_url_is_rejected_without_connecting(self):
        for url in ("http://external.invalid/v1", "http://127.0.0.1.evil.invalid/v1",
                    "https://user:secret@api.invalid/v1", self.url + "?token=test",
                    self.url + "#fragment", self.url + "../v1", self.url + "chat/completions",
                    "https://[::1", self.url + "\r\nX:test", "https://api.invalid:0/v1",
                    "http://127.0.0.1:bad/v1", "https://api.invalid\\@localhost/v1"):
            with self.subTest(url=url), patch("http.client.HTTPSConnection") as secure, \
                    patch("http.client.HTTPConnection") as clear:
                err = self.in_process(["--base-url", url], ok=False)
                self.assertIn("--base-url", err)
                self.assertNotIn("token=test", err)
                secure.assert_not_called()
                clear.assert_not_called()

    def test_no_retry_redirect_or_error_body_in_logs(self):
        for code in (301, 307, 401, 429, 503):
            with self.subTest(code=code):
                self.requests.clear()
                self.status = code
                message = self.cli(self.ai + ["--base-url", self.url, "--api-key-env",
                                              "TEST_PROVIDER_KEY"], ok=False)
                self.assertIn("planner", message)
                self.assertIn(str(code), message)
                self.assertEqual(len(self.requests), 1)

    def in_process(self, flags, ok):
        argv = ["run.py", *self.base, *self.ai, *flags]
        out, err = io.StringIO(), io.StringIO()
        with patch.dict(os.environ, ENV, clear=True), patch.object(sys, "argv", argv), \
                redirect_stdout(out), redirect_stderr(err):
            if ok:
                run.main()
            else:
                with self.assertRaises(SystemExit) as failure:
                    run.main()
                self.assertNotEqual(failure.exception.code, 0)
                self.assertFalse(self.dest.exists())
        self.assertNotIn(SECRET, out.getvalue() + err.getvalue())
        return json.loads(out.getvalue()) if ok else err.getvalue()

    def tls(self, factory, responses):
        conn = factory.return_value
        conn.getresponse.return_value.status = 200
        conn.getresponse.return_value.read.side_effect = [json.dumps(x).encode() for x in responses]
        return conn

    @patch("http.client.HTTPSConnection")
    def test_https_alias_requires_explicit_returned_model(self, factory):
        base = ["--base-url", "https://models.example.test:8443/api/paas/v4", "--api-key-env",
                "TEST_PROVIDER_KEY"]
        replies = [reply("openai", i, "reader-snapshot") for i in range(3)]
        conn = self.tls(factory, replies)
        self.assertIn("planner", self.in_process(base, ok=False))
        self.assertEqual(conn.request.call_count, 1)
        factory.reset_mock()
        self.tls(factory, replies)
        report = self.in_process(base + ["--response-model", "reader-snapshot"], ok=True)
        self.assertEqual(report["ai"]["response_model"], "reader-snapshot")
        self.assertEqual(report["ai"]["model"], MODEL)
        self.assertEqual(factory.call_count, 3)
        self.assertEqual(factory.call_args.args[:2], ("models.example.test", 8443))
        self.assertEqual(conn.request.call_args.args[:2], ("POST", "/api/paas/v4/chat/completions"))
        self.assertEqual(conn.close.call_count, 3)

    @patch("http.client.HTTPSConnection")
    def test_no_truncated_response_or_unexpected_tools(self, factory):
        for protocol, field in [("openai", "length"), ("openai", "tool_calls"),
                                ("anthropic", "max_tokens"), ("anthropic", "tool_use")]:
            with self.subTest(reason=field):
                r = reply(protocol, 0)
                if protocol == "anthropic":
                    r["stop_reason"] = field
                else:
                    r["choices"][0]["finish_reason"] = field
                self.tls(factory, [r])
                message = self.in_process(["--provider", protocol, "--base-url",
                                           "https://models.example.test/v1"], ok=False)
                self.assertIn("planner", message)

    @patch("http.client.HTTPSConnection")
    def test_secret_echo_is_rejected_and_never_written(self, factory):
        r = reply("openai", 0)
        r["choices"][0]["message"]["content"] = json.dumps({"queries": [SECRET]})
        self.tls(factory, [r])
        self.assertIn("planner", self.in_process(["--base-url", "https://api.example.test/v1",
                                                  "--api-key-env", "TEST_PROVIDER_KEY"], ok=False))

    def test_custom_adapter_can_receive_one_explicit_key(self):
        bridge = self.dest.parent / "bridge.py"
        bridge.write_text(
            "import json,os,sys\n"
            "r=json.load(sys.stdin)\n"
            "assert os.environ['MAPPER_API_KEY']==" + repr(SECRET) + "\n"
            "assert not {'TEST_PROVIDER_KEY','FIGMA_TOKEN','UNRELATED_KEY'}.intersection(os.environ)\n"
            "assert 'credential' not in json.dumps(r)\n"
            "x=" + repr(dict(zip(("planner","selector","generate"),ANSWERS))) + "\n"
            "print(json.dumps(dict(model=r['model'],result=x[r['stage']])))\n")
        report = self.cli(self.ai + ["--adapter", str(bridge), "--api-key-env", "TEST_PROVIDER_KEY"])
        self.assertEqual(report["ai"]["provider"], "adapter")
        self.assertEqual(report["generation"]["reused"], 1)
        self.assertFalse(self.requests)
