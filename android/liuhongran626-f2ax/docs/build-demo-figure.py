"""Regenerate the README comparison from the public fixture and offline XML outputs."""
import json
import subprocess
import sys
import tempfile
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
A = "{http://schemas.android.com/apk/res/android}"
design = json.loads((ROOT / "examples/reading_card.json").read_text())
title, description, actions = design["children"]
progress, save = actions["children"]

def color(node):
    rgb = node["fills"][0]["color"]
    return "#" + "".join(f"{round(rgb[k] * 255):02x}" for k in "rgb")

parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 354" role="img" aria-labelledby="title desc">',
         '<title id="title">One Figma selection in two Android projects</title>',
         '<desc id="desc">Illustration of the reading card from the public Figma JSON and selected attributes from both generated XML layouts.</desc>']

def rect(x, y, w, h, fill, r=0, stroke="none"):
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}"/>')

def label(x, y, value, size=16, fill="#182b40", weight=400, mono=False):
    family = "ui-monospace,Menlo,Consolas,monospace" if mono else "system-ui,-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif"
    parts.append(f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" fill="{fill}">{escape(value)}</text>')

rect(0, 0, 1000, 354, "#ffffff", 14, "#d8e0e8")
label(30, 42, "Design input", 24, weight=650)
label(450, 42, "Generated Android XML", 24, weight=650)
label(30, 71, "reading_card.json", 15, "#51667b", mono=True)
label(450, 71, "Selected lines from each project’s layout", 15, "#51667b")
rect(30, 112, 346, 171, color(design), design["cornerRadius"])
label(50, 155, title["characters"], title["style"]["fontSize"], color(title), 700)
label(50, 190, description["characters"], description["style"]["fontSize"], color(description))
label(50, 233, progress["characters"], progress["style"]["fontSize"])
label(290, 233, save["characters"], save["style"]["fontSize"])
label(30, 318, "Selection preview from the sample JSON", 14, "#51667b")
parts.append('<path d="M390 194h42m-8-8 8 8-8 8" fill="none" stroke="#657b90" stroke-width="2"/>')
with tempfile.TemporaryDirectory() as tmp:
    demo = Path(tmp) / "demo"
    subprocess.run([sys.executable, "-B", str(ROOT / "run.py"), "--demo", "--generate", str(demo)],
                   check=True, stdout=subprocess.DEVNULL)
    for i, (project, attr) in enumerate((("reader", "style"), ("catalog", A + "textSize"))):
        tree = ET.parse(demo / project / "res/layout/reading_card.xml")
        button, = [n for n in tree.iter() if n.tag.endswith("Button")]
        y = 90 + i * 126
        rect(450, y, 521, 114, "#14283d", 10)
        label(470, y+25, project.upper(), 13, "#87ddd4", 700)
        label(470, y+52, "<" + button.tag, 17, "#ffffff", 550, True)
        for j, key in enumerate((A+"id", attr)):
            k = key.replace(A, "android:")
            label(486, y+76+j*21, f'{k}="{button.attrib[key]}"', 15, "#dce7f0", mono=True)
parts.append("</svg>")
(ROOT / "docs/demo-comparison.svg").write_text("\n".join(parts)+"\n", encoding="utf-8")
