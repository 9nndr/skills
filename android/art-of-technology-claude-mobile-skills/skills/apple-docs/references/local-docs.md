# Local documentation — `xcrun docc`, `.doccarchive`, Xcode's offline cache

**Read this warning first.** Nothing in this file was executed. The authoring environment is Linux
with no Xcode and no Swift toolchain, so every command here is `[snippet]` or `[unverified]` — sourced
from secondary material, never run. Treat the first real invocation on a Mac as the test, and correct
this file from what you observe.

That is a sharp contrast with the rest of this skill, where every endpoint and every `jq` recipe was
fetched and run. Do not carry the confidence from those files over to this one.

---

## 1. Why local docs are worth the trouble

Two things the web route cannot give you:

- **Your own package's API.** No `developer.apple.com` path documents your code.
- **Offline and version-pinned Apple docs.** The web JSON reflects the current published SDK. Xcode's
  downloaded documentation reflects the SDK **you** have installed, which is what actually compiles.

Cost: building a doc archive requires a Swift toolchain and takes real time. For a question about a
public Apple API, the web JSON route is cheaper and equally authoritative. Reach for this file only
when the question is about local code or a pinned SDK version.

---

## 2. Building docs for a local Swift package

`[snippet]` — the `docc` tool ships with Xcode and is invoked through `xcrun`:

```bash
xcrun docc --version
```

Via SwiftPM, with the Swift-DocC plugin as a package dependency `[snippet]`:

```bash
swift package generate-documentation --target MyLibrary
swift package --allow-writing-to-directory ./docs \
  generate-documentation --target MyLibrary --output-path ./docs
```

Via `xcodebuild`, for an app or framework target `[snippet]`:

```bash
xcodebuild docbuild -scheme MyApp -derivedDataPath ./dd
find ./dd -name '*.doccarchive'
```

Calling `docc convert` directly needs a symbol graph, which the compiler emits `[snippet]`:

```bash
xcrun docc convert MyLibrary.docc \
  --fallback-display-name MyLibrary \
  --fallback-bundle-identifier com.example.MyLibrary \
  --additional-symbol-graph-dir ./symbol-graphs \
  --output-path ./MyLibrary.doccarchive
```

`[unverified]` — the exact flag names and whether `--fallback-*` are still required in the current
`docc`. Run `xcrun docc convert --help` before scripting any of this. Do not copy these invocations
into CI on the strength of this file.

---

## 3. `.doccarchive` layout — and why it matters here

`[snippet]` — an archive is a directory (bundle) containing `css/`, `js/`, `index/`, `metadata.json`,
`favicon.ico`, `theme-settings.json`, and a `data/` tree of JSON.

The useful part: **`data/documentation/…json` inside an archive is the same schema the website serves
at `/tutorials/data/documentation/…json`.** `developer.apple.com` is Swift-DocC-Render served over a
published archive, which is why the two shapes coincide. So every recipe in `jq-recipes.md` should
work unchanged against a local archive `[unverified — the schema equivalence is inferred from how the
site is built, not from a local archive inspected here]`:

```bash
# expected shape, NOT verified
find ./MyLibrary.doccarchive/data -name '*.json' | head
jq -r '.metadata.roleHeading + ": " + .metadata.title' \
  ./MyLibrary.doccarchive/data/documentation/mylibrary/myclass.json
```

There is also an index at `index/index.json` inside the archive `[unverified]`, analogous to the web
`/tutorials/data/index/<framework>` route — which would make the `search.md` §2 grep work locally too.
**Check both of these before relying on them.** If the local layout differs, the correct move is to
`find` for the symbol's JSON by filename and read it, then fix this file.

Serving an archive locally, so the rendered HTML works `[snippet]`:

```bash
python3 -m http.server --directory ./MyLibrary.doccarchive 8000
```

`[snippet]` — a plain static server is usually not enough because Swift-DocC-Render is a single-page
app needing route rewrites; Apple documents a `--hosting-base-path` option for hosting under a
subpath. Since you are reading JSON directly, none of this is on the critical path — skip the server
and read `data/`.

---

## 4. Xcode's downloaded documentation on disk

`[snippet]`:

```
~/Library/Developer/Xcode/DocumentationCache/
```

and, for archives built by Xcode, under the `DerivedData` build directory:

```bash
find ~/Library/Developer/Xcode/DerivedData -name '*.doccarchive' 2>/dev/null
```

`[unverified]` — the internal layout of `DocumentationCache`, whether it holds `.doccarchive`
directories or an indexed store, and whether its JSON matches the web schema. **Look before you
script.** Start with:

```bash
ls -la ~/Library/Developer/Xcode/DocumentationCache/ 2>/dev/null
du -sh  ~/Library/Developer/Xcode/DocumentationCache/ 2>/dev/null
find    ~/Library/Developer/Xcode/DocumentationCache -maxdepth 3 -name '*.json' 2>/dev/null | head
```

Also plausible but unconfirmed `[unverified]`:
`/Applications/Xcode.app/Contents/Developer/Documentation/`.

The cache is populated by Xcode on demand, so it is **not** a complete offline mirror — a symbol you
have never opened in Xcode may simply be absent. An empty result is not evidence the API does not
exist. Fall back to the web route.

**Do not delete this directory as a debugging step.** It is large and it is a cache people
deliberately keep for offline work; `rm -rf` on it forces a re-download that may not be possible on
the machine you are on.

---

## 5. Decision

| Question | Route |
| :--- | :--- |
| A public Apple API, any platform | Web JSON — `endpoints.md`. Cheapest, always current. |
| Your own package's API | Build an archive — §2, then `jq-recipes.md` against `data/`. |
| "What does the SDK I have installed say" | Xcode's cache — §4, expect gaps, fall back to web. |
| A design rule or store policy | Never local — `policy-and-hig.md`. |

When the local route disagrees with the web route, they are answering different questions: local is
your installed SDK, web is the current published one. Say which you used.
