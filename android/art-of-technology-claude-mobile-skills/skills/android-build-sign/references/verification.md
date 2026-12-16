# Verifying the artifact

Never report a release build as finished without (a) a certificate fingerprint and (b) a size figure.
Both are cheap; both catch the two failures that cost a whole upload cycle.

## Which tool for which artifact

| Artifact | Signature check | Why |
|---|---|---|
| `.aab` | `keytool -printcert -jarfile` or `jarsigner -verify` | An AAB is jar-signed. **`apksigner` does not work on an AAB.** |
| `.apk` | `apksigner verify --print-certs` | APK Signature Scheme v2/v3 is not a jar signature. |

`zipalign` and `apksigner` live in `$ANDROID_HOME/build-tools/<version>/`. They are not on `PATH` by
default.

## AAB — signature

```bash
keytool -printcert -jarfile app/build/outputs/bundle/release/app-release.aab
```

Prints the owner DN, the SHA-1 and SHA-256 fingerprints, and the validity window. Compare the
fingerprint against the **upload certificate** shown at Play Console → Release → Setup → App signing.
A mismatch here is the "you uploaded an APK/AAB signed with the wrong key" rejection, caught before
the upload instead of after.

Equivalent, more verbose:

```bash
jarsigner -verify -verbose:summary -certs app/build/outputs/bundle/release/app-release.aab
```

If either reports the bundle as unsigned, the `release` build type had no `signingConfig` — see
`signing-configs.md`.

## AAB — install and run on a real device

`bundletool` is a separate download: `https://github.com/google/bundletool/releases`. Invoke the jar
directly if there is no wrapper on `PATH`.

```bash
BT="java -jar $HOME/bin/bundletool-all-1.18.1.jar"   # or just: BT=bundletool

# Build the exact split set this connected device would receive from Play
$BT build-apks \
  --connected-device \
  --bundle=app/build/outputs/bundle/release/app-release.aab \
  --output=/tmp/app.apks \
  --overwrite \
  --ks="$ANDROID_KEYSTORE_PATH" \
  --ks-pass="pass:$ANDROID_KEYSTORE_PASSWORD" \
  --ks-key-alias="$ANDROID_KEY_ALIAS" \
  --key-pass="pass:$ANDROID_KEY_PASSWORD"

# Install that split set
$BT install-apks --apks=/tmp/app.apks
$BT install-apks --apks=/tmp/app.apks --device-id=<serial>   # multiple devices attached
```

Notes:

- **If `--ks` is omitted, bundletool signs with a debug key.** That is fine for a local install and
  wrong for anything you intend to inspect as a release artifact.
- `--output` must not already exist; pass `--overwrite`.
- `pass:` puts the password in the process table. `--ks-pass=file:/path/to/pw` and
  `--key-pass=file:/path/to/pw` read it from a file instead — prefer that on a shared machine.
- `--connected-device` requires `adb` on `PATH` and a device visible to `adb devices`.

Other modes:

```bash
$BT build-apks --bundle=app.aab --output=app.apks --mode=universal   # one fat APK, sideloading
$BT build-apks --bundle=app.aab --output=app.apks --local-testing    # exercise on-demand modules / asset packs

$BT get-device-spec --output=/tmp/device-spec.json
$BT build-apks --device-spec=/tmp/device-spec.json --bundle=app.aab --output=app.apks
$BT extract-apks --apks=app.apks --output-dir=out/ --device-spec=/tmp/device-spec.json
```

## AAB — download size

```bash
$BT get-size total --apks=/tmp/app.apks
$BT get-size total --apks=/tmp/app.apks --device-spec=/tmp/device-spec.json
```

Reports the compressed download size Play would serve. Run it on an `.apks` built **without**
`--connected-device` to get the min/max across the whole device matrix — an `.apks` targeted at one
device reports only that device's figure, which understates the worst case.

Check this against the 4 GB per-install cap (and the base-module cap, which must be re-checked
against Play Console Help — see `build-outputs.md`) **before** uploading, not after.

## APK — sign, align, verify

Gradle already aligns and signs a release APK when a `signingConfig` is wired up. Run these by hand
only on an unsigned artifact, or to inspect one you were handed.

```bash
BT_DIR="$ANDROID_HOME/build-tools/36.0.0"

# 1) align — 4-byte boundaries; -p also page-aligns uncompressed .so files
"$BT_DIR/zipalign" -v -p 4 app-unsigned.apk app-aligned.apk

# 2) sign
"$BT_DIR/apksigner" sign \
  --ks "$ANDROID_KEYSTORE_PATH" \
  --ks-key-alias "$ANDROID_KEY_ALIAS" \
  --out app-release.apk \
  app-aligned.apk

# 3) verify
"$BT_DIR/apksigner" verify --verbose --print-certs app-release.apk

# alignment check on its own
"$BT_DIR/zipalign" -c -v 4 app-release.apk
```

Order matters: **align first, then sign.** `zipalign` rewrites the archive, which would invalidate a
signature applied before it. Google's app-signing page documents the Android Studio UI rather than
this CLI sequence, so confirm the flags for your build-tools version with `apksigner --help` and
`zipalign` (no args) if a command is rejected.

`apksigner verify --print-certs` output to look for:

```
Verifies
Verified using v1 scheme (JAR signing): true
Verified using v2 scheme (APK Signature Scheme v2): true
Signer #1 certificate DN: CN=My App, OU=Mobile, O=My Company, C=DE
Signer #1 certificate SHA-256 digest: 3a1f…c92e
Signer #1 certificate SHA-1 digest: 8f2b…1152
```

A `CN=Android Debug` DN means the artifact is debug-signed and cannot be uploaded.

## Checklist before handing the artifact over

- [ ] Fingerprint matches the upload certificate in Play Console.
- [ ] DN is not `CN=Android Debug`.
- [ ] `versionCode` is higher than the last upload (`aapt2 dump badging <apk>`, or read the build file).
- [ ] `get-size total` is inside the caps.
- [ ] `mapping.txt` exists and is archived next to the artifact.
- [ ] The app launches on a real device from the generated split set.
- [ ] `targetSdk` meets the Play requirement.
