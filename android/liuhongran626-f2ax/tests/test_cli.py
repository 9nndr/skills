"""Exercise the real CLI against independent, hand-written Android fixtures."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / "examples"
ANDROID = 'xmlns:android="http://schemas.android.com/apk/res/android"'


def invoke(repo, data=None, *args, ok=True):
    cmd = [sys.executable, "-B", str(ROOT / "run.py"), "--repo", str(repo), *args]
    if data is not None:
        cmd += ["--input", str(data)]
    result = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True)
    if ok and result.returncode:
        raise AssertionError(result.stderr)
    if not ok:
        assert result.returncode != 0, result.stdout
        return result.stderr
    return json.loads(result.stdout)


class Mapping(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.repo = self.root / "arbitrary project"
        self.repo.mkdir()

    def write(self, path, value):
        target = self.repo / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(value, encoding="utf-8")
        return target

    def layout(self, module, text="加入书架", name="sheet", attr=""):
        return self.write(f"{module}/src/main/res/layout/{name}.xml",
                          f'<Button {ANDROID} android:text="{text}" {attr}/>')

    def test_same_design_different_repositories(self):
        reader = invoke(EX / "reader", EX / "save.json")
        catalog = invoke(EX / "catalog", EX / "save.json")
        for item in (reader, catalog):
            self.assertEqual(item["status"], "matched")
            self.assertEqual([n["figma_id"] for n in item["mapping"]], ["1:2"])
        a, b = reader["mapping"][0], catalog["mapping"][0]
        self.assertEqual((a["class"], b["class"]), ("dev.example.reader.ShelfButton", "Button"))
        self.assertEqual((a["props"]["textSize"], b["props"]["textSize"]), ("16sp", "14sp"))
        self.assertEqual(a["props"]["text"], "加入书架")
        self.assertTrue(reader["references"][0]["file"].endswith("ReadingScreen.kt"))
        self.assertTrue(catalog["references"][0]["file"].endswith("Footer.java"))
        self.assertEqual(catalog["layout"], "products/feature/src/main/res/layout/footer.xml")

    def test_font_comparison_requires_explicit_scale(self):
        no_scale = invoke(EX / "reader", EX / "save.json")
        self.assertEqual(no_scale["checks"][0]["status"], "unverified")
        reader = invoke(EX / "reader", EX / "save.json", "--px-per-sp", "1")
        catalog = invoke(EX / "catalog", EX / "save.json", "--px-per-sp", "1")
        self.assertEqual(reader["checks"][0]["status"], "equal")
        self.assertEqual(catalog["checks"][0], {
            "figma_id": "1:2", "property": "textSize", "design_px": 16, "android": "14sp",
            "status": "different", "delta_px": -2})
        scaled = invoke(EX / "reader", EX / "save.json", "--px-per-sp", "2")
        self.assertEqual(scaled["checks"][0]["delta_px"], 16)
        self.assertIn("scale", invoke(EX / "reader", EX / "save.json", "--px-per-sp", "nan", ok=False))

    def test_font_standard_region_and_unresolved_android_attribute(self):
        region = self.root / "region.json"
        region.write_text(json.dumps({"nodes":{"nodeType":"text","id":"x","characters":"加入书架",
                                                "styles":{"fontSize":"16px"}}}))
        self.layout("simple", attr='android:textSize="?attr/size"')
        data = invoke(self.repo, region, "--px-per-sp", "1")
        self.assertEqual(data["checks"][0]["status"], "unverified")
        self.assertEqual(data["checks"][0]["android"], "?attr/size")

    def test_module_can_be_the_project_root(self):
        data = invoke(EX / "reader" / "library", EX / "save.json")
        self.assertEqual(data["layout"], "src/main/res/layout/reading_bar.xml")
        self.assertEqual(data["mapping"][0]["props"]["textSize"], "16sp")

    def test_unknown_text_has_no_match(self):
        data = invoke(EX / "reader", EX / "unknown.json")
        self.assertEqual((data["status"], data["mapping"]), ("no_match", []))

    def test_no_arbitrary_selection_across_modules(self):
        self.layout("first")
        self.layout("second")
        data = invoke(self.repo, EX / "save.json")
        self.assertEqual(data["status"], "ambiguous")
        self.assertEqual(len(data["candidates"]), 2)
        self.assertFalse(data["mapping"])

    def test_runtime_label_references_do_not_claim_a_view_binding(self):
        self.layout("books", "Open")
        self.write("books/src/main/res/values/strings.xml",
                   "<resources><string name='action'>加入书架</string></resources>")
        self.write("books/src/main/kotlin/Bar.kt",
                   "// R.string.action\nval option = item(R.string.action)\n")
        data = invoke(self.repo, EX / "save.json")
        self.assertEqual(data["status"], "no_match")
        self.assertEqual(data["mapping"], [])
        self.assertEqual(data["resource_evidence"], [
            {"key":"@string/action", "text":"加入书架", "module":"books", "references":[
                {"file":"books/src/main/kotlin/Bar.kt","line":2}]}])

    def test_tied_labels_report_distinct_widget_evidence(self):
        self.layout("books", attr='android:id="@+id/primary" android:textSize="16sp"')
        self.layout("books", name="footer", attr='android:id="@+id/secondary" android:textSize="12sp"')
        r = invoke(self.repo, EX / "save.json")
        self.assertEqual(r["status"], "ambiguous")
        self.assertEqual({hit["id"] for c in r["candidates"] for hit in c["controls"]},
                         {"@+id/primary", "@+id/secondary"})
        self.assertEqual({c["controls"][0]["textSize"] for c in r["candidates"]}, {"16sp","12sp"})

    def test_resources_follow_target_module_and_ignore_generated_files(self):
        self.layout("feature", "@string/add")
        self.write("feature/src/main/res/values/strings.xml",
                   "<resources><string name='add'>加入书架</string></resources>")
        self.layout("other", "@string/add")
        self.write("other/src/main/res/values/strings.xml",
                   "<resources><string name='add'>购买</string></resources>")
        self.layout("build/generated")
        outside = self.root / "elsewhere.xml"
        outside.write_text(f'<Button {ANDROID} android:text="加入书架"/>')
        (self.repo / "feature/src/main/res/layout/link.xml").symlink_to(outside)
        self.write("feature/src/main/res/layout/bad.xml", "<not-xml")
        check = invoke(self.repo, None, "--check")
        self.assertEqual(check["layouts"], 2)
        self.assertEqual(check["invalid_xml"], 1)
        self.assertEqual(invoke(self.repo, EX / "save.json")["layout"],
                         "feature/src/main/res/layout/sheet.xml")

    def test_file_node_selection_and_no_hidden_text(self):
        fig = self.root / "file.json"
        fig.write_text(json.dumps({"document": {"id":"0:0", "type":"DOCUMENT", "children":[
            {"id":"8:1","type":"TEXT","characters":"加入书架"},
            {"id":"8:2","type":"TEXT","characters":"删除记录"}]}}))
        data = invoke(EX / "catalog", fig, "--node-id", "8:2")
        self.assertEqual(data["layout"], "products/feature/src/main/res/layout/remove.xml")
        self.assertIn("node", invoke(EX / "catalog", fig, "--node-id", "99:0", ok=False).lower())

    def test_chinese_localization_and_explicit_library(self):
        self.layout("widget", "@string/add", attr='android:textSize="@dimen/caption"')
        self.write("widget/src/main/res/values-zh/strings.xml",
                   "<resources><string name='add'>加入书架</string></resources>")
        self.write("widget/src/main/res/values/strings.xml",
                   "<resources><string name='add'>Add to library</string></resources>")
        aar = self.root / "external.aar"
        with ZipFile(aar, "w") as archive:
            archive.writestr("res/values/values.xml",
                             "<resources><dimen name='caption'>15sp</dimen></resources>")
            archive.writestr("classes.jar", b"not executable")
        data = invoke(self.repo, EX / "save.json", "--locale", "zh", "--aar", str(aar))
        self.assertEqual(data["mapping"][0]["props"]["textSize"], "15sp")
        self.assertEqual(invoke(self.repo, EX / "save.json")["status"], "no_match")

    def test_duplicate_labels_remain_unbound(self):
        self.write("f/src/main/res/layout/options.xml",
                   f'<LinearLayout {ANDROID}><Button android:text="加入书架"/>'
                   '<TextView android:text="加入书架"/></LinearLayout>')
        data = invoke(self.repo, EX / "save.json")
        self.assertEqual(data["status"], "ambiguous")
        self.assertEqual(data["mapping"], [])

    def test_lock_output_and_project_check(self):
        self.assertIn("layout", invoke(self.repo, None, "--check", ok=False).lower())
        dest = self.root / "existing.json"
        dest.write_text("keep")
        invoke(EX / "reader", EX / "save.json", "--out", str(dest), ok=False)
        self.assertEqual(dest.read_text(), "keep")

    def test_multiple_texts_and_missing_node(self):
        self.write("f/src/main/res/layout/options.xml",
                   f'<LinearLayout {ANDROID}><Button android:text="加入书架"/>'
                   '<TextView android:text="删除记录"/></LinearLayout>')
        self.layout("distractor")
        fig = self.root / "design.json"
        fig.write_text(json.dumps({"nodes":{"type":"FRAME","id":"4","children":[
            {"type":"TEXT","id":str(i),"characters":text}
            for i,text in enumerate(["加入书架","删除记录","尚未实现"])]}}))
        data = invoke(self.repo, fig)
        self.assertEqual(data["status"], "partial")
        self.assertEqual([node["class"] for node in data["mapping"]], ["Button", "TextView"])
        self.assertEqual(data["unmapped"], ["2"])
