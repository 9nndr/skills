# Service account and authentication

Research date: 2026-08-05. The OAuth scope, base URL, and API model below are verified from the
live `androidpublisher:v3` discovery document (`revision: 20260805`). The Console click-path is
`[unverified]` — `developers.google.com/android-publisher/getting_started` was unreachable
during research. Confirm the exact Console menu labels if they do not match.

## The one scope

```
https://www.googleapis.com/auth/androidpublisher
```

*"View and manage your Google Play Developer account"* — verified from the discovery document.
There is exactly one scope for the whole Publishing API. There is no read-only variant. Any
credential that can list your listings can also commit a production rollout, so treat the JSON
key as a production secret.

Base URL: `https://androidpublisher.googleapis.com/`

## Setup

### 1. Enable the API

```bash
gcloud config set project YOUR_PROJECT_ID
gcloud services enable androidpublisher.googleapis.com
```

Console equivalent: Google Cloud Console → APIs & Services → Library → *Google Play Android
Developer API* → Enable.

### 2. Create the service account and key

```bash
gcloud iam service-accounts create play-publisher \
  --display-name="Play Store Publisher"

gcloud iam service-accounts keys create play-store-key.json \
  --iam-account="play-publisher@YOUR_PROJECT_ID.iam.gserviceaccount.com"
```

The service account needs **no Google Cloud IAM roles**. Its authority comes entirely from the
Play Console grant in the next step. Do not grant it project Editor "to be safe".

Note the email address — you need it in step 3:

```bash
gcloud iam service-accounts list --format="value(email)"
```

### 3. Grant access in Play Console

Play Console → **Users and permissions** → **Invite new users** → paste the
`…@…iam.gserviceaccount.com` address.

Grant, at minimum:

- **App permissions**: add the specific app (or grant account-level access).
- **Releases**: *Release to testing tracks*, and *Release to production, exclude devices, and
  use Play App Signing* if the automation will touch production.
- **Store presence**: *Manage store presence* if the automation uploads listings, screenshots,
  or changelogs.

Older documentation routes this through **Setup → API access**; on current Console versions the
Users and permissions page is the one that works.

Grants take a few minutes to propagate. A service account created and invited seconds ago will
return 401 or 403. This is the single most common false alarm — wait and retry once before
debugging anything else.

### 4. Verify

```bash
fastlane run validate_play_store_json_key json_key:fastlane/play-store-key.json
```

Or without Ruby, using the Python uploader in this directory:

```bash
python3 references/upload_aab.py whoami \
  --package com.example.app \
  --key play-store-key.json
```

(`whoami` inserts an edit and immediately deletes it — the cheapest round-trip that proves both
authentication and app-level authorisation.)

Or with raw curl:

```bash
gcloud auth activate-service-account --key-file=play-store-key.json
TOKEN=$(gcloud auth print-access-token \
  --scopes=https://www.googleapis.com/auth/androidpublisher)

curl -s -X POST \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Length: 0" \
  "https://androidpublisher.googleapis.com/androidpublisher/v3/applications/com.example.app/edits"
```

A JSON body containing `id` and `expiryTimeSeconds` means auth works. Delete the edit afterwards:

```bash
curl -s -X DELETE -H "Authorization: Bearer $TOKEN" \
  "https://androidpublisher.googleapis.com/androidpublisher/v3/applications/com.example.app/edits/$EDIT_ID"
```

## Key storage

| Context | How |
|---|---|
| Local dev | `fastlane/play-store-key.json`, gitignored. Reference it from `Appfile` with `json_key_file(...)` |
| fastlane env | `SUPPLY_JSON_KEY` (path) or `SUPPLY_JSON_KEY_DATA` (the JSON itself, for CI) |
| GitHub Actions | Repository secret holding the raw JSON; pass as `serviceAccountJsonPlainText: ${{ secrets.SERVICE_ACCOUNT_JSON }}` |
| Any CI | Prefer injecting the JSON body as a secret env var over writing a file to disk |

Add to `.gitignore`:

```
*.json.key
play-store-key.json
fastlane/play-store-key.json
keystore.properties
*.jks
```

Never echo the key, never pass it as a command-line argument that lands in shell history or a
process list, and never let an agent print its contents while debugging.

## Rotation

```bash
# create the replacement
gcloud iam service-accounts keys create play-store-key-new.json \
  --iam-account="play-publisher@YOUR_PROJECT_ID.iam.gserviceaccount.com"

# roll it into CI secrets, verify a publish, then list and delete the old one
gcloud iam service-accounts keys list \
  --iam-account="play-publisher@YOUR_PROJECT_ID.iam.gserviceaccount.com"

gcloud iam service-accounts keys delete KEY_ID \
  --iam-account="play-publisher@YOUR_PROJECT_ID.iam.gserviceaccount.com"
```

Rotating the service-account key has nothing to do with the app signing key or the upload key.
Those are separate and live in Play App Signing / your keystore.

## Permission failure modes

| Response | Meaning | Fix |
|---|---|---|
| `401` `Invalid Credentials` | Token invalid, expired, wrong scope, or clock skew on the runner | Re-mint the token; confirm the scope string exactly; check system time |
| `403` `The current user has insufficient permissions to perform the requested operation` | Service account not invited, or invited without app access | Add the app under App permissions in Play Console |
| `403` `Google Play Android Developer API has not been used in project N before or it is disabled` | API not enabled in the Cloud project the key belongs to | `gcloud services enable androidpublisher.googleapis.com` in **that** project |
| `404` `No application was found for the given package name` | Wrong package name, or the app was never created in Play Console | Create the app in the Console first — the API cannot create apps |
| Intermittent `403` right after setup | Grant propagation | Wait a few minutes, retry once |

The API cannot create an application. The app must exist in Play Console, with the package name
already claimed by a manual first upload or by creating the app entry, before any of this works.
