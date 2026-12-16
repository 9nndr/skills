"""End-to-end behaviour through a real loopback HTTP transport and temporary adapters."""

import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
A = "{http://schemas.android.com/apk/res/android}"


class Multistage(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.tmp = Path(work.name)
        self.repo = self.tmp / "book app"
        base = self.repo / "src/main/res/layout"
        base.mkdir(parents=True)
        (base / "bottom_action.xml").write_text(
            '<dev.library.BookmarkButton xmlns:android="http://schemas.android.com/apk/res/android" '
            'android:id="@+id/bookmark" android:layout_width="wrap_content" android:layout_height="48dp" '
            'android:text="@string/save" android:textSize="16sp" android:tag="PRIVATE_TAG"/>'
        )
        (base / "undo.xml").write_text(
            '<Button xmlns:android="http://schemas.android.com/apk/res/android" '
            'android:id="@+id/undo" android:text="从书架移除" android:textSize="14sp"/>'
        )
        (base.parent / "values").mkdir()
        (base.parent / "values/strings.xml").write_text(
            '<resources><string name="save">加入书架</string></resources>'
        )
        (self.repo / "Reader.kt").write_text("val id = R.layout.bottom_action // PRIVATE_SOURCE")
        self.doc = {
            "type": "FRAME",
            "id": "design",
            "children": [
                {"type": "TEXT", "id": "11:8", "characters": "放入书架", "style": {"fontSize": 18}},
                {"type": "TEXT", "id": "11:9", "characters": "PRIVATE_HIDDEN", "visible": False},
            ],
        }
        self.out = self.tmp / "out"
        self.requests = []
        self.meta = {}
        self.binding = {
            "node": "11:8",
            "candidate": "C1",
            "properties": {"text": "design", "textSize": "design", "layout_height": "component"},
        }
        self.answers = [
            {"queries": ["bookmark", "书架"]},
            {"candidates": ["C1"]},
            {"bindings": [self.binding]},
        ]
        test = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                n = len(test.requests)
                test.requests.append(req)
                value = test.answers[n] if n < len(test.answers) else {}
                result = {
                    "choices": [{"message": {"content": json.dumps(value, ensure_ascii=False)}}],
                    **test.meta,
                }
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps(result).encode())

            def log_message(self, *args):
                pass

        server = HTTPServer(("127.0.0.1", 0), Handler)
        th = threading.Thread(target=server.serve_forever, args=(0.02,), daemon=True)
        th.start()
        self.addCleanup(server.server_close)
        self.addCleanup(th.join)
        self.addCleanup(server.shutdown)
        self.flags = ["--ai", "--model", "test-model", "--port", str(server.server_port)]

    def execute(self, flags=None, success=True):
        params = [
            sys.executable,
            "-B",
            str(ROOT / "run.py"),
            "--repo",
            str(self.repo),
            "--input",
            "-",
            "--generate",
            str(self.out),
        ]
        r = subprocess.run(
            params + (self.flags if flags is None else flags),
            cwd=self.tmp,
            env=dict(os.environ, HOME=str(self.tmp), USERPROFILE=str(self.tmp)),
            text=True,
            capture_output=True,
            input=json.dumps(self.doc),
            timeout=18,
            check=False,
        )
        if not success:
            self.assertNotEqual(r.returncode, 0)
            self.assertNotIn("Traceback", r.stderr)
            self.assertFalse(self.out.exists())
            return r.stderr
        self.assertEqual(r.returncode, 0, r.stderr)
        doc = json.loads(r.stdout)
        self.assertEqual(doc, json.loads((self.out / "report.json").read_text()))
        return doc, ET.parse(self.out / "res/layout/figma_screen.xml").getroot()[0]

    def test_model_retrieves_alias_and_changes_control_and_props(self):
        info, button = self.execute()
        self.assertEqual(info["decision"], "ai")
        self.assertEqual(
            [s["stage"] for s in info["ai"]["stages"]], ["planner", "selector", "generate"]
        )
        self.assertEqual(len(self.requests), 3)
        inputs = [json.loads(r["messages"][-1]["content"]) for r in self.requests]
        self.assertEqual(inputs[1]["candidates"][0]["class"], "BookmarkButton")
        self.assertEqual([r["id"] for r in inputs[2]["candidates"]], ["C1"])
        self.assertIn("Reader.kt", json.dumps(inputs[2]))
        self.assertNotIn("PRIVATE_", json.dumps(self.requests))
        self.assertNotIn(str(self.tmp), json.dumps(self.requests))
        self.assertEqual(button.tag, "dev.library.BookmarkButton")
        self.assertEqual(button.get(A + "textSize"), "18sp")
        self.assertEqual(button.get(A + "layout_height"), "48dp")
        self.assertNotEqual(button.get(A + "text"), "@string/save")
        self.assertIn("放入书架", (self.out / "res/values/figma_screen_strings.xml").read_text())
        self.assertEqual(info["generation"]["bindings"][0]["properties"], self.binding["properties"])

    def test_component_typography_can_be_chosen_independently(self):
        self.binding["properties"]["textSize"] = "component"
        info, button = self.execute()
        self.assertEqual(button.get(A + "textSize"), "16sp")
        self.assertEqual(info["generation"]["reused"], 1)

    def test_invalid_model_id_and_invented_property_cannot_write_xml(self):
        for k, v in [
            ("node", "bogus"),
            ("candidate", "C2"),
            ("properties", {"onClick": "inject"}),
            ("properties", {"text": "design", "textSize": "99sp"}),
            ("class", "Injected"),
            ("properties", {"text": "component"}),
            ("properties", {"text": "design", "textColor": "design"}),
        ]:
            with self.subTest(k=k, v=v):
                self.requests.clear()
                self.answers[2] = {"bindings": [dict(self.binding, **{k: v})]}
                self.assertIn("generate", self.execute(success=False))

    def test_abstention_cannot_silently_rebind_an_exact_label(self):
        self.doc["children"][0]["characters"] = "加入书架"
        self.answers[2] = {"bindings": []}
        result, view = self.execute()
        self.assertEqual(view.tag, "TextView")
        self.assertEqual(result["generation"]["reused"], 0)
        self.assertEqual(result["status"], "no_match")

    def test_empty_selection_ends_before_generation(self):
        self.answers[1] = {"candidates": []}
        result, _ = self.execute()
        self.assertEqual(len(self.requests), 2)
        self.assertEqual(result["ai"]["stop"], "no_selection")
        self.assertEqual(result["generation"]["reused"], 0)

    def test_invalid_selection_stops_without_billing_another_stage(self):
        self.answers[1] = {"candidates": ["C777"]}
        self.assertIn("selector", self.execute(success=False))
        self.assertEqual(len(self.requests), 2)

    def test_offline_default_does_not_contact_the_model(self):
        result, view = self.execute([])
        self.assertEqual(result["decision"], "rules")
        self.assertEqual(view.tag, "TextView")
        self.assertEqual(self.requests, [])

    def test_model_required_and_adapter_must_be_explicit(self):
        self.assertIn("--model", self.execute(["--ai"], False))
        self.assertIn("--ai", self.execute(["--adapter", "foo.py", "--model", "test"], False))
        self.assertEqual(self.requests, [])

    def test_stdin_bridge_keeps_response_metadata_and_drops_untrusted_code(self):
        bridge = self.tmp / "my adapter.py"
        flags = ["--ai", "--model", "test-model", "--adapter", str(bridge)]
        bridge.write_text(
            """import sys,json,os
req=json.load(sys.stdin)
assert not os.listdir('.')
assert 'FIGMA_TOKEN' not in os.environ
replies="""
            + repr(dict(zip(("planner", "selector", "generate"), self.answers)))
            + """
output={'model':req['model'],'result':replies[req['stage']],'usage':{'input_tokens':16,'output_tokens':6}}
print(json.dumps(output))
"""
        )
        result, view = self.execute(flags)
        self.assertEqual(result["ai"]["stages"][2]["usage"]["output_tokens"], 6)
        self.assertEqual(result["ai"]["provider"], "adapter")
        self.assertEqual(view.tag, "dev.library.BookmarkButton")
        self.assertEqual(self.requests, [])

    def test_wrong_adapter_model_cannot_claim_success(self):
        bridge = self.tmp / "bad.py"
        bridge.write_text("""print('{"model":"other","result":{"queries":["book"]}}')""")
        self.assertIn(
            "planner", self.execute(["--ai", "--model", "test-model", "--adapter", str(bridge)], False)
        )

    def test_error_does_not_dump_private_provider_output(self):
        bridge = self.tmp / "bad.py"
        bridge.write_text(
            'import sys\nprint("PRIVATE_STDERR",file=sys.stderr)\nprint("PRIVATE_STDOUT")\nsys.exit(1)'
        )
        message = self.execute(["--ai", "--model", "test-model", "--adapter", str(bridge)], False)
        self.assertIn("planner", message)
        self.assertNotIn("PRIVATE_", message)

    def test_wrong_loopback_identity_stops_before_selection(self):
        self.meta = {"model": "unexpected"}
        self.assertIn("planner", self.execute(success=False))
        self.assertEqual(len(self.requests), 1)

    def test_usage_on_loopback_is_reported_with_unrelated_metadata_removed(self):
        self.meta = {
            "model": "test-model",
            "usage": {"prompt_tokens": 121, "completion_tokens": 30, "extra": "DO_NOT_RETAIN"},
        }
        result, _ = self.execute()
        self.assertEqual(result["ai"]["stages"][0]["usage"], {"input_tokens": 121, "output_tokens": 30})
        self.assertNotIn("DO_NOT_RETAIN", json.dumps(result))

    def test_no_query_match_does_not_send_a_repository_dump(self):
        self.answers[0] = {"queries": ["impossible to find"]}
        result, view = self.execute()
        self.assertEqual(result["ai"]["stop"], "no_candidates")
        self.assertEqual(len(self.requests), 1)
        self.assertEqual(view.tag, "TextView")

    def test_manual_words_use_integer_positions_in_output(self):
        flags = [
            sys.executable,
            "-B",
            str(ROOT / "run.py"),
            "--repo",
            str(self.repo),
            "--text",
            "放入书架",
            *self.flags,
        ]
        self.answers[2] = {
            "bindings": [{"node": "1", "candidate": "C1", "properties": {"text": "design"}}]
        }
        out = json.loads(
            subprocess.run(
                flags, cwd=self.tmp, text=True, check=True, capture_output=True, timeout=15
            ).stdout
        )
        self.assertEqual(out["mapping"][0]["text_index"], 1)
        self.assertNotIn("figma_id", out["mapping"][0])

    def test_same_module_can_mix_layouts_but_cannot_repeat_a_control(self):
        self.doc["children"].append({"type": "TEXT", "id": "11:10", "characters": "撤出书架"})
        self.answers[1] = {"candidates": ["C1", "C2"]}
        self.answers[2]["bindings"].append(
            {"node": "11:10", "candidate": "C1", "properties": {"text": "design"}}
        )
        self.assertIn("generate", self.execute(success=False))
        self.requests.clear()
        self.answers[2]["bindings"][1]["candidate"] = "C2"
        info, _ = self.execute()
        self.assertEqual(len({m["layout"] for m in info["generation"]["bindings"]}), 2)
