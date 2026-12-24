# Editorial deck template

A six-panel iPhone 6.9" stage (6 x 1320 by 2868 px) for the `editorial-store-screenshots` skill. Copy this folder
into your app's assets repo and change it there.

| File | What it holds |
| --- | --- |
| `deck.html` | Layout: palette, panels, phones, lifted cards. Open it as `deck.html?lang=en`. |
| `deck-data.js` | Headlines per language and crop boxes in capture pixels. |
| `captures/<lang>/` | Your real captures, 1320 x 2868. The four in `captures/en/` are labelled placeholders. |
| `render.sh` | Renders the stage per language and slices it into `exports/<lang>/01.png` and on. |
| `seams.sh` | Prints every phone and card's margins against its panel and fails if one sits too close to an edge. |

```bash
./seams.sh en     # check the seams first
./render.sh en de # then render; exports/<lang>/ gets the panels, strip.png and search-thumb.png
```

Needs Chrome or Chromium (set `CHROME=/path/to/chrome` if it is not found) and ImageMagick 7 (`magick`).

The panel count lives in `--n` at the top of `deck.html`. Change it together with the `panels` array.
