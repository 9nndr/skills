# Finding a path when you do not already know it

This is the hard part. Read §1 before trying to be clever.

---

## 1. There is no Apple documentation search API

Four candidates were probed on 2026-08-06. All four failed `[verified]`:

| Attempt | Status | Body / note |
| :--- | :--- | :--- |
| `https://developer.apple.com/search/search_data.php?q=UIViewController` | **404** | 16 bytes: `File not found.` |
| `https://developer.apple.com/search/search.php?q=uiviewcontroller` | **404** | 16 bytes: `File not found.` |
| `https://developer.apple.com/search/api/?q=uiviewcontroller` | **404** | 83 KB HTML error page |
| `https://developer.apple.com/search/suggestions/?q=uiviewcontroller` | **404** | 83 KB HTML error page |
| `https://developer.apple.com/search/?q=UIViewController` | 200 | 107 KB, but **results are client-rendered** |

`search_data.php` is the endpoint most third-party tooling and older blog posts still reference. It is
gone. If a tool or a snippet tells you to call it, the tool is stale.

The `/search/?q=` page returns 200 and looks promising until you read it. Its DOM contains empty
containers — `answer-main`, `answer-sources`, `dynamic-response-container`, `filters-block`,
`results-container` — populated by JavaScript after load. The query term appears exactly once in the
HTML (echoed back in the form), and no result does. **Do not scrape it.**

So: no ranked search, no relevance, no natural-language query. What exists instead is a complete
per-framework symbol index you download and grep locally.

---

## 2. The index route — a downloadable symbol tree per framework

```
https://developer.apple.com/tutorials/data/index/<framework>
```

No `.json` suffix, and the framework name is **case-insensitive** — `index/ARKit`, `index/arkit` and
`index/ARkit` all returned 200 with an identical 603,496 bytes `[verified]`.

Shape `[verified]`:

```json
{
  "includedArchiveIdentifiers": [ … ],
  "interfaceLanguages": {
    "swift": [ { "title": "SwiftUI", "path": "/documentation/swiftui", "type": "module",
                 "children": [ … ] } ],
    "occ":   [ … ]
  },
  "schemaVersion": { "major": 0, "minor": 1, "patch": 0 }
}
```

One root node per language, `type: "module"`, with a recursive `children` tree. Node fields are
`title`, `path`, `type`, `children`. `type` is one of `module`, `collection`, `groupMarker`,
`article`, `sampleCode`, `class`, `struct`, `protocol`, `enum`, `method`, `property`, `init`,
`typealias`, and similar.

**`groupMarker` nodes have no `path`** — they are section headings inside the tree. Filter on
`.path` presence or you will emit them as results.

### The grep

```bash
FW=uikit
TERM=viewDidLoad

curl -s "https://developer.apple.com/tutorials/data/index/$FW" -o "/tmp/idx-$FW.json"

jq -r --arg t "$TERM" '
  [ .interfaceLanguages.swift[]
    | recurse(.children[]?)
    | select(.path? and (.title | test($t; "i")))
    | "\(.type)\t\(.title)\t\(.path)" ]
  | unique | .[]' "/tmp/idx-$FW.json"
```

Real output `[verified]`:

```
method	func viewDidLoad()	/documentation/uikit/uiviewcontroller/viewdidload()
```

Then append `.json` to that `path` under `/tutorials/data` and fetch it — see `endpoints.md` §2.

### Titles carry the whole declaration — do not anchor your regex

This is the trap. For methods and properties, `title` is the **full signature**, not the bare name:

```
method	func toolbarMinimizationSafeAreaAdjustment(ToolbarMinimizationSafeAreaAdjustment, for: ToolbarPlacement...) -> some View
property	static let automatic: ToolbarMinimizationSafeAreaAdjustment
property	let safeAreaInsets: EdgeInsets
```

So `test("^viewDid"; "i")` matches **nothing** in the UIKit index — the title starts with `func `
`[verified]`. Use unanchored substrings. If you want a bare-name match, anchor after the keyword:

```bash
jq -r --arg t "viewDidLoad" '
  [ .interfaceLanguages.swift[] | recurse(.children[]?)
    | select(.path? and (.title | test("(^|[ .])" + $t + "\\("; "i")))
    | "\(.type)\t\(.title)\t\(.path)" ] | unique | .[]' /tmp/idx-uikit.json
```

Types (`class`, `struct`, `protocol`, `enum`) do use the bare name as the title, so those match
directly.

### Sizes — this is why you never read an index into context

| Framework | `index/` size |
| :--- | :--- |
| `swiftui` | 1.3 MB |
| `arkit` | 0.6 MB |
| `uikit` | **4.8 MB** |
| `foundation` | **6.6 MB** |

`jq` over the 4.8 MB UIKit index takes ~0.3 s `[verified]`. Write it to a file, query it, and let the
file go — never `cat` it, never paste it into a prompt, and cache it if you expect several lookups in
the same framework.

### No index for the HIG

```bash
$ curl -s "https://developer.apple.com/tutorials/data/index/human-interface-guidelines"
{"interfaceLanguages":{},"schemaVersion":{"major":0,"minor":1,"patch":0}}
```

200, 73 bytes, empty `[verified]`. HIG discovery goes through the topic tree instead — see
`policy-and-hig.md` §2.

---

## 3. Which framework? `technologies.json`

When you do not know which framework owns a symbol, enumerate them first.

```bash
curl -s https://developer.apple.com/tutorials/data/documentation/technologies.json -o /tmp/tech.json
```

200, 270,454 bytes `[verified]`. Two usable views:

**Grouped**, from `sections[0]` (`kind: "technologies"`):

```bash
jq -r '.sections[0].groups[] | .name + " (" + (.technologies|length|tostring) + ")"' /tmp/tech.json
```

```
App Frameworks (49)      Media (49)                    Design (1)
App Services (128)       Release Notes (7)             Technology Overviews (1)
Developer Tools (26)     System (85)                   Sample Code (1)
Graphics and Games (35)  Web (21)
```

Each entry has `title`, `tags` (e.g. `["Accessibility","App Frameworks","Text"]`), `languages`, and
a `destination.identifier` you resolve against `.references`.

**Flat list of framework landing pages** — 390 of them `[verified]`:

```bash
jq -r '.references | to_entries[]
       | select(.value.url? and (.value.url | test("^/documentation/[a-zA-Z0-9-]+$")))
       | .value.title + "\t" + .value.url' /tmp/tech.json | sort
```

```
ARKit	/documentation/ARKit
AVFAudio	/documentation/AVFAudio
AVFoundation	/documentation/AVFoundation
Accelerate	/documentation/Accelerate
Accessibility	/documentation/Accessibility
…
```

Grep that list for a plausible owner, then run the §2 index grep against it.

---

## 4. Walking down instead — `topicSections`

Cheaper than an index when you are already on a nearby page, and the only route for articles and
collections, which the index lists but does not organise usefully.

```bash
curl -s "$BASE/documentation/swiftui.json" -o /tmp/sw.json
jq -r '.references as $r
       | .topicSections[]
       | "### " + .title,
         (.identifiers[] | "  " + ($r[.].title // .) + "  →  " + ($r[.].url // "?"))' /tmp/sw.json
```

Real output `[verified]`:

```
### Essentials
  Adopting Liquid Glass  →  /documentation/TechnologyOverviews/adopting-liquid-glass
  SwiftUI updates  →  /documentation/Updates/SwiftUI
  Landmarks: Building an app with Liquid Glass  →  /documentation/swiftui/landmarks-building-an-app-with-liquid-glass
### App structure
  App organization  →  /documentation/swiftui/app-organization
  Scenes  →  /documentation/swiftui/scenes
  Windows  →  /documentation/swiftui/windows
  Navigation  →  /documentation/swiftui/navigation
  …
```

Each `.references` entry also carries an `abstract`, so you can pick a child by its one-line summary
rather than by name alone:

```bash
jq -r '.references as $r | .topicSections[] | .identifiers[]
       | ($r[.].title // .) + " — " + ([$r[.].abstract[]?.text] | join(""))' /tmp/sw.json
```

Note the capitalisation in those URLs (`/TechnologyOverviews/`, `/Updates/`). Fetch them verbatim —
the server does not care about case (`endpoints.md` §2).

---

## 5. Order of operations

1. Know the URL? → convert and fetch. Done.
2. Know the framework? → `index/<framework>`, grep, fetch the hit.
3. Know neither? → `technologies.json` to pick a framework, then step 2.
4. On a nearby page? → `topicSections` on it or on its parent.
5. Still nothing? → say so and say what you tried. **Do not guess sibling slugs** — a wrong slug and
   a nonexistent API return the identical 404 (`endpoints.md` §3), so guessing manufactures false
   negatives that read like findings.
