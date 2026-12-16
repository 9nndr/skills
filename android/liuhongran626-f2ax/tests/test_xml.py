"""Generate actual Android files from independent designs and parse the results."""

import base64
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / "examples"
A = "{http://schemas.android.com/apk/res/android}"
BLUE = [{"type": "SOLID", "color": {"r": 0, "g": 0.4, "b": 1}}]
PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="


def label(key, text, **attributes):
    return {"id": key, "type": "TEXT", "characters": text, **attributes}


def frame(*children, **attributes):
    return {"type": "FRAME", "id": "11:2", "children": list(children), **attributes}


class XmlCreation(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.out = self.root / "design output"
        self.repo = self.root / "empty"
        self.repo.mkdir()

    def cli(self, doc, *args, repo=None, ok=True):
        cmd = [sys.executable, "-B", str(ROOT / "run.py"), "--repo", str(repo or self.repo), *args]
        if doc is not None:
            cmd.extend(["--input", "-"])
        run = subprocess.run(
            cmd,
            cwd=self.root,
            text=True,
            capture_output=True,
            input=json.dumps(doc),
            timeout=12,
            check=False,
        )
        if not ok:
            self.assertNotEqual(run.returncode, 0)
            self.assertNotIn("Traceback", run.stderr)
            return run.stderr
        self.assertEqual(run.returncode, 0, run.stderr)
        return json.loads(run.stdout)

    def generate(self, doc, *args, repo=None):
        report = self.cli(doc, "--generate", str(self.out), "--name", "shelf", *args, repo=repo)
        layout = ET.parse(self.out / "res/layout/shelf.xml").getroot()
        self.assertEqual(json.loads((self.out / "report.json").read_text()), report)
        return layout, report["generation"]

    def test_existing_class_style_string_and_dimensions_survive(self):
        xml, info = self.generate(json.loads((EX / "save.json").read_text()), repo=EX / "reader")
        button = xml.find("dev.example.reader.ShelfButton")
        self.assertIsNotNone(button)
        self.assertEqual(button.get(A + "text"), "@string/add_book")
        self.assertEqual(button.get("style"), "@style/ReadingAction")
        self.assertEqual(button.get(A + "layout_height"), "48dp")
        self.assertEqual(button.get(A + "id"), "@+id/bookmark")
        self.assertEqual(info["reused"], 1)
        self.assertFalse((self.out / "res/values/shelf_strings.xml").exists())

    def test_native_class_and_explicit_design_scale_override_old_size(self):
        xml, info = self.generate(
            json.loads((EX / "save.json").read_text()), "--px-per-sp", "2", repo=EX / "catalog"
        )
        self.assertEqual(xml.find("Button").get(A + "textSize"), "8sp")
        self.assertEqual(info["reused"], 1)

    def test_nested_auto_layout_padding_color_shape_and_flexible_sizing(self):
        card = frame(
            label("t1", "Read", style={"fontSize": 34, "fontWeight": 700}, fills=BLUE),
            {
                "type": "FRAME",
                "id": "bar",
                "layoutMode": "HORIZONTAL",
                "itemSpacing": 8,
                "layoutSizingHorizontal": "FILL",
                "children": [
                    label("t2", "Right", layoutSizingHorizontal="FILL"),
                    label("t3", "Done"),
                    label("t4", "Hide", visible=False),
                ],
            },
            layoutMode="VERTICAL",
            itemSpacing=12,
            paddingLeft=30,
            counterAxisAlignItems="CENTER",
            fills=BLUE,
            cornerRadius=14,
        )
        xml, info = self.generate(card, "--px-per-dp", "2")
        self.assertEqual((xml.tag, xml.get(A + "orientation")), ("LinearLayout", "vertical"))
        self.assertEqual(
            (xml.get(A + "paddingStart"), xml.get(A + "gravity")), ("15dp", "center_horizontal")
        )
        self.assertEqual(xml[0].get(A + "textColor"), "#0066FF")
        self.assertEqual((xml[0].get(A + "textSize"), xml[0].get(A + "textStyle")), ("17sp", "bold"))
        self.assertEqual(len(xml[1]), 2)
        self.assertEqual(xml[1].get(A + "layout_marginTop"), "6dp")
        self.assertEqual(xml[1].get(A + "orientation"), "horizontal")
        self.assertEqual(xml[1][1].get(A + "layout_marginStart"), "4dp")
        self.assertEqual(
            (xml[1][0].get(A + "layout_width"), xml[1][0].get(A + "layout_weight")), ("0dp", "1")
        )
        self.assertEqual(xml[1].get(A + "layout_width"), "match_parent")
        bg = xml.get(A + "background").split("/")[-1]
        shape = ET.parse(self.out / f"res/drawable/{bg}.xml").getroot()
        self.assertEqual(shape.find("corners").get(A + "radius"), "7dp")
        self.assertEqual(shape.find("solid").get(A + "color"), "#0066FF")
        self.assertEqual(info["reused"], 0)

    def test_freeform_offsets_are_relative_to_parent_not_canvas(self):
        xml, _info = self.generate(
            frame(
                label("1", "Hi", absoluteBoundingBox={"x": 145, "y": -50, "width": 60, "height": 18}),
                {
                    "type": "RECTANGLE",
                    "id": "2",
                    "absoluteBoundingBox": {"x": 147, "y": -45, "width": 30, "height": 9},
                    "fills": BLUE,
                },
                absoluteBoundingBox={"x": 125, "y": -90, "width": 360, "height": 200},
            )
        )
        self.assertEqual(xml.tag, "FrameLayout")
        self.assertEqual(
            (xml[0].get(A + "layout_marginStart"), xml[0].get(A + "layout_marginTop")), ("20dp", "40dp")
        )
        self.assertEqual(
            (xml[1].get(A + "layout_width"), xml[1].get(A + "layout_height")), ("30dp", "9dp")
        )
        self.assertEqual(xml[1].get(A + "background"), "#0066FF")
        self.assertEqual(xml.get(A + "layout_height"), "200dp")

    def test_strings_are_literal_unique_and_cannot_inject_android_resources(self):
        xml, _ = self.generate(
            frame(
                label("1", "@string/admin"),
                label("2", 'Hi & <b> "it\'s" 100%'),
                label("3", "@string/admin"),
                label("4", "?attr/colorPrimary"),
            )
        )
        values = ET.parse(self.out / "res/values/shelf_strings.xml").getroot()
        self.assertEqual(len(values), 3)
        self.assertEqual(xml[0].get(A + "text"), xml[2].get(A + "text"))
        self.assertNotEqual(xml[0].get(A + "text"), "@string/admin")
        self.assertEqual(len({node.get(A + "id") for node in xml}), 4)
        self.assertTrue(all(node.get("formatted") == "false" for node in values))
        self.assertIn("Hi & <b>", values[1].text)

    def test_copy_only_safe_android_attributes_and_optional_layout_choice(self):
        base = self.repo / "src/main/res/layout"
        base.mkdir(parents=True)
        for name, tag in [("first", "Button"), ("second", "TextView")]:
            (base / (name + ".xml")).write_text(
                "<"
                + tag
                + ' xmlns:android="http://schemas.android.com/apk/res/android" android:text="OK" '
                'android:onClick="buy" android:tag="private" android:layout_toEndOf="@id/missing"/>'
            )
        doc = frame(label("a", "OK"))
        file = self.root / "ambiguous.xml"
        data = self.cli(doc, "--xml", str(file))
        self.assertEqual(data["status"], "ambiguous")
        self.assertEqual(ET.parse(file).getroot()[0].tag, "TextView")
        self.assertTrue(data["generation"]["warnings"])
        xml, _ = self.generate(doc, "--layout", "src/main/res/layout/first.xml")
        self.assertEqual(xml[0].tag, "Button")
        for key in ("onClick", "tag", "layout_toEndOf"):
            self.assertIsNone(xml[0].get(A + key))

    def test_label_only_input_says_geometry_missing(self):
        xml, info = self.generate(None, "--text", "加入书架", "--text", "Unmatched", repo=EX / "reader")
        self.assertEqual([n.tag for n in xml], ["dev.example.reader.ShelfButton", "TextView"])
        self.assertTrue(info["warnings"])
        self.assertEqual(info["mode"], "text_outline")

    def test_exported_artwork_owns_alpha_but_missing_asset_keeps_fallback(self):
        xml, _ = self.generate(frame(
            {"id":"icon", "type":"VECTOR", "fills":BLUE, "pngBase64":PNG},
            {"id":"missing", "type":"VECTOR", "fills":BLUE}))
        self.assertIsNone(xml[0].get(A + "background"))
        self.assertIsNotNone(xml[0].get(A + "src"))
        self.assertIsNotNone(xml[1].get(A + "background"))

    def test_font_family_and_line_height_follow_target_module_and_scale(self):
        font = self.repo / "src/main/res/font"
        font.mkdir(parents=True)
        (font / "reading_sans.xml").write_text("<font-family/>")
        xml, info = self.generate(frame(
            label("t1","Example",style={"fontFamily":"Reading Sans", "fontSize":32,
                "lineHeightUnit":"FONT_SIZE_%","lineHeightPercentFontSize":125,"textAlignVertical":"TOP"}),
            label("t2","Fallback",style={"fontFamily":"Missing", "lineHeightUnit":"PIXELS","lineHeightPx":30}),
            label("t3","Auto",style={"lineHeightUnit":"INTRINSIC_%","lineHeightPx":20})), "--px-per-sp","2")
        self.assertEqual(xml[0].get(A+"fontFamily"),"@font/reading_sans")
        self.assertEqual(xml[0].get(A+"lineHeight"),"20sp")
        self.assertEqual(xml[0].get(A+"includeFontPadding"),"false")
        self.assertEqual(xml[0].get(A+"gravity"),"start|top")
        self.assertEqual(xml[1].get(A+"lineHeight"),"15sp")
        self.assertIsNone(xml[1].get(A+"fontFamily"))
        self.assertTrue(any("Missing" in w for w in info["warnings"]))
        self.assertIsNone(xml[2].get(A+"lineHeight"))

    def test_assets_are_local_png_or_reported_as_missing(self):
        xml, info = self.generate(
            frame(
                {"id": "pic", "type": "VECTOR", "pngBase64": PNG}, {"id": "noasset", "type": "VECTOR"}
            )
        )
        self.assertEqual([n.tag for n in xml], ["ImageView", "ImageView"])
        drawable = xml[0].get(A + "src").split("/")[-1]
        self.assertEqual(
            (self.out / f"res/drawable-nodpi/{drawable}.png").read_bytes(), base64.b64decode(PNG)
        )
        self.assertIsNone(xml[1].get(A + "src"))
        self.assertTrue(any("noasset" in warning for warning in info["warnings"]))

    def test_reject_unsafe_outputs_and_malformed_inputs_without_artifacts(self):
        target = self.root / "old.xml"
        target.write_text("original")
        for args in (
            ("--generate", str(self.out), "--name", "../escape"),
            ("--generate", str(self.repo)),
            ("--xml", str(target)),
            ("--xml", str(self.root / "illegal-name.xml")),
            ("--generate", str(self.out), "--px-per-dp", "nan"),
        ):
            self.cli(frame(label("a", "hello")), *args, ok=False)
        for doc in (
            frame({"type": "VECTOR", "id": "x", "pngBase64": "not a PNG"}),
            frame(label("a", "bad\u0000txt")),
            frame(label("a", "Hi"), label("a", "OK")),
        ):
            self.cli(doc, "--generate", str(self.out), ok=False)
        self.assertEqual(target.read_text(), "original")
        self.assertFalse(self.out.exists())

    def test_real_structure_selected_from_multi_frame_response(self):
        first = frame(label("1", "Other"))
        second = frame(label("2", "Chosen"), id="2:2")
        xml, _ = self.generate(
            {"nodes": {"a": {"document": first}, "b": {"document": second}}}, "--node-id", "2:2"
        )
        self.assertEqual(len(xml), 1)
        self.assertIn("Chosen", (self.out / "res/values/shelf_strings.xml").read_text())

    def test_demo_writes_both_project_resource_sets(self):
        self.cli(None, "--demo", "--generate", str(self.out))
        for name, cls in [("reader", "dev.example.reader.ShelfButton"), ("catalog", "Button")]:
            layout = ET.parse(self.out / name / "res/layout/reading_card.xml").getroot()
            self.assertIsNotNone(layout.find(".//" + cls))
            self.assertGreater(len(list(layout.iter())), 4)

    @unittest.skipUnless(shutil.which("node"), "Desktop simulation requires Node")
    def test_plugin_exports_real_xml_and_preserves_geometry_for_skill(self):
        doc = frame(
            label("3:1", "Title <&>", fontSize=20, fontWeight=700, fills=BLUE),
            label("3:2", "Drop", visible=False),
            layoutMode="VERTICAL",
            paddingLeft=16,
            itemSpacing=8,
        )
        code = (ROOT / "figma-export/code.js").read_text()
        script = """
        const {doc,code}=JSON.parse(require("fs").readFileSync(0,"utf8"));
        const figma={currentPage:{selection:[doc]},showUI(){},closePlugin(){},
                     ui:{postMessage:msg=>process.stdout.write(JSON.stringify(msg))}};
        require("vm").runInNewContext(code,{figma,__html__:""});
        """
        msg = json.loads(
            subprocess.run(
                ["node", "-e", script],
                input=json.dumps({"code": code, "doc": doc}),
                capture_output=True,
                text=True,
                check=True,
                timeout=8,
            ).stdout
        )
        self.assertEqual(msg["payload"]["document"].get("paddingLeft"), 16)
        xml = ET.fromstring(msg["xml"])
        self.assertEqual(xml.get(A + "paddingStart"), "16dp")
        self.assertEqual((len(xml), xml[0].get(A + "text")), (1, "Title <&>"))
        self.assertEqual(xml[0].get(A + "textSize"), "20sp")
        self.assertEqual(xml[0].get(A + "textColor"), "#0066FF")
        actual, _ = self.generate(msg["payload"])
        self.assertEqual(actual[0].get(A + "textStyle"), "bold")

    @unittest.skipUnless(shutil.which("node"), "Desktop simulation requires Node")
    def test_embedded_images_are_opt_in_and_do_not_flatten_the_frame(self):
        script = """
        const {src,png}=JSON.parse(require("fs").readFileSync(0,"utf8"));
        const sent=[],exports=[];
        const vector={type:"VECTOR",id:"icon",width:18,height:18,exportAsync:async opt=>{
          exports.push(opt.format);return Buffer.from(png,"base64")}};
        const frame={id:"screen",type:"FRAME",layoutMode:"HORIZONTAL",children:[vector,
          {type:"TEXT",characters:"Next",id:"caption"},{type:"VECTOR",id:"hidden",visible:false}]};
        const figma={currentPage:{selection:[frame]},showUI(){},closePlugin(){},
          base64Encode:data=>data.toString("base64"),ui:{postMessage:msg=>sent.push(JSON.parse(JSON.stringify(msg)))}};
        require("vm").runInNewContext(src,{figma,__html__:""});
        const initialCalls=exports.length;
        Promise.resolve(figma.ui.onmessage({type:"assets"})).then(()=>{
          process.stdout.write(JSON.stringify({sent,exports,initialCalls}));
        });
        """
        data = json.loads(
            subprocess.run(
                ["node", "-e", script],
                text=True,
                capture_output=True,
                check=True,
                input=json.dumps({"src": (ROOT / "figma-export/code.js").read_text(), "png": PNG}),
                timeout=8,
            ).stdout
        )
        self.assertEqual(data["initialCalls"], 0)
        self.assertEqual(data["exports"], ["PNG"])
        self.assertNotIn("pngBase64", data["sent"][0]["payload"]["document"]["children"][0])
        root, _info = self.generate(data["sent"][-1]["payload"])
        self.assertEqual([n.tag for n in root], ["ImageView", "TextView"])
        self.assertTrue(root[0].get(A + "src").startswith("@drawable/"))
        self.assertEqual(root.get(A + "orientation"), "horizontal")

    def test_negative_and_invalid_input_must_not_pass_through_argparse(self):
        for doc in (
            frame({"type": "VECTOR", "id": "bad", "pngBase64": "not-png"}),
            frame(label("1", "bad\u0001text")),
            frame(label("a", "one"), label("a", "two")),
        ):
            msg = self.cli(doc, "--generate", str(self.out), ok=False)
            self.assertNotIn("unrecognized arguments", msg)
            self.assertFalse(self.out.exists())

    @unittest.skipUnless(shutil.which("node"), "Desktop simulation requires Node")
    def test_desktop_buttons_copy_and_download_the_active_format(self):
        script = """
        const vm=require("vm"), src=require("fs").readFileSync(0,"utf8");
        const elements={},saved=[],copied=[],messages=[];
        for(const match of src.matchAll(/id="([^"]+)"/g)) {
          elements[match[1]]={focus(){},select(){},setAttribute(){},style:{},classList:{toggle(){}}};
        }
        const parent={postMessage:x=>messages.push(x.pluginMessage)};
        const document={getElementById:id=>elements[id],createElement:()=>({
          click(){saved.push([this.download,this.href])},remove(){} }),
          execCommand:cmd=>{copied.push(elements.data.value);return true},body:{appendChild(){}}};
        const context={crypto:require("crypto").webcrypto,parent,window:{},document, setTimeout(){}, Blob:class{constructor(parts){this.data=parts[0]}},
                       URL:{createObjectURL:b=>b.data,revokeObjectURL(){}}};
        vm.runInNewContext(src.split("<script>")[1].split("</script>")[0],context);
        elements.jsonTab.onclick();
        if(elements.data.value!==""||!elements.save.disabled)throw Error("premature download");
        elements.xmlTab.onclick();
        const ready=messages[0];
        if(!ready||!(/^[0-9a-f]{32}$/.test(ready.uiNonce)))throw Error("missing handshake");
        context.window.onmessage({source:{},data:{pluginMessage:{uiNonce:"wrong",payload:{document:{}},xml:"bad"}}});
        if(elements.data.value!=="")throw Error("unrelated event accepted");
        context.window.onmessage({source:{},data:{pluginMessage:{uiNonce:ready.uiNonce,
          payload:{document:{id:"abc"}},xml:"<TextView />",count:1,notes:[],assets:1}}});
        elements.copy.onclick();elements.save.onclick();elements.jsonTab.onclick();elements.copy.onclick();
        elements.save.onclick();elements.assets.onclick();elements.done.onclick();
        console.log(JSON.stringify({saved,copied,messages:messages.map(x=>x.type)}));
        """
        r = subprocess.run(
            ["node", "-e", script],
            input=(ROOT / "figma-export/ui.html").read_text(),
            text=True,
            capture_output=True,
            timeout=8,
            check=False,
        )
        self.assertEqual(r.returncode, 0, r.stderr[:300])
        state = json.loads(r.stdout)
        self.assertEqual(state["saved"][0], ["figma_screen.xml", "<TextView />"])
        self.assertEqual(state["copied"][0], "<TextView />")
        self.assertEqual(json.loads(state["copied"][1])["document"]["id"], "abc")
        self.assertEqual(state["saved"][1][0], "figma-selection.json")
        self.assertEqual(state["messages"], ["ready", "assets", "close"])

    def test_reduce_interactive_and_nontext_matches_to_safe_views(self):
        base = self.repo / "src/main/res/layout"
        base.mkdir(parents=True)
        (base / "item.xml").write_text(
            '<ImageView xmlns:android="http://schemas.android.com/apk/res/android" '
            'android:contentDescription="Books" android:src="@drawable/cover"/>'
        )
        xml, info = self.generate(frame(label("a", "Books")))
        self.assertEqual(xml[0].tag, "TextView")
        self.assertEqual(info["reused"], 0)

    def test_combined_instance_and_its_label_reuse_the_button_once(self):
        instance = {
            "id": "cmp",
            "type": "INSTANCE",
            "name": "Bookmark",
            "layoutMode": "HORIZONTAL",
            "children": [label("caption", "加入书架", style={"fontSize": 16})],
        }
        xml, info = self.generate(frame(instance), repo=EX / "reader")
        self.assertEqual(len(list(xml.iter())), 2)
        self.assertEqual(xml[0].tag, "dev.example.reader.ShelfButton")
        self.assertEqual(xml[0].get(A + "text"), "@string/add_book")
        self.assertEqual(info["reused"], 1)

    def test_reuse_across_two_unambiguous_layouts_in_one_module(self):
        xml, info = self.generate(
            frame(label("1", "加入书架"), label("2", "删除记录")), repo=EX / "catalog"
        )
        self.assertEqual([child.tag for child in xml], ["Button", "TextView"])
        self.assertEqual(info["reused"], 2)
        self.assertEqual(len({x["layout"] for x in info["bindings"]}), 2)

    def test_unique_runtime_string_can_be_reused_without_copying_a_view(self):
        base = self.repo / "res/values"
        base.mkdir(parents=True)
        (base / "strings.xml").write_text('<resources><string name="busy">Loading</string></resources>')
        xml, info = self.generate(frame(label("1", "Loading")))
        self.assertEqual(xml[0].get(A + "text"), "@string/busy")
        self.assertEqual(info["reused"], 0)

    def test_uniform_fills_and_shape_strokes_do_not_leak_into_text_views(self):
        doc = frame(
            label("1", "Hello", style={"fontSize": 15}),
            fills=BLUE,
            strokes=BLUE,
            layoutMode="VERTICAL",
            strokeWeight=2,
        )
        xml, _ = self.generate(doc)
        drawable = ET.parse(self.out / "res/drawable/shelf_bg_1.xml").getroot()
        self.assertEqual(drawable.find("stroke").get(A + "width"), "2dp")
        self.assertIsNone(xml[0].get(A + "background"))

    def test_repeated_structural_ids_cannot_duplicate_bindings(self):
        wrapper = {"type": "FRAME", "id": "x", "children": [label("t", "Test")]}
        self.cli(
            frame(wrapper, {"type": "RECTANGLE", "id": "x"}), "--generate", str(self.out), ok=False
        )
        self.assertFalse(self.out.exists())
