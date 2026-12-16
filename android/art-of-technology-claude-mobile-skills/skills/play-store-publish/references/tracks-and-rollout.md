# Tracks, promotion, and staged rollout

The `TrackRelease` schema quoted here is verified verbatim from the live `androidpublisher:v3`
discovery document (`revision: 20260805`, read 2026-08-05). Tester counts are `[snippet]` — Play
Console Help was unreachable during research; confirm those numbers in the Console.

## Tracks

| Track | API name | Audience | Notes |
|---|---|---|---|
| Internal testing | `internal` | up to **100 testers** `[snippet]` | Fastest propagation, minimal review |
| Closed testing | `alpha` (the default closed track) | Email lists / Google Groups | Additional **named** closed tracks are created with `edits.tracks.create` |
| Open testing | `beta` | Anyone, listed on Play | |
| Production | `production` | Everyone | |

The four default identifiers, verbatim from `supply/lib/supply.rb`:

```ruby
PRODUCTION = "production"
BETA       = "beta"
ALPHA      = "alpha"
INTERNAL   = "internal"
DEFAULTS   = [PRODUCTION, BETA, ALPHA, INTERNAL]
DEFAULT    = PRODUCTION
```

Note `DEFAULT = PRODUCTION`. Tools that follow supply's convention publish to production when no
track is given. Always pass the track explicitly.

A **named closed track** ("qa-team", "partners") must exist before you can write to it. Create it
in Play Console, or:

```
POST /androidpublisher/v3/applications/{packageName}/edits/{editId}/tracks
```

Writing to a track that does not exist returns a "track could not be found" error, not an
auto-create.

## `TrackRelease.status`

Verbatim enum descriptions from the discovery document:

| Value | Google's wording |
|---|---|
| `statusUnspecified` | Unspecified status. |
| `draft` | The release's APKs are not being served to users. |
| `inProgress` | The release's APKs are being served to a fraction of users, determined by `user_fraction`. |
| `halted` | The release's APKs will no longer be served to users. Users who already have these APKs are unaffected. |
| `completed` | The release will have no further changes. Its APKs are being served to all users, unless they are eligible to APKs of a more recent release. |

## Other verified `TrackRelease` fields

| Field | Verified constraint |
|---|---|
| `userFraction` | *"Fraction of users who are eligible for a staged release. 0 < fraction < 1. Can only be set when status is `inProgress` or `halted`."* A **double** — `0.05` is 5%, not 5 |
| `inAppUpdatePriority` | Integer **0–5**, 5 highest, default 0. **Cannot be updated once the release is rolled out** |
| `countryTargeting` | *"only allowed to be set for `inProgress` releases in the production track"* |
| `versionCodes` | *"Must include version codes to retain from previous releases."* |
| `releaseNotes` | List of `{language, text}` |
| `name` | Human-readable release name shown in Play Console |

### The `versionCodes` footgun

A track write **replaces** the release list; it does not merge. If a track currently serves
version codes 141 and 142 and you write a release containing only 143, codes 141 and 142 are
de-listed. Read the current track first and pass the union:

```bash
python3 references/upload_aab.py upload ... --retain-existing
```

or explicitly:

```bash
python3 references/upload_aab.py upload ... --retain 141 --retain 142
```

This matters most on production, where de-listing a code strands users who have not yet upgraded
past it.

### `inAppUpdatePriority`

Drives the in-app update API's `updatePriority`. Because it is immutable after rollout begins,
decide it at release-creation time:

| Value | Typical use |
|---|---|
| 0 | Default. No urgency signalled |
| 1–3 | Flexible update — nudge the user, let them keep using the app |
| 4–5 | Immediate update — block until installed (reserve for security fixes and hard server-side breaks) |

The value only has an effect if the app actually calls the Play In-App Updates API. Setting it
on a release for an app that does not integrate that API does nothing.

### `countryTargeting`

```json
{
  "status": "inProgress",
  "userFraction": 0.2,
  "versionCodes": ["143"],
  "countryTargeting": {
    "countries": ["NZ", "IE"],
    "includeRestOfWorld": false
  }
}
```

Production + `inProgress` only. The usual pattern is a small-market soak (NZ, IE) at 100% of
those countries before a global fractional rollout.

## Promotion

Promotion moves an existing `versionCode` to another track. It never re-uploads the binary — the
bundle is already stored against the app.

**API:** insert an edit, `PUT` the target track with the release containing that `versionCode`,
commit. That is all promotion is.

```bash
python3 references/upload_aab.py promote \
  --package com.example.app --key play-store-key.json \
  --version-code 143 --track production \
  --status inProgress --user-fraction 0.05 \
  --release-notes en-US="Fixes the sync crash." \
  --retain-existing
```

**fastlane:**

```bash
bundle exec fastlane run upload_to_play_store \
  track:internal track_promote_to:production version_code:143 \
  skip_upload_apk:true skip_upload_aab:true skip_upload_metadata:true \
  skip_upload_images:true skip_upload_screenshots:true skip_upload_changelogs:true
```

Promoting into a track does **not** remove the release from the source track. Internal keeps
serving 143 to internal testers unless you rewrite the internal track without it.

## Staged rollout lifecycle

```
draft ──► inProgress (userFraction 0.05)
             │
             ├─► inProgress (0.2) ─► inProgress (0.5) ─► completed
             │
             └─► halted ──► inProgress (resume at any fraction)
```

Widen:

```bash
python3 references/upload_aab.py rollout \
  --package com.example.app --key key.json \
  --version-code 143 --track production --user-fraction 0.5
```

Finish (goes to 100%):

```bash
python3 references/upload_aab.py rollout \
  --package com.example.app --key key.json \
  --version-code 143 --track production --complete
```

Halt — the emergency stop:

```bash
python3 references/upload_aab.py halt \
  --package com.example.app --key key.json \
  --version-code 143 --track production
```

Halting stops new users receiving the version. **Users who already installed it keep it** — a
halt is not a recall. To actually get users off a bad build you must ship a higher `versionCode`
with the fix. Rollout history in Play Console shows halt, resume, and percentage-change
timestamps.

`draft` is the one status that cannot carry a rollout percentage (fastlane enforces this too).

## Suggested rollout ladder

| Stage | Track | Status | Fraction | Gate |
|---|---|---|---|---|
| 1 | `internal` | `completed` | — | Smoke test on real devices; check the pre-launch report |
| 2 | `alpha` | `completed` | — | Closed testers for a few days; watch Android vitals |
| 3 | `beta` | `completed` | — | Open testing if the change is risky or user-visible |
| 4 | `production` | `inProgress` | 0.05 | Crash-free rate holds for 24h |
| 5 | `production` | `inProgress` | 0.2 → 0.5 | ANR and crash rates flat vs. previous release |
| 6 | `production` | `completed` | 1.0 | |

Google's own guidance: *"Don't publish alpha/beta updates more than once daily (production even
less frequently)."*
