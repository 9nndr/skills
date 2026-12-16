# Pulling fields out of DocC JSON

Every recipe below was **executed** against a real fetched page on 2026-08-06 and the output pasted
verbatim `[verified]`. Test pages:

```bash
BASE=https://developer.apple.com/tutorials/data
curl -s "$BASE/documentation/uikit/uiviewcontroller/viewwillappear(_:).json" -o /tmp/vwa.json   # method + parameter
curl -s "$BASE/documentation/uikit/uiviewcontroller/viewdidload().json"      -o /tmp/vdl.json   # method, no parameter
curl -s "$BASE/documentation/uikit/uiviewcontroller/viewisappearing(_:).json" -o /tmp/via.json  # headings + a table
curl -s "$BASE/documentation/swiftui.json"                                   -o /tmp/sw.json   # framework landing
curl -s "$BASE/documentation/uikit/uiwebview.json"                           -o /tmp/dep.json  # deprecated type
curl -s "$BASE/design/human-interface-guidelines/app-icons.json"             -o /tmp/hig.json  # HIG article
```

---

## 0. The document shape

Top-level keys on a symbol page `[verified]`:

```
abstract  hierarchy  identifier  kind  legalNotices  metadata
primaryContentSections  references  schemaVersion  sections
seeAlsoSections  variantOverrides  variants
```

An article adds `topicSectionsStyle` and drops `seeAlsoSections`/`variantOverrides` unless it has
them. `kind` is `symbol` for symbols **and for framework landing pages**, `article` for articles, HIG
pages and sample code. Use `metadata.roleHeading` — not `kind` — to tell what a page is:

```bash
jq -r '.kind + " / " + (.metadata.roleHeading // "(none)") + " / " + .metadata.title' /tmp/sw.json
```

| Page | `kind` | `metadata.roleHeading` |
| :--- | :--- | :--- |
| `viewWillAppear(_:)` | `symbol` | `Instance Method` |
| `UIViewController` | `symbol` | `Class` |
| `SwiftUI` | `symbol` | **`Framework`** |
| `adopting-liquid-glass` | `article` | *absent* |
| HIG `app-icons` | `article` | *absent* |
| Landmarks sample | `article` | **`Sample Code`** |

`primaryContentSections` is an array of `{kind, …}`. The kinds seen `[verified]`:

| `kind` | Payload key | Present on |
| :--- | :--- | :--- |
| `declarations` | `declarations` | every symbol |
| `parameters` | `parameters` | symbols that take arguments |
| `mentions` | `mentions` | some symbols |
| `content` | `content` | discussion; the whole body of an article or HIG page |

---

## 1. The shared flattener — `txt()`

Content is a nested tree of typed nodes. Everything below depends on one function. Save it once:

```bash
cat > /tmp/flat.jq <<'EOF'
# Flatten DocC inline/block content to plain text.
# $refs is the page's top-level .references object, used to resolve reference titles.
def txt($refs):
  [ .. | objects |
    if   .type=="text"      then .text
    elif .type=="codeVoice" then "`" + .code + "`"
    elif .type=="link"      then (.title // .destination)
    elif .type=="reference" then ($refs[.identifier].title // $refs[.identifier].url // .identifier)
    else empty end ] | join("");
EOF
```

Use it with `-L` and `include`:

```bash
jq -r 'include "flat"; .references as $r | … | txt($r)' -L /tmp /tmp/vwa.json
```

**The `codeVoice` trap.** Inline code nodes carry their text in `.code`, **not** `.text`. A flattener
that only reads `.text` silently drops them — the sentence

> If you override this method, you must call `super` at some point in your implementation.

comes out as `"…you must call  at some point…"` with a double space and no indication anything was
lost. This was a real bug found while writing these recipes; the version above is the fixed one.

Inline node types observed on one page `[verified]`: `aside`, `codeVoice`, `heading`, `icon`, `image`,
`link`, `paragraph`, `reference`, `text`, `topic`.

---

## 2. Abstract — the one-line summary

```bash
jq -r '[.abstract[]?.text] | join("")' /tmp/vwa.json
```

```
Notifies the view controller that its view is about to be added to a view hierarchy.
```

Use `?` and `[]?.text` — an abstract may contain reference nodes with no `.text`, and article pages
occasionally have no `abstract` at all. For an abstract containing links, use `txt()` instead:

```bash
jq -r 'include "flat"; .references as $r | .abstract | txt($r)' -L /tmp /tmp/vwa.json
```

---

## 3. Signature

Tokens joined in order. `kind` on each token is `keyword`, `text`, `identifier`, `externalParam`,
`internalParam`, or `typeIdentifier`.

```bash
jq -r '.primaryContentSections[]
       | select(.kind=="declarations")
       | .declarations[]
       | (.tokens | map(.text) | join(""))
         + "   // " + (.platforms | join(", "))' /tmp/vwa.json
```

```
func viewWillAppear(_ animated: Bool)   // iOS, iPadOS, Mac Catalyst, tvOS, visionOS
```

`.declarations[]` is an array because a symbol can declare differently per platform or language;
`.languages` says which language each entry is (`["swift"]`). Type identifiers carry
`preciseIdentifier` (Swift mangled name, e.g. `s:Sb` for `Bool`) and an `identifier` you can resolve
against `.references` to link the type.

---

## 4. Availability by OS version, and deprecation

```bash
jq -r '.metadata.roleHeading + ": " + .metadata.title,
       (.metadata.platforms[]
        | "  \(.name) \(.introducedAt // "—")"
          + (if .deprecatedAt then " deprecated@\(.deprecatedAt)" else "" end)
          + (if .beta        then " BETA"        else "" end)
          + (if .unavailable then " UNAVAILABLE" else "" end))' /tmp/vwa.json
```

```
Instance Method: viewWillAppear(_:)
  iOS 2.0
  iPadOS 2.0
  Mac Catalyst 13.1
  tvOS —
  visionOS 1.0
```

Per-platform fields: `name`, `introducedAt`, `deprecatedAt`, `deprecated`, `beta`, `unavailable`.

**Read `deprecatedAt`, not `deprecated`.** They disagree. On `UIWebView` `[verified]`:

```bash
$ jq -r '.metadata.title,
         (.metadata.platforms[] | "  \(.name) intro=\(.introducedAt//"-") deprecated=\(.deprecated) deprecatedAt=\(.deprecatedAt//"-")")' /tmp/dep.json
UIWebView
  iOS intro=2.0 deprecated=false deprecatedAt=12.0
  iPadOS intro=2.0 deprecated=false deprecatedAt=12.0
```

`UIWebView` has been deprecated since iOS 12 and Apple stopped accepting apps that link it, yet
`deprecated` is `false` while `deprecatedAt` is `"12.0"`. A check written against the boolean reports
the wrong answer. Treat a non-null `deprecatedAt` as deprecated.

A missing `introducedAt` (the tvOS row above) means the page does not state it — report it as unknown,
not as "since 1.0".

Also useful on `metadata`: `symbolKind` (`method`, `class`, `struct`, `property`, …), `modules[].name`
(the owning framework), `externalID` (the Obj-C selector, e.g.
`c:objc(cs)UIViewController(im)viewDidLoad`), and `fragments` (the signature again, tokenised, for the
navigator).

---

## 5. Parameters

Each parameter has `name` and a `content` block of paragraphs.

```bash
jq -r 'include "flat"; .references as $r
       | .primaryContentSections[]
       | select(.kind=="parameters")
       | .parameters[]
       | "- " + .name + ": " + (.content | txt($r))' -L /tmp /tmp/vwa.json
```

```
- animated: If true, the view is being added to the window using an animation.
```

Without `txt()` — flattening only `.text` — that renders as `If , the view is…`, because `true` is a
reference node pointing at `doc://com.apple.documentation/documentation/Swift/true`. Use `txt()`.

Return values, when present, appear as a `content` section headed **Return Value** rather than as a
distinct `kind`.

---

## 6. Discussion

```bash
jq -r 'include "flat"; .references as $r
       | .primaryContentSections[]
       | select(.kind=="content")
       | .content[]
       | if   .type=="heading"     then "\n## " + .text
         elif .type=="codeListing" then "```\n" + (.code | join("\n")) + "\n```"
         elif .type=="aside"       then "> " + (.style | ascii_upcase) + ": " + (. | txt($r))
         else (. | txt($r)) end' -L /tmp /tmp/vwa.json
```

```
## Discussion
This method is called before the view controller’s view is about to be added to a view hierarchy and
before any animations are configured for showing the view. You can override this method to perform
custom tasks associated with displaying the view. […] If you override this method, you must call
`super` at some point in your implementation.
For more information about the how views are added to view hierarchies by a view controller, and the
sequence of messages that occur, see Supporting Accessibility.
> NOTE: If a view controller is presented by a view controller inside of a popover, this method is
not invoked on the presenting view controller after the presented controller is dismissed.
```

`aside.style` carries the callout kind (`note`, `important`, `warning`, `deprecated`). Asides are
where the load-bearing caveats live — never drop them.

**This is the section to be careful with.** A class page's discussion can be tens of kilobytes. First
list the headings and pick one:

```bash
jq -r '.primaryContentSections[] | select(.kind=="content") | .content[]
       | select(.type=="heading") | .text' /tmp/via.json
```

```
Discussion
Choosing the appropriate callback
```

Then take only what follows that heading:

```bash
jq -r 'include "flat"; .references as $r
       | [.primaryContentSections[] | select(.kind=="content") | .content[]] as $c
       | ($c | map(.type=="heading" and (.text | test("Choosing"; "i"))) | index(true)) as $i
       | if $i == null then "no such heading"
         else $c[$i+1:] | map(select(.type != "heading")) | .[] | txt($r) end' -L /tmp /tmp/via.json
```

```
Although the system calls this method after viewWillAppear(_:), both callbacks occur within the same
CATransaction. This means that changes you make in either method become visible to the user at the
same time.
The traits and geometry aren’t up to date when the system calls viewWillAppear(_:), but they are when
the system calls `viewIsAppearing(_:)`, so use `viewIsAppearing(_:)` to update your views.
…
```

Note it runs to the end of the section, not to the next heading — add a slice bound if the page has
many headings.

**Tables.** They render as `type: "table"` and `txt()` mashes them into one unreadable run of text
(`State at callback time\`viewWillAppear(_:)\`\`viewIsAppearing(_:)\`✓✘…`). When a table is the
answer, flatten row by row instead:

```bash
jq -r 'include "flat"; .references as $r
       | .. | objects | select(.type=="table")
       | .rows[] | [ .[] | txt($r) ] | join(" | ")' -L /tmp /tmp/via.json
```

```
State at callback time | `viewWillAppear(_:)` | `viewIsAppearing(_:)`
Transition coordinator available for adding alongside animations | ✓ | ✘
View added to hierarchy | ✘ | ✓
View controller and view trait collections updated | ✘ | ✓
View geometry (size, safe area, and so forth) is accurate | ✘ | ✓
```

That is the highest-value shape on the page and the naive flattener destroys it. Check for tables
before quoting a discussion.

The same recipe is the **entire body** of an article or HIG page — those have exactly one
`primaryContentSections` entry, of kind `content` `[verified]`.

---

## 7. Related symbols — `seeAlsoSections`

```bash
jq -r '.references as $r
       | .seeAlsoSections[]?
       | "### " + (.title // "See Also"),
         (.identifiers[] | "  " + ($r[.].title // .))' /tmp/vwa.json
```

```
### Responding to view-related events
  viewIsAppearing(_:)
  viewDidAppear(_:)
  viewWillDisappear(_:)
  viewDidDisappear(_:)
  isBeingDismissed
  isBeingPresented
  isMovingFromParent
  isMovingToParent
```

Add each one's abstract to make the list decision-ready:

```bash
jq -r '.references as $r | .seeAlsoSections[]? | .identifiers[]
       | "  " + ($r[.].title // .) + " — " + ([$r[.].abstract[]?.text] | join(""))' /tmp/vwa.json
```

---

## 8. Children — `topicSections`

The table of contents of a framework, class, or collection page.

```bash
jq -r '.references as $r
       | .topicSections[]
       | "### " + .title,
         (.identifiers[] | "  " + ($r[.].title // .) + "  →  " + ($r[.].url // "?"))' /tmp/sw.json
```

```
### Essentials
  Adopting Liquid Glass  →  /documentation/TechnologyOverviews/adopting-liquid-glass
  SwiftUI updates  →  /documentation/Updates/SwiftUI
### App structure
  App organization  →  /documentation/swiftui/app-organization
  Scenes  →  /documentation/swiftui/scenes
  Navigation  →  /documentation/swiftui/navigation
```

Just the section names, to decide where to look next without pulling the whole tree:

```bash
jq -r '.topicSections[].title' /tmp/sw.json
```

---

## 9. The `references` map

A flat object keyed by `doc://…` identifier (and by URL for external links). Every entry seen has:

```json
{
  "type": "topic", "kind": "symbol", "role": "symbol",
  "title": "viewDidAppear(_:)",
  "url": "/documentation/uikit/uiviewcontroller/viewdidappear(_:)",
  "abstract": [ { "type": "text", "text": "Notifies the view controller that its view was added to a view hierarchy." } ]
}
```

So the map alone answers "what else is on this page and what does each one do" without another fetch:

```bash
jq -r '.references | to_entries[]
       | select(.value.kind=="symbol" and .value.url)
       | .value.title + "\t" + .value.url' /tmp/vwa.json | sort | head
```

`url` values preserve capitalisation; fetch them verbatim (see `endpoints.md` §2).

---

## 10. Breadcrumbs — `hierarchy`

```bash
jq -r '.references as $r | .hierarchy.paths[0][] | ($r[.].title // .)' /tmp/vwa.json
```

```
Technologies
UIKit
UIViewController
```

Useful for confirming you landed on the symbol you meant, and for naming the owning type in an
answer without a second fetch.

---

## 11. One-shot summary

Everything a symbol question usually needs, in a single pass:

```bash
symbol() {
  code=$(curl -s -o /tmp/doc.json -w '%{http_code}' "https://developer.apple.com/tutorials/data/documentation/$1.json")
  [ "$code" = 200 ] || { echo "HTTP $code — check the path (see search.md)" >&2; return 1; }
  jq -r 'include "flat"; .references as $r
    | (.metadata.roleHeading // "Page") + ": " + .metadata.title,
      "",
      (.abstract | txt($r)),
      "",
      (.primaryContentSections[]? | select(.kind=="declarations") | .declarations[].tokens | map(.text) | join("")),
      "",
      ([.metadata.platforms[]? | "\(.name) \(.introducedAt // "—")" + (if .deprecatedAt then " dep@\(.deprecatedAt)" else "" end)] | join(" · ")),
      "",
      (.primaryContentSections[]? | select(.kind=="parameters") | .parameters[] | "- " + .name + ": " + (.content | txt($r))),
      "",
      (.seeAlsoSections[]? | .identifiers[] | "see: " + ($r[.].title // .))
    ' -L /tmp /tmp/doc.json
}

symbol "uikit/uiviewcontroller/viewwillappear(_:)"
```

Deliberately omits the discussion. Add it only when the question turns on behaviour rather than on
shape — see §6, and `SKILL.md` **When not to use this**.
