#!/usr/bin/env python3
"""Turn raw emulator screenshots into captioned 1080×1920 store images.

Each raw shot is scaled into a rounded "phone" with a soft shadow below a caption, on the brand
colour (or a dark background for shots listed under "dark"). Play accepts these: 9:16, sides
between 320 and 3840 px, long side no more than twice the short side.

    python3 frame_screenshots.py --raw RAW_DIR --out OUT_DIR --captions captions.json

captions.json:
    {
      "font": "app/src/main/res/font/nunito.ttf",
      "background": "#1B6B3A", "caption": "#FFFFFF",
      "dark_background": "#0F1510", "dark_caption": "#A6F2B5",
      "shots": [ {"raw": "scoreboard", "caption": "Tap to score.\\nWatch the lead change.", "dark": false}, ... ]
    }
Output files are numbered 1.png, 2.png, … in the order of "shots" — the order Play shows them.
Needs Pillow (pip install pillow).
"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

WIDTH, HEIGHT = 1080, 1920


def rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def load_font(path: str, size: int, weight: int) -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(path, size)
    try:
        font.set_variation_by_axes([weight])  # variable fonts such as Nunito[wght]
    except (OSError, ValueError):
        pass  # static font: use as is
    return font


def frame(raw: Image.Image, caption: str, font: ImageFont.FreeTypeFont, bg, fg, border) -> Image.Image:
    canvas = Image.new("RGB", (WIDTH, HEIGHT), bg)
    draw = ImageDraw.Draw(canvas)
    y = 110
    for line in caption.split("\n"):
        width = draw.textlength(line, font=font)
        draw.text(((WIDTH - width) / 2, y), line, font=font, fill=fg)
        y += int(font.size * 1.23)

    # The phone runs slightly off the bottom edge, which reads as "more below".
    top = y + 60
    scale = (HEIGHT - top + 140) / raw.height
    w, h = int(raw.width * scale), int(raw.height * scale)
    shot = raw.convert("RGB").resize((w, h), Image.LANCZOS)
    x = (WIDTH - w) // 2
    radius = 56

    shadow = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle([x, top + 18, x + w, top + 18 + h], radius, fill=(0, 0, 0, 110))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), shadow.filter(ImageFilter.GaussianBlur(28))).convert("RGB")

    edge = Image.new("RGB", (w + 12, h + 12), border)
    edge_mask = Image.new("L", edge.size, 0)
    ImageDraw.Draw(edge_mask).rounded_rectangle([0, 0, w + 12, h + 12], radius + 6, fill=255)
    canvas.paste(edge, (x - 6, top - 6), edge_mask)

    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w, h], radius, fill=255)
    canvas.paste(shot, (x, top), mask)
    return canvas


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--raw", required=True, type=Path, help="folder with raw screenshots (<name>.png)")
    parser.add_argument("--out", required=True, type=Path, help="folder for the numbered store images")
    parser.add_argument("--captions", required=True, type=Path, help="captions.json")
    args = parser.parse_args()

    config = json.loads(args.captions.read_text())
    font = load_font(config["font"], 78, 850)
    args.out.mkdir(parents=True, exist_ok=True)

    for index, shot in enumerate(config["shots"], start=1):
        dark = shot.get("dark", False)
        raw = Image.open(args.raw / f"{shot['raw']}.png")
        image = frame(
            raw,
            shot["caption"],
            font,
            bg=rgb(config["dark_background"] if dark else config["background"]),
            fg=rgb(config["dark_caption"] if dark else config["caption"]),
            border=(60, 70, 62) if dark else (255, 255, 255),
        )
        target = args.out / f"{index}.png"
        image.save(target)
        print(f"{target}  ←  {shot['raw']}.png")


if __name__ == "__main__":
    main()
