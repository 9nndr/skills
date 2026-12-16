"""Public surface checks from an unrelated working directory, with no real credentials."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
READER = ROOT / "examples/reader"
URL = "https://www.figma.com/design/Project9/Sample?node-id=1-1&t=remove_me"


class FirstUse(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home), PYTHONUTF8="1")
        for key in ("FIGMA_TOKEN", "FIGMA_ACCESS_TOKEN", "FIGMA_TOKEN_FILE", "PYTHONPATH"):
            self.env.pop(key, None)

    def command(self, *args, ok=True, cwd=READER, data=None, script=ROOT / "run.py"):
        r = subprocess.run([sys.executable, "-B", str(script), *args], input=data,
                           cwd=cwd, text=True, capture_output=True, env=self.env, timeout=15)
        if ok:
            self.assertEqual(r.returncode, 0, r.stderr)
            return r.stdout
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("Traceback", r.stderr)
        return r.stderr

    def test_demo_from_empty_directory(self):
        d = json.loads(self.command("--demo", cwd=self.home))
        self.assertEqual([x["status"] for x in d["examples"]], ["matched","matched","no_match"])
        self.assertEqual([x["class"] for x in d["examples"][:2]], ["dev.example.reader.ShelfButton","Button"])
        self.assertEqual(d["examples"][1]["delta_px"], -2)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_text_input_has_no_fake_figma_anchor(self):
        data = json.loads(self.command("--text","加入书架","--text","明天提醒我"))
        self.assertEqual(data["status"],"partial")
        self.assertEqual(data["input_source"],"manual_text")
        self.assertEqual(data["mapping"][0]["text_index"],1)
        self.assertNotIn("figma_id",data["mapping"][0])
        self.assertEqual(data["unmapped"],[2])
        self.assertEqual(data["checks"],[])
        self.assertIn("text",self.command("--text"," ",ok=False))

    def test_reject_malformed_or_hidden_remote_data(self):
        self.assertIn("children",self.command("--input","-",data='{"type":"FRAME","children":"bad"}',ok=False))
        data = self.command("--input","-",data='{"type":"FRAME","id":"t","children":[{"type":"TEXT","id":"a","opacity":0,"characters":"加入书架"}]}')
        self.assertEqual(json.loads(data)["status"],"no_match")

    def test_install_into_empty_home_then_move_download(self):
        unpacked = self.home / "unpacked repo-main"
        shutil.copytree(ROOT, unpacked, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        (unpacked / ".env").write_text("SECRET")
        (unpacked / "personal.aar").write_bytes(b"x")
        (unpacked / "examples/secret.json").write_text("SECRET")
        script = unpacked / "install.py"
        message = self.command(script=script)
        self.assertIn("$f2ax", message)
        target = self.home / ".agents/skills/f2ax"
        self.assertIn("\nname: f2ax\n", (target / "SKILL.md").read_text())
        self.assertIn("$f2ax", (target / "agents/openai.yaml").read_text())
        manifest = json.loads((target / "figma-export/manifest.json").read_text())
        self.assertTrue(manifest["name"].startswith("F2AX"))
        self.assertEqual(manifest["id"], "figma-android-mapper-local")
        for readme, suffix in (("README.md", ""), ("README.en.md", ".en")):
            guide = (target / readme).read_text()
            preview = f"docs/model-settings-preview{suffix}.png"
            full = f"docs/model-settings{suffix}.png"
            self.assertTrue(any(line.startswith("![") and line.endswith(f"]({preview})") for line in guide.splitlines()))
            self.assertIn(f"]({full})", guide)
            for asset in (preview, full):
                self.assertTrue((target / asset).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
            self.assertIn(manifest["name"], guide)
            self.assertIn("$f2ax ", guide)
            self.assertNotIn("$figma-android-mapper", guide)
        self.assertTrue((target / "references/figma.md").is_file())
        self.assertEqual(json.loads(self.command("--prepare-figma", URL,
                      script=target / "run.py"))["nodeId"], "1:1")
        self.assertFalse((target / ".env").exists())
        self.assertFalse((target / "personal.aar").exists())
        self.assertFalse((target / "examples/secret.json").exists())
        self.command(script=script)
        unpacked.rename(self.home / "moved")
        self.assertIn("ShelfButton", self.command("--demo", script=target / "run.py"))
        (target / "run.py").write_text("local change")
        self.command(script=self.home / "moved/install.py", ok=False)
        self.assertEqual((target / "run.py").read_text(), "local change")

    def test_local_stdin_defaults_to_current_android_project(self):
        result = self.command("--input", "-", "--node-id", "1:1",
                              data=(ROOT / "examples/save.json").read_text())
        self.assertEqual(json.loads(result)["mapping"][0]["props"]["textSize"], "16sp")

    def test_metadata_branch_and_id(self):
        result = json.loads(self.command("--prepare-figma",
            "https://figma.com/design/main8/branch/alternate4/File?node-id=I1-2%3B3-4&t=remove_me",
            cwd=self.home))
        self.assertEqual((result["fileKey"], result["nodeId"]), ("alternate4","I1:2;3:4"))
        self.assertNotIn("remove_me", json.dumps(result))
        self.assertIn("code",result)

    def test_requires_node_and_rejects_misdirected_links(self):
        for bad in ["https://figma.com.example.com/design/Q/X?node-id=1-2",
                    "https://x@figma.com/design/Q/X?node-id=1-2",
                    "https://figma.com:8443/design/Q/X?node-id=1-2",
                    "http://figma.com/design/Q/X?node-id=1-2",
                    "https://figma.com/design/Q/X?node-id=1-2&node-id=3-4",
                    "https://figma.com/design/Q/X?node-id=1-2%27%3Balert(2)",
                    "https://figma.com/design/Q/branch/?node-id=1-2",
                    "https://figma.com/design/Q/X?node-id=0-0",
                    "https://figma.com/board/Q/X?node-id=1-2"]:
            with self.subTest(link=bad):
                msg = self.command("--prepare-figma", bad, ok=False)
                self.assertIn("Figma",msg)
                self.assertNotIn("alert(2)", msg)
        self.assertIn("node-id", self.command("--figma", "https://figma.com/design/Key/File",ok=False))
        parsed = json.loads(self.command("--prepare-figma","https://www.figma.com/file/aB/File",
                                         "--node-id","2:76"))
        self.assertEqual(parsed["nodeId"],"2:76")

    def test_missing_credentials_and_conflicting_id(self):
        for flag in ("--input","--figma"):
            error = self.command(flag,URL,ok=False)
            self.assertIn("FIGMA_TOKEN",error)
            self.assertNotIn("remove_me",error)
        self.assertIn("node-id", self.command("--figma",URL,"--node-id","1:2",ok=False))
        self.assertIn("terminal", self.command("--figma", URL, "--ask-token", data="",ok=False))
        self.assertIn("existing", self.command("--figma", URL, "--out", str(READER.parent / "save.json"),ok=False))
        self.assertIn("layout", self.command("--figma", URL, cwd=self.home, ok=False))

    @unittest.skipUnless(shutil.which("node"), "Optional JS harness needs Node")
    def test_connector_reads_only_requested_node_and_hides_invisible_text(self):
        config = json.loads(self.command("--prepare-figma", URL))
        js = """
        const {code, doc}=JSON.parse(require("fs").readFileSync(0,"utf8"));
        const read = new (Object.getPrototypeOf(async () => {}).constructor)("figma", code);
        const figma = Object.freeze({getNodeByIdAsync:async id=>{
          if(id!=="1:1") throw Error("wrong node");
          return doc;
        }});
        read(figma).then(result=>process.stdout.write(JSON.stringify(result)));
        """
        doc = json.loads((ROOT / "examples/save.json").read_text())["nodes"]["1:1"]["document"]
        doc["children"][0]["fontSize"] = 16
        del doc["children"][0]["style"]
        raw = subprocess.run(["node","-e",js],input=json.dumps({"doc":doc,"code":config["code"]}),
                             text=True,capture_output=True,check=True,timeout=8).stdout
        self.assertNotIn("删除记录", raw)
        matched = json.loads(self.command("--input","-","--node-id",config["nodeId"],
                                          "--px-per-sp","1",data=raw))
        self.assertEqual(matched["mapping"][0]["class"],"dev.example.reader.ShelfButton")
        self.assertEqual(matched["checks"][0]["status"],"equal")

    @unittest.skipUnless(shutil.which("node"), "Optional export harness needs Node")
    def test_desktop_exporter_selection_and_hidden_layer(self):
        plugin = ROOT / "figma-export"
        manifest = json.loads((plugin / "manifest.json").read_text())
        self.assertEqual(manifest["networkAccess"]["allowedDomains"], ["none"])
        src = (plugin / manifest["main"]).read_text()
        doc = json.loads((ROOT / "examples/save.json").read_text())["nodes"]["1:1"]["document"]
        doc["children"][0]["fontSize"] = 16
        js = """
        const {src, doc}=JSON.parse(require("fs").readFileSync(0,"utf8"));
        const output = {};
        const figma = {currentPage:{selection:[doc]}, showUI:()=>{},
                       ui:{postMessage:x=>Object.assign(output,x)},closePlugin:()=>{}};
        require("vm").runInNewContext(src, {figma,__html__:""});
        process.stdout.write(JSON.stringify(output));
        """
        out = subprocess.run(["node","-e",js],text=True,capture_output=True,check=True,
                             input=json.dumps({"src":src,"doc":doc}),timeout=8).stdout
        payload = json.loads(out)["payload"]
        self.assertNotIn("删除记录",json.dumps(payload,ensure_ascii=False))
        result = json.loads(self.command("--input","-",data=json.dumps(payload)))
        self.assertEqual(result["mapping"][0]["figma_id"], "1:2")
        self.assertEqual(result["checks"][0]["design_px"], 16)
