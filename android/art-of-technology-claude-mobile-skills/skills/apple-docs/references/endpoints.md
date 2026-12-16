# The endpoints, and what each one actually returned

Every row was fetched from this environment on **2026-08-06**. Status and response size are recorded
as observed, not as expected.

```bash
BASE=https://developer.apple.com/tutorials/data
```

---

## 1. Which Apple paths are server-rendered, and which are JavaScript shells

Measured by stripping `<script>`/`<style>` and tags and counting the remaining visible characters.

| URL | Status | HTML | Visible text | Verdict |
| :--- | :--- | :--- | :--- | :--- |
| `/app-store/review/guidelines/` | 200 | 238 KB | **96,583 chars** | Plain fetch `[verified]` |
| `/help/app-store-connect/reference/app-information/screenshot-specifications/` | 200 | 391 KB | **33,160** | Plain fetch `[verified]` |
| `/app-store/app-privacy-details/` | 200 | 133 KB | **21,160** | Plain fetch `[verified]` |
| `/news/upcoming-requirements/` | 200 | 136 KB | **9,821** | Plain fetch `[verified]` |
| `/support/third-party-SDK-requirements/` | 200 | 110 KB | **6,133** | Plain fetch `[verified]` |
| `/videos/play/wwdc2025/219/` | 200 | 157 KB | **25,680** | Plain fetch `[verified]` |
| `/videos/wwdc2025/` | 200 | 393 KB | **8,304** | Plain fetch `[verified]` |
| `/documentation/swiftui/view` | 200 | 17.1 KB | **151** | **JS shell — use JSON** `[verified]` |
| `/documentation/technologyoverviews/adopting-liquid-glass` | 200 | 17.1 KB | **168** | **JS shell — use JSON** `[verified]` |
| `/design/human-interface-guidelines/app-icons` | 200 | 17.1 KB | **156** | **JS shell — use JSON** `[verified]` |

The 151 characters on a shell page are, in full:

```
View | Apple Developer Documentation This page requires JavaScript.
Please turn on JavaScript in your browser and refresh the page to view its content.
```

A 200 is therefore not evidence that a fetch succeeded. **Check for content, not for status.**

---

## 2. The mapping rule

Insert `/tutorials/data` before the path, and append `.json`.

```
https://developer.apple.com/documentation/uikit/uiviewcontroller/viewwillappear(_:)
https://developer.apple.com/tutorials/data/documentation/uikit/uiviewcontroller/viewwillappear(_:).json
                            ^^^^^^^^^^^^^^^                                            ^^^^^
```

The same rule applies to `/design/human-interface-guidelines/…`:

```
https://developer.apple.com/design/human-interface-guidelines/app-icons
https://developer.apple.com/tutorials/data/design/human-interface-guidelines/app-icons.json
```

Parentheses and colons in Swift selector slugs are **not** escaped — `viewwillappear(_:).json`
works as-is `[verified]`. Quote the URL in a shell so `(` and `)` are not interpreted.

### Verified cases

| What | Path after `$BASE/` | Status | Size |
| :--- | :--- | :--- | :--- |
| Method on a UIKit class | `documentation/uikit/uiviewcontroller/viewdidload().json` | **200** | 17,917 B |
| Method with a parameter | `documentation/uikit/uiviewcontroller/viewwillappear(_:).json` | **200** | — |
| SwiftUI view modifier | `documentation/swiftui/view/onappear(perform:).json` | **200** | 9,048 B |
| Class landing page | `documentation/uikit/uiviewcontroller.json` | **200** | 326,567 B |
| Framework landing page | `documentation/swiftui.json` | **200** | 38,913 B |
| Framework landing page | `documentation/uikit.json` | **200** | 58,611 B |
| Article | `documentation/technologyoverviews/adopting-liquid-glass.json` | **200** | 146,995 B |
| Sample code | `documentation/swiftui/landmarks-building-an-app-with-liquid-glass.json` | **200** | 32,118 B |
| HIG page | `design/human-interface-guidelines/app-icons.json` | **200** | 48,491 B |
| HIG root | `design/human-interface-guidelines.json` | **200** | 31,104 B |
| HIG section | `design/human-interface-guidelines/foundations.json` | **200** | 32,750 B |
| All frameworks | `documentation/technologies.json` | **200** | 270,454 B |
| Framework symbol index | `index/swiftui` | **200** | 1,345,032 B |
| Framework symbol index | `index/uikit` | **200** | 4,854,411 B |
| Framework symbol index | `index/foundation` | **200** | 6,654,229 B |

All returned `application/json; charset=utf-8`.

### Paths are case-insensitive

`[verified]` — these two returned 200 with **identical** sizes:

```bash
curl -s -o /dev/null -w '%{http_code} %{size_download}\n' "$BASE/documentation/UIKit/UIViewController.json"
curl -s -o /dev/null -w '%{http_code} %{size_download}\n' "$BASE/documentation/uikit/uiviewcontroller.json"
```

Same for `documentation/SwiftUI.json` vs `documentation/swiftui.json`, and for
`documentation/TechnologyOverviews/adopting-liquid-glass.json` (200, 146,995 B) vs its all-lowercase
form (200, 146,995 B).

This matters because `references[].url` values inside the JSON **preserve capitalisation** — you
will see `/documentation/TechnologyOverviews/adopting-liquid-glass` and
`/documentation/Updates/SwiftUI` in topic lists. Append `.json` and fetch them verbatim; no
lowercasing step is needed. (`../../app-store-review/references/refresh-sources.md` says to lowercase.
That works, but it is stricter than the server requires.)

---

## 3. 404 behaviour

```bash
$ curl -s -o /dev/null -w '%{http_code} %{size_download} %{content_type}\n' \
    "$BASE/documentation/nosuchframeworkxyz.json"
404 15658 text/html; charset=utf-8

$ curl -s -o /dev/null -w '%{http_code} %{size_download} %{content_type}\n' \
    "$BASE/documentation/swiftui/view/nosuchmember.json"
404 15658 text/html; charset=utf-8
```

Two consequences `[verified]`:

1. **A 404 returns an HTML error page, not JSON.** Piping a 404 into `jq` gives a parse error, not an
   empty result. Always check the status:

   ```bash
   fetch() {
     code=$(curl -s -o /tmp/doc.json -w '%{http_code}' "$1")
     [ "$code" = 200 ] || { echo "HTTP $code for $1" >&2; return 1; }
     cat /tmp/doc.json
   }
   ```

2. **A 404 means the slug is wrong far more often than it means the symbol is gone.** Both a bogus
   framework and a bogus member of a real type give the same 15,658-byte page, so the response
   cannot distinguish them. Resolve the real path via `search.md` before concluding an API does not
   exist.

---

## 4. Objective-C variants

`?language=objc` is **ignored** `[verified]` — the response is byte-identical:

```bash
$ curl -s -o /dev/null -w '%{size_download}\n' "$BASE/documentation/uikit/uiviewcontroller/viewdidload().json"
17917
$ curl -s -o /dev/null -w '%{size_download}\n' "$BASE/documentation/uikit/uiviewcontroller/viewdidload().json?language=objc"
17917
```

Both languages ship in one document. Two keys carry it:

- `variants` — one entry per interface language, each with `traits[].interfaceLanguage` (`swift`,
  `occ`) and the `paths` that serve it. On `viewDidLoad()` both variants point at the **same** path.
- `variantOverrides` — an array of JSON Patch documents. Each has `traits` (e.g.
  `[{"interfaceLanguage":"occ"}]`) and a `patch` array of RFC 6902 operations, e.g.
  `{"op":"replace","path":"/identifier/interfaceLanguage"}`.

```bash
# see which languages a page covers
jq -r '.variants[] | (.traits[].interfaceLanguage) + " -> " + (.paths|join(","))' /tmp/doc.json

# what the Obj-C rendering would change
jq -r '.variantOverrides[] | (.traits|tostring) + ": " + ([.patch[].path]|join(", "))' /tmp/doc.json
```

The default document body is the **Swift** rendering. To get the Objective-C form you have to apply
the patch yourself — the server will not do it. For most lookups the Swift declaration plus
`metadata.externalID` (e.g. `c:objc(cs)UIViewController(im)viewDidLoad`) is enough to identify the
Obj-C selector without applying anything.

---

## 5. Reproduce the whole table

```bash
BASE=https://developer.apple.com/tutorials/data
for p in \
  "documentation/swiftui.json" \
  "documentation/uikit/uiviewcontroller.json" \
  "documentation/uikit/uiviewcontroller/viewwillappear(_:).json" \
  "documentation/technologyoverviews/adopting-liquid-glass.json" \
  "documentation/technologies.json" \
  "design/human-interface-guidelines.json" \
  "design/human-interface-guidelines/app-icons.json" \
  "index/swiftui" ; do
  printf '%-70s %s\n' "$p" \
    "$(curl -s -o /dev/null -w '%{http_code} %{size_download} %{content_type}' "$BASE/$p")"
done
```

Anything that is not `200 … application/json` has changed since 2026-08-06. Update this file and the
research date in `SKILL.md`'s confidence legend rather than working around it silently.
