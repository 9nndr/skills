"""Offline checks for the published bilingual page. Run with python3 site/test_build.py."""
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit
import unittest

from build import PAGES, TARGET, build


class Structure(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.ids, self.anchors, self.images, self.sections, self.switches = [], [], {}, {}, []
        self.article = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "article":
            self.article = a["id"]
        if tag == "a":
            self.anchors.append((self.article, a["href"]))
            if "data-to" in a:
                self.switches.append((a["data-to"], a["href"]))
        if tag == "img":
            assert a["alt"].strip(), "An image is missing its description"
            self.images.setdefault(self.article, []).append(a["src"])
        if "data-section" in a:
            self.sections.setdefault(self.article, []).append(a["data-section"])

    def handle_endtag(self, tag):
        if tag == "article":
            self.article = None


class Showcase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = Structure(build())

    def test_committed_page_is_current(self):
        self.assertEqual(TARGET.read_bytes(), build().encode("utf-8"))

    def test_bilingual_section_pairs_and_controls(self):
        self.assertEqual(self.page.sections["en"], self.page.sections["zh"])
        self.assertIn("quick-start", self.page.sections["zh"])
        self.assertEqual(set(self.page.switches), {("en", "?lang=en#en"), ("zh", "?lang=zh#zh")})
        self.assertEqual(len(self.page.ids), len(set(self.page.ids)))

    def test_links_resolve_in_each_language(self):
        for lang, url in self.page.anchors:
            if url.startswith("#"):
                self.assertIn(unquote(url[1:]), self.page.ids)
                if lang:
                    self.assertTrue(url.startswith(f"#{lang}-"), url)
            elif not urlsplit(url).scheme and not url.startswith("?"):
                self.assertTrue((PAGES / unquote(urlsplit(url).path)).is_file(), url)
        for lang in ("en", "zh"):
            hrefs = [url for owner, url in self.page.anchors if owner == lang]
            self.assertIn(f"#{lang}-quick-start", hrefs)
            self.assertTrue(any("trail_atlas.xml#L229-L242" in url for url in hrefs))
            self.assertTrue(any(url.endswith("/ai-report.json") for url in hrefs))

    def test_real_localized_figures(self):
        self.assertEqual(self.page.images["zh"], ["trail-atlas/comparison.zh-CN.png", "model-settings-preview.png"])
        self.assertEqual(self.page.images["en"], ["trail-atlas/comparison.png", "model-settings-preview.en.png"])
        for images in self.page.images.values():
            for name in images:
                self.assertTrue((PAGES / name).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
        for a, b in zip(self.page.images["zh"], self.page.images["en"]):
            self.assertNotEqual((PAGES / a).read_bytes(), (PAGES / b).read_bytes())


if __name__ == "__main__":
    unittest.main()
