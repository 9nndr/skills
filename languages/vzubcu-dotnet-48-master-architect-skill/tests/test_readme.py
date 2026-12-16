"""Keep the README's local navigation and vector assets valid."""
import re
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SVG = "{http://www.w3.org/2000/svg}"

class ReadmeTests(unittest.TestCase):
    def setUp(self):
        self.readme = (ROOT / "README.md").read_text(encoding="utf-8")

    def test_relative_links_and_navigation(self):
        prose = re.sub(r"(?ms)^ *\x60{3}.*?^ *\x60{3}[^\n]*", "", self.readme)
        anchors = {
            re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
            for title in re.findall(r"^#{1,6} (.+)$", prose, re.M)
        }
        links = re.findall(r"\]\(([^)\s]+)\)", prose)
        links += re.findall(r'(?:href|src)="([^"]+)"', prose)
        for link in links:
            with self.subTest(link=link):
                url = urlsplit(link)
                if url.scheme or url.netloc:
                    continue
                if url.path:
                    path = (ROOT / unquote(url.path)).resolve()
                    self.assertTrue(path.is_relative_to(ROOT))
                    self.assertTrue(path.exists(), str(path))
                elif url.fragment:
                    self.assertIn(unquote(url.fragment), anchors)

    def test_vector_assets_are_self_contained(self):
        images = set(re.findall(r"docs/images/[\w-]+\.svg", self.readme))
        self.assertEqual(images, {
            "docs/images/hero-banner.svg",
            "docs/images/supported-stack.svg",
            "docs/images/workflow.svg",
        })
        for image in images:
            with self.subTest(image=image):
                path = ROOT / image
                self.assertLess(path.stat().st_size, 30_000)
                root = ET.parse(path).getroot()
                self.assertEqual(root.tag, SVG + "svg")
                self.assertEqual(root.get("width"), "1200")
                self.assertIsNotNone(root.get("viewBox"))
                self.assertTrue(root.findtext(SVG + "title"))
                self.assertTrue(root.findtext(SVG + "desc"))
                for element in root.iter():
                    self.assertNotIn(element.tag, {SVG + "script", SVG + "foreignObject", SVG + "image"})
                    for key, value in element.attrib.items():
                        self.assertFalse(key.lower().startswith("on"))
                        if key.rsplit("}", 1)[-1] == "href":
                            self.assertTrue(value.startswith("#"))

if __name__ == "__main__":
    unittest.main()
