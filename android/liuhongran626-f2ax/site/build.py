"""Render the two repository READMEs as a static, bilingual GitHub Pages site."""
import argparse
import re
import sys
from html import escape
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "docs"
TARGET = PAGES / "index.html"
REPO = "https://github.com/liuhongran626/F2AX"
DOCS = {"zh": "README.md", "en": "README.en.md"}
MD = MarkdownIt("commonmark", {"html": False}).enable("table")


def parse(filename):
    raw = (ROOT / filename).read_text(encoding="utf-8")
    body, count = re.subn(r"<!-- repo-nav -->.*?<!-- /repo-nav -->\n", "", raw, flags=re.S)
    if count != 1:
        raise ValueError(f"{filename} needs one repository language navigation block")
    return MD.parse(body)


def headings(tokens):
    return [(t, tokens[i + 1].content) for i, t in enumerate(tokens) if t.type == "heading_open"]


def slug(label):
    return re.sub(r"\s+", "-", re.sub(r"[^\w\s-]", "", label.lower())).strip("-")


def destination(url, lang, anchors, image=False):
    parts = urlsplit(url)
    if parts.scheme or parts.netloc:
        if parts.scheme != "https" or not parts.netloc:
            raise ValueError(f"Unexpected external URL: {url}")
        return url
    if not parts.path:
        return f"#{lang}-{anchors[unquote(parts.fragment)]}"
    target = (ROOT / unquote(parts.path)).resolve()
    if not target.is_relative_to(ROOT) or not target.exists():
        raise ValueError(f"Missing or out-of-tree README link: {url}")
    if target.is_relative_to(PAGES):
        link = quote(target.relative_to(PAGES).as_posix())
    elif image:
        raise ValueError(f"Showcase images must be published under docs/: {url}")
    else:
        kind = "tree" if target.is_dir() else "blob"
        link = f"{REPO}/{kind}/main/{quote(target.relative_to(ROOT).as_posix())}"
    return link + ("?" + parts.query if parts.query else "") + ("#" + parts.fragment if parts.fragment else "")


def render_article(lang, tokens, canonical):
    local = headings(tokens)
    if [t.tag for t, _ in local] != [rank for rank, _ in canonical]:
        raise ValueError("Keep the translated section headings in the same order")
    anchors = {slug(label): key for (_, label), (_, key) in zip(local, canonical)}
    if len(anchors) != len(local):
        raise ValueError("Duplicate heading")
    contents = []
    for (t, label), (_, key) in zip(local, canonical):
        t.attrSet("id", f"{lang}-{key}")
        t.attrSet("data-section", key)
        if t.tag == "h2":
            contents.append(f'<a href="#{lang}-{key}">{escape(label)}</a>')

    def rewrite(items):
        for t in items:
            if t.type in ("image", "link_open"):
                attr = "src" if t.type == "image" else "href"
                t.attrSet(attr, destination(t.attrGet(attr), lang, anchors, t.type == "image"))
                if t.type == "image":
                    t.attrSet("decoding", "async")
            rewrite(t.children or [])
    rewrite(tokens)
    starts = [i for i, t in enumerate(tokens) if t.type == "heading_open" and t.tag == "h2"]
    blocks = [tokens[a:b] for a, b in zip(starts, starts[1:] + [len(tokens)])]
    # The first example figure doubles as the hero. Its alt text and file come from the active README.
    example = blocks[0]
    n = next(i for i, t in enumerate(example) if t.type == "inline" and t.children and t.children[0].type == "image")
    picture = example[n].children[0]
    if example[n - 1].type != "paragraph_open" or example[n + 1].type != "paragraph_close" or len(example[n].children) != 1:
        raise ValueError("The lead comparison image needs its own paragraph")
    del example[n - 1:n + 2]
    render = lambda ts: MD.renderer.render(ts, MD.options, {})
    half = f'<figure class="comparison"><a href="{escape(picture.attrGet("src"), quote=True)}">{render([picture])}</a></figure>'
    intro_tokens = tokens[:starts[0]]
    if intro_tokens[-3].type != "paragraph_open" or intro_tokens[-2].type != "inline":
        raise ValueError("Expected a hero navigation paragraph before the first example")
    intro_tokens[-3].attrSet("class", "actions")
    for t in intro_tokens[-2].children:
        if t.type == "text" and t.content.strip() == "·":
            t.content = ""
    intro = f'<div class="opening"><header class="intro">{render(intro_tokens)}</header>{half}</div>'
    sections = ''.join('<section class="chapter">' + render(b) + '</section>' for b in blocks)
    label = "本页内容" if lang == "zh" else "On this page"
    toc = f'<nav class="contents" aria-label="{label}"><b>{label}</b>{"".join(contents)}</nav>'
    return f'<article id="{lang}" lang="{"zh-CN" if lang == "zh" else "en"}">{intro}<div class="manual">{toc}<div class="chapters">{sections}</div></div></article>'


def build():
    docs = {k: parse(v) for k, v in DOCS.items()}
    canonical = [(t.tag, "top" if t.tag == "h1" else slug(label)) for t, label in headings(docs["en"])]
    if len(set(key for _, key in canonical)) != len(canonical):
        raise ValueError("English headings must form unique section IDs")
    articles = "\n".join(render_article(k, ts, canonical) for k, ts in docs.items())
    template = (ROOT / "site" / "template.html").read_text(encoding="utf-8")
    if template.count("<!-- ARTICLES -->") != 1:
        raise ValueError("Missing article template slot")
    return template.replace("<!-- ARTICLES -->", articles)


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--check", action="store_true", help="Fail if the published HTML is stale.")
    check = args.parse_args().check
    output = build().encode("utf-8")
    if check:
        if not TARGET.is_file() or TARGET.read_bytes() != output:
            sys.exit("docs/index.html is out of date. Run python3 site/build.py.")
        print("docs/index.html matches both READMEs.")
    else:
        TARGET.write_bytes(output)
        print("Generated docs/index.html")
