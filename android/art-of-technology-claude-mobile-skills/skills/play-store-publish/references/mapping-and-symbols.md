# Deobfuscation mapping and native debug symbols

Without these uploads, Play Console crash reports show obfuscated frames like `a.b.c(SourceFile)`
and native crashes show raw addresses. Upload them in the **same edit** as the bundle, keyed to
the `versionCode` you just uploaded. They cannot be attached to a release retroactively via the
API — only through the Console's manual upload on the App Bundle Explorer page.

## The endpoint

```
POST /androidpublisher/v3/applications/{packageName}/edits/{editId}/apks/{apkVersionCode}/deobfuscationFiles/{deobfuscationFileType}
```

Verified from the `androidpublisher:v3` discovery document. Media upload, so use the `/upload/`
host prefix with `?uploadType=media` and `Content-Type: application/octet-stream`. Transport cap
is **1 677 721 600 bytes** (1.6 GB).

`deobfuscationFileType`:

| Value | File |
|---|---|
| `proguard` | The R8/ProGuard `mapping.txt` |
| `nativeCode` | A **zip** of unstripped `.so` files |

Note the path segment is `apks/{apkVersionCode}` even when the artifact was an AAB. That is
correct — the version code is the key, not the artifact format.

## Producing the mapping file

R8 writes it automatically when minification is on. In `app/build.gradle.kts`:

```kotlin
android {
    buildTypes {
        getByName("release") {
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
    }
}
```

Output path:

```
app/build/outputs/mapping/release/mapping.txt
```

If that file does not exist, minification is off and there is nothing to upload — which is
itself worth flagging, because a release build without R8 is larger and slower than it needs to
be.

Keep the mapping file. Once the build directory is cleaned, the exact mapping for a shipped
binary is unrecoverable, and a rebuild produces a different one. Archive it as a CI artifact
alongside the AAB.

## Producing native debug symbols

For projects with NDK code, the cleanest route is to have AGP build the symbol file:

```kotlin
android {
    buildTypes {
        getByName("release") {
            ndk {
                debugSymbolLevel = "FULL"   // or "SYMBOL_TABLE" for a smaller file
            }
        }
    }
}
```

With `debugSymbolLevel` set, AGP embeds the symbols in the AAB itself and no separate upload is
needed. `SYMBOL_TABLE` gives function names; `FULL` adds file and line numbers at a much larger
size.

If you are not using that, zip the unstripped libraries yourself:

```bash
cd app/build/intermediates/merged_native_libs/release/out/lib
zip -r "$OLDPWD/native-debug-symbols.zip" .
```

The zip must contain the `.so` files under per-ABI directories (`arm64-v8a/`, `armeabi-v7a/`,
`x86_64/`), and the `.so` files must be **unstripped**. Check:

```bash
file arm64-v8a/libnative.so     # look for "with debug_info, not stripped"
readelf -S arm64-v8a/libnative.so | grep -c debug
```

A zip of stripped libraries uploads successfully and symbolicates nothing.

## Upload by path

### Publishing API (script)

```bash
python3 references/upload_aab.py upload \
  --package com.example.app --key play-store-key.json \
  --aab app/build/outputs/bundle/release/app-release.aab \
  --mapping app/build/outputs/mapping/release/mapping.txt \
  --native-symbols native-debug-symbols.zip \
  --track internal --status completed
```

### Publishing API (curl)

```bash
curl -sS -X POST -H "$AUTH" \
  -H "Content-Type: application/octet-stream" \
  --data-binary "@app/build/outputs/mapping/release/mapping.txt" \
  "$UPLOAD/$PACKAGE/edits/$EDIT_ID/apks/$VERSION_CODE/deobfuscationFiles/proguard?uploadType=media"

curl -sS -X POST -H "$AUTH" \
  -H "Content-Type: application/octet-stream" \
  --data-binary "@native-debug-symbols.zip" \
  "$UPLOAD/$PACKAGE/edits/$EDIT_ID/apks/$VERSION_CODE/deobfuscationFiles/nativeCode?uploadType=media"
```

### fastlane supply

```ruby
upload_to_play_store(
  track: "internal",
  aab: lane_context[SharedValues::GRADLE_AAB_OUTPUT_PATH],
  mapping: "app/build/outputs/mapping/release/mapping.txt"
)
```

`supply` uploads mapping files per version code, immediately after the binary and before the
track update. It has a `mapping` option but **no native-symbol option** — for `nativeCode` use
`debugSymbolLevel` in Gradle so AGP embeds symbols in the bundle, or upload separately with the
Publishing API.

### GitHub Action

```yaml
  mappingFile: app/build/outputs/mapping/release/mapping.txt
  debugSymbols: app/build/intermediates/merged_native_libs/release/out/lib
```

`debugSymbols` takes a **directory** here, not a zip — the action zips it for you.

## Verifying

After the edit commits, Play Console → **App bundle explorer** → select the version code →
**Downloads** tab lists the deobfuscation file and native symbols if they landed. Crash reports
for that version code will symbolicate from then on; already-collected obfuscated stacks are not
retroactively resolved.

Local deobfuscation of a stack trace you already have:

```bash
$ANDROID_HOME/cmdline-tools/latest/bin/retrace \
  app/build/outputs/mapping/release/mapping.txt obfuscated-stacktrace.txt
```
