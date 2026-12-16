#!/usr/bin/env bash
# Aligns and signs an unsigned APK (e.g. app-release-unsigned.apk) with the Android debug keystore, so a release build
# can be installed locally, also over an existing debug install (same signature, data kept). Not for store uploads.
#
#   bash sign_with_debug_key.sh <unsigned.apk> <signed.apk> [--keystore <path>]
#
# Needs build-tools (zipalign, apksigner.jar) and a JDK; finds them with find_sdk.sh.
set -euo pipefail

if [ $# -lt 2 ] || [ "$1" = "--help" ] || [ "$1" = "-h" ]; then sed -n '2,7p' "$0"; exit 0; fi
in="$1"; out="$2"; shift 2
keystore="$HOME/.android/debug.keystore"
if [ "${1:-}" = "--keystore" ]; then keystore="${2:?--keystore needs a path}"; fi

[ -f "$in" ] || { echo "input not found: $in" >&2; exit 1; }
[ -f "$keystore" ] || { echo "debug keystore not found: $keystore (build any debug APK once to create it)" >&2; exit 1; }

here="$(cd "$(dirname "$0")" && pwd)"
eval "$(bash "$here/find_sdk.sh")"
: "${BUILD_TOOLS:?build-tools not found in $ANDROID_SDK}"
: "${JAVA_HOME:?no JDK found; set JAVA_HOME}"

exe=""
case "$(uname -s 2>/dev/null || echo unknown)" in MINGW*|MSYS*|CYGWIN*) exe=".exe" ;; esac
java="$JAVA_HOME/bin/java$exe"
aligned="$(mktemp -d)/aligned.apk"

"$BUILD_TOOLS/zipalign$exe" -f -p 4 "$in" "$aligned"
"$java" -jar "$BUILD_TOOLS/lib/apksigner.jar" sign \
  --ks "$keystore" --ks-key-alias androiddebugkey --ks-pass pass:android --key-pass pass:android \
  --out "$out" "$aligned" 2>&1 | grep -v -E "^WARNING: (A restricted|java.lang.System|Use --enable|Restricted methods)" || true
rm -f "$aligned"

[ -f "$out" ] || { echo "signing failed" >&2; exit 1; }
"$java" -jar "$BUILD_TOOLS/lib/apksigner.jar" verify --print-certs "$out" 2>/dev/null | grep -E "certificate (DN|SHA-256)" || true
echo "signed: $out ($(wc -c < "$out" | tr -d ' ') bytes)"
