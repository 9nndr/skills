import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
import threading
import unittest

from test_cli import EX, ANDROID, invoke


class LocalProvider(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        for mod, name, height in [("a", "primary", "48dp"), ("b", "secondary", "20dp")]:
            base = self.repo / mod / "src/main"
            (base / "res/layout").mkdir(parents=True)
            (base / "res/layout/item.xml").write_text(
                f'<Button {ANDROID} android:text="加入书架" android:id="@+id/{name}" '
                f'android:layout_height="{height}" android:tag="SECRET_TAG"/>')
            (base / "Main.kt").write_text('val layout = R.layout.item // SECRET_CODE')
        self.requests = []
        self.choice = 1
        test = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                test.requests.append((self.path, json.loads(self.rfile.read(int(self.headers["Content-Length"])))))
                content = json.dumps({"choice": test.choice})
                encoded = json.dumps({"choices": [{"message": {"content": content}}]}).encode()
                self.send_response(200)
                self.end_headers()
                self.wfile.write(encoded)

            def log_message(self, *args):
                pass

        server = HTTPServer(("127.0.0.1", 0), Handler)
        self.addCleanup(server.server_close)
        thread = threading.Thread(target=server.serve_forever, args=(0.02,), daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.shutdown)
        self.opts = ["--model", "local-test", "--port", str(server.server_port)]

    def test_optional_selection_is_bounded_and_does_not_include_source(self):
        r = invoke(self.repo, EX / "save.json", *self.opts)
        self.assertEqual(r["layout"], "b/src/main/res/layout/item.xml")
        self.assertEqual(r["mapping"][0]["props"]["layout_height"], "20dp")
        self.assertEqual(r["decision"], "local_model")
        self.assertEqual(len(self.requests), 1)
        url, req = self.requests[0]
        self.assertEqual(url, "/v1/chat/completions")
        self.assertEqual(req["model"], "local-test")
        sent = json.dumps(req)
        self.assertIn("48dp", sent)
        self.assertNotIn("SECRET_", sent)
        self.assertNotIn(str(self.repo), sent)

    def test_provider_cannot_invent_a_component(self):
        self.choice = 20
        self.assertIn("choice", invoke(self.repo, EX / "save.json", *self.opts, ok=False))

    def test_provider_can_abstain(self):
        self.choice = None
        r = invoke(self.repo, EX / "save.json", *self.opts)
        self.assertEqual(r["status"], "ambiguous")
        self.assertFalse(r["mapping"])

    def test_nontext_component_by_id(self):
        node = self.repo / "figma.json"
        node.write_text('{"id":"55:1","type":"INSTANCE","name":"Secondary"}')
        result = invoke(self.repo, node)
        self.assertEqual(result["layout"], "b/src/main/res/layout/item.xml")
        self.assertEqual(result["mapping"][0]["props"]["id"], "@+id/secondary")
        self.assertEqual(result["mapping"][0]["evidence"], "id")
        self.assertFalse(self.requests)

    def test_shared_layout_name_does_not_mix_owners(self):
        node = self.repo / "figma.json"
        node.write_text('{"id":"55:1","type":"INSTANCE","name":"Secondary"}')
        result = invoke(self.repo, node)
        self.assertEqual(result["references"], [{"file":"b/src/main/Main.kt","line":1}])
