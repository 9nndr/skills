# WWDC sessions and sample code

---

## 1. WWDC session pages are server-rendered — no JSON needed

Unlike `/documentation/`, `developer.apple.com/videos/…` returns real text on a plain fetch
`[verified]`, 2026-08-06:

| URL | Status | HTML | Text |
| :--- | :--- | :--- | :--- |
| `https://developer.apple.com/videos/` | 200 | 161 KB | 5,261 |
| `https://developer.apple.com/videos/wwdc2025/` | 200 | 393 KB | 8,304 |
| `https://developer.apple.com/videos/play/wwdc2025/219/` | 200 | 157 KB | **25,680** |

The 25 KB on a session page is the summary, the chapter list, the linked resources, **and the full
transcript** — all in the HTML `[verified]`. From session 219:

```
Summary  Transcript
Meet Liquid Glass
Liquid Glass unifies Apple platform design language while providing a more dynamic and expressive
user experience. Get to know the design principles of Liquid Glass, explore its core optical and
physical properties, and learn where to use it and why.
Chapters
0:00 - Introduction   1:29 - Dynamics   6:00 - Adaptivity   10:31 - Principles   18:53 - Next steps
Resources
Adopting Liquid Glass · Human Interface Guidelines · Human Interface Guidelines: Materials
```

URL shape: `https://developer.apple.com/videos/play/wwdc<year>/<session-id>/`. The session id is a
short number (`219`), not a slug — get it from the year listing page rather than guessing.

```bash
# find sessions by topic on a year page
curl -s https://developer.apple.com/videos/wwdc2025/ -o /tmp/wwdc.html
python3 - <<'EOF'
import re
h = open('/tmp/wwdc.html', encoding='utf-8', errors='replace').read()
for m in re.finditer(r'href="(/videos/play/wwdc\d+/\d+/?)"[^>]*>(.*?)</a>', h, re.S):
    title = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', m.group(2))).strip()
    if title:
        print(f"{m.group(1)}\t{title}")
EOF
```

Real output `[verified]` — note the duration is glued to the title, so strip a leading `\d+:\d+` if
you want a clean name:

```
/videos/play/wwdc2025/101/	92:26 Keynote
/videos/play/wwdc2025/365/	2:08 New things on the way from Apple
/videos/play/wwdc2025/102/	57:53 Platforms State of the Union
/videos/play/wwdc2025/112/	57:53 Platforms State of the Union (ASL)
```

ASL variants are separate session ids with the same title. De-duplicate on `(ASL)` before counting.

Then pull one session's text:

```bash
curl -s https://developer.apple.com/videos/play/wwdc2025/219/ -o /tmp/s.html
python3 - <<'EOF'
import re
h = open('/tmp/s.html', encoding='utf-8', errors='replace').read()
b = re.sub(r'<script.*?</script>', '', h, flags=re.S)
b = re.sub(r'<style.*?</style>',  '', b, flags=re.S)
print(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', b)).strip())
EOF
```

`[unverified]` — the exact DOM classes wrapping individual transcript sentences. The strip-to-text
approach above works and does not depend on them; a class-based selector would.

**Weight this source correctly.** A WWDC transcript is a presenter talking, not a specification. It is
excellent for intent, rationale, and migration advice, and it is the wrong citation for a version
number, a limit, or a required key — use the documentation JSON for those. A session is also frozen at
its year: a 2023 session describing an API that changed in 2025 is a historical record.

`.m3u8` references appear in the page for the video stream `[verified]`. Do not fetch video — the
transcript carries the content at a fraction of the cost.

---

## 2. Sample code — finding the download URL

A sample-code page is `kind: "article"` with `metadata.roleHeading == "Sample Code"` and an extra
top-level key, `sampleCodeDownload` `[verified]`:

```bash
BASE=https://developer.apple.com/tutorials/data
curl -s "$BASE/documentation/swiftui/landmarks-building-an-app-with-liquid-glass.json" -o /tmp/sc.json
# 200, 32,118 B

jq -r '.sampleCodeDownload' /tmp/sc.json
```

```json
{
  "kind": "sampleDownload",
  "action": {
    "type": "reference",
    "identifier": "a88428e6793e/LandmarksBuildingAnAppWithLiquidGlass.zip",
    "overridingTitle": "Download",
    "isActive": true
  }
}
```

The `identifier` is a key into `.references`, which holds the real URL. Resolve it in one step:

```bash
jq -r '.references[.sampleCodeDownload.action.identifier].url' /tmp/sc.json
```

```
https://docs-assets.developer.apple.com/published/a88428e6793e/LandmarksBuildingAnAppWithLiquidGlass.zip
```

`[verified]` — the discovery works. Or scan any page for downloadable assets:

```bash
jq -r '.references | to_entries[]
       | select(.value.url? and (.value.url | test("\\.zip$")))
       | .key + " -> " + .value.url' /tmp/sc.json
```

### The asset host is blocked here

```bash
$ curl -sS -o /dev/null -w '%{http_code}\n' "https://docs-assets.developer.apple.com/published/a88428e6793e/LandmarksBuildingAnAppWithLiquidGlass.zip"
curl: (56) CONNECT tunnel failed, response 403
000
```

`[verified as blocked in this environment]`. This is the agent proxy's allowlist refusing the host, not
Apple refusing the request — a `403` on the `CONNECT` tunnel, before any HTTP request reached Apple. It
may work fine elsewhere. **Do not report a sample as unavailable on the strength of this** — report
the URL, say the host was not reachable from here, and mark the download `[unverified]`.

`docs-assets.developer.apple.com` also serves the images referenced in documentation and HIG pages, so
expect the same failure on any `.png`/`.jpg` reference. The text of a page is unaffected — it comes
from `developer.apple.com`, which does resolve.

### Finding samples in the first place

They are typed in the framework index (`search.md` §2):

```bash
curl -s https://developer.apple.com/tutorials/data/index/swiftui -o /tmp/idx-swiftui.json
jq -r '[ .interfaceLanguages.swift[] | recurse(.children[]?)
         | select(.type=="sampleCode") | "\(.title)\t\(.path)" ] | unique | .[]' /tmp/idx-swiftui.json
```

```
Add rich graphics to your SwiftUI app	/documentation/swiftui/add-rich-graphics-to-your-swiftui-app
Adopting drag and drop using SwiftUI	/documentation/swiftui/adopting-drag-and-drop-using-swiftui
Backyard Birds: Building an app with SwiftData and widgets	/documentation/swiftui/backyard-birds-sample
Bringing multiple windows to your SwiftUI app	/documentation/swiftui/bringing-multiple-windows-to-your-swiftui-app
…
```

`technologies.json` also carries a **Sample Code** group in `sections[0].groups`, whose single entry is
the *Sample Code Library* landing page `[verified]`.
