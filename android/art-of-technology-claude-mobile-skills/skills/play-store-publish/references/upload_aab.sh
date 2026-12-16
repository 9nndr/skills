#!/usr/bin/env bash
# Upload a signed AAB to Google Play and assign it to a track, using only
# curl + jq + gcloud. Endpoints from the androidpublisher:v3 discovery document.
#
# Requires: curl, jq, and gcloud (used solely to mint a bearer token from the
# service-account JSON key — signing a JWT in pure bash is not worth it).
#
#   ./upload_aab.sh \
#     --package com.example.app \
#     --key play-store-key.json \
#     --aab app/build/outputs/bundle/release/app-release.aab \
#     --mapping app/build/outputs/mapping/release/mapping.txt \
#     --native-symbols native-debug-symbols.zip \
#     --track internal \
#     --status completed \
#     --notes "Bug fixes and performance improvements." \
#     --retain 141,142
#
# Staged production rollout:
#   ./upload_aab.sh --package com.example.app --key key.json --aab app.aab \
#     --track production --status inProgress --user-fraction 0.1
#
# Dry run (validates, then discards the edit):
#   ./upload_aab.sh ... --validate-only

set -euo pipefail

SCOPE="https://www.googleapis.com/auth/androidpublisher"
HOST="https://androidpublisher.googleapis.com"
BASE="$HOST/androidpublisher/v3/applications"
UPLOAD="$HOST/upload/androidpublisher/v3/applications"

PACKAGE=""; KEY=""; AAB=""; MAPPING=""; NATIVE_SYMBOLS=""
TRACK="internal"; STATUS="completed"; USER_FRACTION=""; PRIORITY=""
NOTES=""; NOTES_LANG="en-US"; RELEASE_NAME=""; RETAIN=""
VALIDATE_ONLY=0; NOT_FOR_REVIEW=0

die() { echo "error: $*" >&2; exit 1; }

while [[ $# -gt 0 ]]; do
  case "$1" in
    --package)         PACKAGE="$2"; shift 2 ;;
    --key)             KEY="$2"; shift 2 ;;
    --aab)             AAB="$2"; shift 2 ;;
    --mapping)         MAPPING="$2"; shift 2 ;;
    --native-symbols)  NATIVE_SYMBOLS="$2"; shift 2 ;;
    --track)           TRACK="$2"; shift 2 ;;
    --status)          STATUS="$2"; shift 2 ;;
    --user-fraction)   USER_FRACTION="$2"; shift 2 ;;
    --in-app-update-priority) PRIORITY="$2"; shift 2 ;;
    --notes)           NOTES="$2"; shift 2 ;;
    --notes-lang)      NOTES_LANG="$2"; shift 2 ;;
    --release-name)    RELEASE_NAME="$2"; shift 2 ;;
    --retain)          RETAIN="$2"; shift 2 ;;   # comma-separated version codes
    --validate-only)   VALIDATE_ONLY=1; shift ;;
    --changes-not-sent-for-review) NOT_FOR_REVIEW=1; shift ;;
    -h|--help)         sed -n '2,26p' "$0"; exit 0 ;;
    *)                 die "unknown argument: $1" ;;
  esac
done

[[ -n "$PACKAGE" ]] || die "--package is required"
[[ -n "$AAB" ]]     || die "--aab is required"
[[ -f "$AAB" ]]     || die "no such file: $AAB"
command -v jq >/dev/null    || die "jq is required"
command -v gcloud >/dev/null || die "gcloud is required (to mint the access token)"

case "$STATUS" in
  draft|inProgress|halted|completed) ;;
  *) die "--status must be draft, inProgress, halted or completed" ;;
esac
if [[ "$STATUS" == "inProgress" && -z "$USER_FRACTION" ]]; then
  die "status inProgress requires --user-fraction (0 < f < 1, e.g. 0.1 for 10%)"
fi
if [[ -n "$USER_FRACTION" && "$STATUS" != "inProgress" && "$STATUS" != "halted" ]]; then
  die "--user-fraction is only settable when status is inProgress or halted"
fi

# ---------------------------------------------------------------- access token
if [[ -n "$KEY" ]]; then
  gcloud auth activate-service-account --key-file="$KEY" >/dev/null
fi
TOKEN="$(gcloud auth print-access-token --scopes="$SCOPE")"
[[ -n "$TOKEN" ]] || die "could not mint an access token"
AUTH="Authorization: Bearer $TOKEN"

api() { curl -sS --fail-with-body -H "$AUTH" "$@"; }

# ------------------------------------------------------------------ 1. insert
EDIT_ID="$(api -X POST -H "Content-Length: 0" "$BASE/$PACKAGE/edits" | jq -r '.id')"
[[ -n "$EDIT_ID" && "$EDIT_ID" != "null" ]] || die "edits.insert returned no id"
echo "editId=$EDIT_ID"

cleanup() {
  if [[ "${COMMITTED:-0}" -eq 0 ]]; then
    echo "discarding edit $EDIT_ID" >&2
    curl -sS -X DELETE -H "$AUTH" "$BASE/$PACKAGE/edits/$EDIT_ID" >/dev/null || true
  fi
}
trap cleanup EXIT

# ------------------------------------------------------------ 2. upload bundle
echo "uploading $AAB ..."
VERSION_CODE="$(api -X POST \
  -H "Content-Type: application/octet-stream" \
  --data-binary "@$AAB" \
  "$UPLOAD/$PACKAGE/edits/$EDIT_ID/bundles?uploadType=media" | jq -r '.versionCode')"
[[ -n "$VERSION_CODE" && "$VERSION_CODE" != "null" ]] || die "bundle upload returned no versionCode"
echo "versionCode=$VERSION_CODE"

# --------------------------------------------------- 3. mapping + native syms
if [[ -n "$MAPPING" ]]; then
  echo "uploading proguard mapping ..."
  api -X POST -H "Content-Type: application/octet-stream" --data-binary "@$MAPPING" \
    "$UPLOAD/$PACKAGE/edits/$EDIT_ID/apks/$VERSION_CODE/deobfuscationFiles/proguard?uploadType=media" \
    >/dev/null
fi
if [[ -n "$NATIVE_SYMBOLS" ]]; then
  echo "uploading native debug symbols ..."
  api -X POST -H "Content-Type: application/octet-stream" --data-binary "@$NATIVE_SYMBOLS" \
    "$UPLOAD/$PACKAGE/edits/$EDIT_ID/apks/$VERSION_CODE/deobfuscationFiles/nativeCode?uploadType=media" \
    >/dev/null
fi

# --------------------------------------------------------------- 4. set track
# versionCodes are int64 -> strings on the wire, and MUST list every code to
# retain: a track write replaces the release set, it does not merge into it.
CODES_JSON="$(
  { echo "$VERSION_CODE"; tr ',' '\n' <<<"$RETAIN"; } \
    | sed '/^$/d' | sort -un | jq -R . | jq -s .
)"

RELEASE="$(jq -n \
  --argjson codes "$CODES_JSON" \
  --arg status "$STATUS" \
  '{status: $status, versionCodes: $codes}')"

# NB: plain `[[ cond ]] && assign` would abort the script under `set -e` whenever
# the condition is false. Use if-blocks.
if [[ -n "$RELEASE_NAME" ]]; then
  RELEASE="$(jq --arg n "$RELEASE_NAME" '. + {name: $n}' <<<"$RELEASE")"
fi
if [[ -n "$USER_FRACTION" ]]; then
  RELEASE="$(jq --argjson f "$USER_FRACTION" '. + {userFraction: $f}' <<<"$RELEASE")"
fi
if [[ -n "$PRIORITY" ]]; then
  RELEASE="$(jq --argjson p "$PRIORITY" '. + {inAppUpdatePriority: $p}' <<<"$RELEASE")"
fi
if [[ -n "$NOTES" ]]; then
  RELEASE="$(jq --arg l "$NOTES_LANG" --arg t "$NOTES" \
    '. + {releaseNotes: [{language: $l, text: $t}]}' <<<"$RELEASE")"
fi

BODY="$(jq -n --arg track "$TRACK" --argjson rel "$RELEASE" \
  '{track: $track, releases: [$rel]}')"

api -X PUT -H "Content-Type: application/json" -d "$BODY" \
  "$BASE/$PACKAGE/edits/$EDIT_ID/tracks/$TRACK" >/dev/null
echo "track $TRACK set to $STATUS${USER_FRACTION:+ at $USER_FRACTION}"

# ----------------------------------------------------------------- 5. validate
api -X POST -H "Content-Length: 0" "$BASE/$PACKAGE/edits/$EDIT_ID:validate" >/dev/null
echo "edit validated"

if [[ "$VALIDATE_ONLY" -eq 1 ]]; then
  echo "validate-only: nothing published"
  exit 0
fi

# ------------------------------------------------------------------- 6. commit
COMMIT_URL="$BASE/$PACKAGE/edits/$EDIT_ID:commit"
if [[ "$NOT_FOR_REVIEW" -eq 1 ]]; then
  COMMIT_URL="$COMMIT_URL?changesNotSentForReview=true"
fi
api -X POST -H "Content-Length: 0" "$COMMIT_URL" >/dev/null
COMMITTED=1
echo "committed: versionCode $VERSION_CODE on track $TRACK ($STATUS)"
