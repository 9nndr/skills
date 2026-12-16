# Google Play Developer Publishing API v3 (raw)

Every endpoint, method, path, and size cap on this page is verified from the live
`androidpublisher:v3` discovery document (`revision: 20260805`, read 2026-08-05) at
`https://www.googleapis.com/discovery/v1/apis/androidpublisher/v3/rest`. Re-read that URL if you
need a field this page does not cover — it is public and needs no authentication.

- **Base URL:** `https://androidpublisher.googleapis.com/`
- **Scope:** `https://www.googleapis.com/auth/androidpublisher` (the only one)
- **Model, in Google's words:** *"the expected workflow is to 'insert' an Edit, make changes as
  necessary, and then 'commit' it."*

Nothing takes effect until commit. Edits are transactional and expire if abandoned. An edit
cannot be committed twice.

## Endpoints

All paths below are prefixed with `/androidpublisher/v3/applications/{packageName}`.

| Step | Method ID | HTTP | Path |
|---|---|---|---|
| 1 | `edits.insert` | POST | `/edits` |
| 2 | `edits.bundles.upload` | POST | `/edits/{editId}/bundles` |
| 2' | `edits.apks.upload` | POST | `/edits/{editId}/apks` |
| 3 | `edits.deobfuscationfiles.upload` | POST | `/edits/{editId}/apks/{apkVersionCode}/deobfuscationFiles/{deobfuscationFileType}` |
| 4 | `edits.tracks.update` | PUT | `/edits/{editId}/tracks/{track}` |
| 4' | `edits.tracks.patch` | PATCH | `/edits/{editId}/tracks/{track}` |
| 4'' | `edits.tracks.create` | POST | `/edits/{editId}/tracks` |
| 5 | `edits.listings.update` | PUT | `/edits/{editId}/listings/{language}` |
| 5' | `edits.images.upload` | POST | `/edits/{editId}/listings/{language}/{imageType}` |
| 6 | `edits.validate` | POST | `/edits/{editId}:validate` |
| 7 | `edits.commit` | POST | `/edits/{editId}:commit` |
| — | `edits.get` / `edits.delete` | GET / DELETE | `/edits/{editId}` |
| — | `edits.tracks.get` / `edits.tracks.list` | GET | `/edits/{editId}/tracks/{track}` / `/edits/{editId}/tracks` |
| — | `edits.testers.update` | PUT | `/edits/{editId}/testers/{track}` |
| — | `edits.details.update` | PUT | `/edits/{editId}/details` |
| — | `edits.countryavailability.get` | GET | `/edits/{editId}/countryAvailability/{track}` |
| — | `edits.images.deleteall` | DELETE | `/edits/{editId}/listings/{language}/{imageType}` |
| — | `edits.apks.addexternallyhosted` | POST | `/edits/{editId}/apks/externallyHosted` |
| — | `edits.expansionfiles.upload` | POST | `/edits/{editId}/apks/{apkVersionCode}/expansionFiles/{expansionFileType}` |

**Media uploads use a different host path.** Anything with a request body that is a file goes to
the `/upload/` prefix with `?uploadType=media`:

```
POST https://androidpublisher.googleapis.com/upload/androidpublisher/v3/applications/{packageName}/edits/{editId}/bundles?uploadType=media
Content-Type: application/octet-stream
```

Sending a bundle to the non-`/upload/` path fails with a confusing parse error.

## Upload size caps

| Endpoint | `maxSize` | Accepts |
|---|---|---|
| `edits.bundles.upload` | 53 687 091 200 (50 GiB) | `application/octet-stream` |
| `edits.apks.upload` | 10 737 418 240 (10 GiB) | `application/octet-stream` |
| `edits.deobfuscationfiles.upload` | 1 677 721 600 (1.6 GB) | `application/octet-stream` |
| `edits.images.upload` | 15 728 640 (15 MiB) | `image/*` |
| `edits.expansionfiles.upload` | 2 147 483 648 (2 GB) | `application/octet-stream` |

These are transport ceilings, not Play serving limits. A bundle can be accepted by the API and
still be rejected for exceeding the 4 GB per-install download cap. Check first:

```bash
bundletool build-apks --bundle=app.aab --output=app.apks --mode=universal
bundletool get-size total --apks=app.apks
```

## `imageType` enum

Verbatim path-parameter enum for `edits.images.upload`:

```
appImageTypeUnspecified
phoneScreenshots
sevenInchScreenshots
tenInchScreenshots
tvScreenshots
wearScreenshots
icon
featureGraphic
tvBanner
```

There is **no image type for Android Auto or Android XR**. Any claim that Auto screenshots can be
uploaded programmatically is wrong.

## Listing resource

`Listing` carries exactly `title`, `shortDescription`, `fullDescription`, `video`, `language`.
The schema declares **no `maxLength` on any field** — character limits are enforced server-side
at commit, not by the API contract. `video` is documented as *"URL of a promotional YouTube
video for the app."*

## Curl walkthrough

Get a token. `gcloud` is the least painful way to turn a service-account JSON key into a bearer
token in a shell:

```bash
export PACKAGE=com.example.app
export AAB=app/build/outputs/bundle/release/app-release.aab
export MAPPING=app/build/outputs/mapping/release/mapping.txt
export BASE=https://androidpublisher.googleapis.com/androidpublisher/v3/applications
export UPLOAD=https://androidpublisher.googleapis.com/upload/androidpublisher/v3/applications

gcloud auth activate-service-account --key-file=play-store-key.json
TOKEN=$(gcloud auth print-access-token \
  --scopes=https://www.googleapis.com/auth/androidpublisher)
AUTH="Authorization: Bearer $TOKEN"
```

### 1. Insert an edit

```bash
EDIT_ID=$(curl -sS -X POST -H "$AUTH" -H "Content-Length: 0" \
  "$BASE/$PACKAGE/edits" | jq -r '.id')
echo "editId=$EDIT_ID"
```

### 2. Upload the bundle

```bash
VERSION_CODE=$(curl -sS -X POST -H "$AUTH" \
  -H "Content-Type: application/octet-stream" \
  --data-binary "@$AAB" \
  "$UPLOAD/$PACKAGE/edits/$EDIT_ID/bundles?uploadType=media" | jq -r '.versionCode')
echo "versionCode=$VERSION_CODE"
```

The response is a `Bundle` resource with `versionCode` and `sha256`. Everything after this point
refers to the release by that `versionCode`.

### 3. Upload the mapping

```bash
curl -sS -X POST -H "$AUTH" \
  -H "Content-Type: application/octet-stream" \
  --data-binary "@$MAPPING" \
  "$UPLOAD/$PACKAGE/edits/$EDIT_ID/apks/$VERSION_CODE/deobfuscationFiles/proguard?uploadType=media"
```

### 4. Assign to a track

```bash
curl -sS -X PUT -H "$AUTH" -H "Content-Type: application/json" -d "{
  \"track\": \"internal\",
  \"releases\": [{
    \"name\": \"2.7.0 ($VERSION_CODE)\",
    \"versionCodes\": [\"$VERSION_CODE\"],
    \"status\": \"completed\",
    \"releaseNotes\": [
      {\"language\": \"en-US\", \"text\": \"Bug fixes and performance improvements.\"}
    ]
  }]
}" "$BASE/$PACKAGE/edits/$EDIT_ID/tracks/internal"
```

`versionCodes` are **strings** in JSON (int64), not numbers. And they *"must include version
codes to retain from previous releases"* — a track write replaces the release set, so list every
code that should stay installable.

### 5. Validate (optional but cheap)

```bash
curl -sS -X POST -H "$AUTH" -H "Content-Length: 0" \
  "$BASE/$PACKAGE/edits/$EDIT_ID:validate"
```

Validate performs every check commit performs and changes nothing. Use it in a dry-run pipeline.

### 6. Commit

```bash
curl -sS -X POST -H "$AUTH" -H "Content-Length: 0" \
  "$BASE/$PACKAGE/edits/$EDIT_ID:commit"
```

If the app has pending Console changes, this fails with a message telling you to set
`changesNotSentForReview`. Then:

```bash
curl -sS -X POST -H "$AUTH" -H "Content-Length: 0" \
  "$BASE/$PACKAGE/edits/$EDIT_ID:commit?changesNotSentForReview=true"
```

`changesNotSentForReview` is a commit query parameter used by both fastlane and
`r0adkll/upload-google-play`; the captured discovery document did not enumerate commit
parameters, so treat the exact spelling as `[unverified]` and read the error message it gives
you. Uploads committed this way sit unsubmitted until you press **Send for review** in the
Console.

### Abandon an edit

```bash
curl -sS -X DELETE -H "$AUTH" "$BASE/$PACKAGE/edits/$EDIT_ID"
```

Do this on any script failure path. Abandoned edits expire on their own, but leaving them around
makes concurrent pipelines harder to reason about.

## Scripts in this directory

- `upload_aab.py` — Python, `google-auth` + `requests`. Subcommands: `whoami`, `upload`,
  `promote`, `rollout`, `halt`.
- `upload_aab.sh` — bash + curl equivalent for `upload` only, using `gcloud` for the token.

## Rate

Google's own guidance: *"Don't publish alpha/beta updates more than once daily (production even
less frequently)."* The API is not mandatory — everything it does is available in Play Console;
it pays off for large artifact portfolios or many locales. The daily request quota was not
obtainable during research; do not quote a number.
