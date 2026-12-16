# Credentials: the complete set, storage, and pre-flight verification

Six secrets buy full unattended release automation. There is no seventh, and no partial substitute.
This page is the shopping list, the storage rules, and — the part that saves the most time — a
one-line check per credential that proves it works **before** a release run consumes a build number
against it.

Marks: `[plugin: path]` — taken from that page in this plugin, inheriting its confidence mark.
`[unverified]` — reasoned here.

---

## 1. The set

### Android

| # | Secret | Comes from | GitHub secret name |
| :--- | :--- | :--- | :--- |
| 1 | **Play service-account JSON** | GCP → IAM → Service Accounts → Keys → Add key → JSON. Then **invite the `…iam.gserviceaccount.com` address in Play Console → Users and permissions** | `SERVICE_ACCOUNT_JSON` — the raw JSON body |
| 2 | **Upload keystore** | `keytool -genkeypair` (`android-build-sign`), base64 of the `.jks` | `UPLOAD_KEYSTORE_BASE64` |
| 3 | **Keystore credentials** | Chosen when the keystore is created | `UPLOAD_KEYSTORE_PASSWORD`, `UPLOAD_KEY_ALIAS`, `UPLOAD_KEY_PASSWORD` |

The service account needs **no Google Cloud IAM roles** — its authority comes entirely from the Play
Console grant. *"Do not grant it project Editor 'to be safe'"*
`[plugin: skills/play-store-publish/references/service-account.md]`.

Minimum Play Console grants, from that same page:

- **App permissions** — the specific app, or account-level access.
- **Releases** — *Release to testing tracks*; add *Release to production, exclude devices, and use
  Play App Signing* only if the automation will touch production.
- **Store presence** — *Manage store presence*, only if the automation uploads listings, screenshots,
  or changelogs.

Grant the minimum. There is exactly **one** OAuth scope for the whole Publishing API
(`https://www.googleapis.com/auth/androidpublisher`) with **no read-only variant**, so *"any
credential that can list your listings can also commit a production rollout"* — same page,
`[verified]` from the discovery document there. The Console grant is the only place scope narrowing
happens.

### iOS

| # | Secret | Comes from | GitHub secret name |
| :--- | :--- | :--- | :--- |
| 4 | **Apple distribution certificate + private key** | Developer portal or `fastlane match`, exported as a `.p12` | `DIST_CERT_P12_BASE64`, `DIST_CERT_P12_PASSWORD` |
| 5 | **Provisioning profile** (+ team id) | `match`, or the portal | `PROVISIONING_PROFILE_BASE64`, `APPLE_TEAM_ID` |
| 6 | **App Store Connect API key** | App Store Connect → Users and Access → Integrations → App Store Connect API → **+** | `ASC_KEY_P8_BASE64`, `ASC_KEY_ID`, `ASC_ISSUER_ID` |

Names 4–6 are the spellings used in
`[plugin: skills/ios-build-sign/references/github-actions.md]`. If the project uses `match` instead of
raw `.p12` import, replace 4 and 5 with `MATCH_PASSWORD` and `MATCH_GIT_PRIVATE_KEY` — also from that
page.

**Three facts about the ASC key that are worth more than the rest of this section**
(`[plugin: skills/app-store-publish/references/asc-api-key.md]`):

1. **Team key, not individual.** An individual key cannot use the provisioning endpoints, Sales and
   Finance, or `notarytool`, and *"produces authentication failures that look like bad credentials
   rather than like a scope problem — the single most time-wasting failure in this whole area."*
   `[verified]` there.
2. **The `.p8` downloads once.** Apple retains no copy. Lost means revoke and regenerate. `[verified]`
   there. Base64 it into a secret store the same minute it is downloaded.
3. **The filename and location matter.** `altool` takes only the key **ID** and searches
   `~/private_keys/`, `~/.private_keys/`, `~/.appstoreconnect/private_keys/` for
   `AuthKey_<KEYID>.p8`. `[verified]` there. A key in the wrong directory fails as an auth error.

### Keystore secret naming

One spelling across this plugin. Both Android workflow references —
`skills/android-build-sign/references/github-actions.md` and
`skills/play-store-publish/references/github-actions.md` — use:

| Secret | Contents |
| :--- | :--- |
| `UPLOAD_KEYSTORE_BASE64` | the `.jks`, base64, unwrapped |
| `UPLOAD_KEYSTORE_PASSWORD` | store password |
| `UPLOAD_KEY_ALIAS` | key alias, e.g. `upload` |
| `UPLOAD_KEY_PASSWORD` | key password |

`UPLOAD_*` because it says *which* key it is — the upload key, not the app signing key Google holds.
Nothing platform-side requires these names; they are this plugin's convention, and the shorter
`KEYSTORE_*` / `KEY_*` spelling is equally valid and common in the wild. When editing an existing
repo, read the names out of the workflow that is already there and do not rename secrets as a side
effect of an unrelated change. A renamed secret is an outage.

---

## 2. Storage

### Base64, and the newline that breaks everything

Binary secrets (`.jks`, `.p12`, `.mobileprovision`, `.p8`) must be base64 with **no line wrapping and
no trailing newline**:

```bash
base64 -w0 upload.jks                      # GNU / Linux
base64 -i upload.jks | tr -d '\n'          # macOS / BSD
```

macOS `base64` has no `-w`; GNU `base64` has no `-i`. Use the right one for the host, and never write
a pipeline that works on only one of them without saying so.
`[plugin: skills/app-store-publish/references/asc-api-key.md §4]` uses the macOS form.

Verify a round trip before pasting anything into a secret store:

```bash
base64 -w0 upload.jks > upload.jks.b64
base64 -d upload.jks.b64 > /tmp/rt.jks && cmp upload.jks /tmp/rt.jks && echo "round trip OK"
rm -f /tmp/rt.jks
```

A wrapped or newline-terminated secret decodes to a corrupt file, and the error names the *file*, not
the encoding — which is why this failure eats an afternoon. `.b64` files are already gitignored by
this repo's `.gitignore`; delete them anyway once the secret is stored.

The service-account JSON is **text** — store the raw JSON body, not base64. `r0adkll/upload-google-play`
takes it as `serviceAccountJsonPlainText`
`[plugin: skills/play-store-publish/references/github-actions.md]`, and fastlane takes it as
`SUPPLY_JSON_KEY_DATA`.

### Setting GitHub secrets

```bash
gh secret set UPLOAD_KEYSTORE_BASE64      < upload.jks.b64
gh secret set SERVICE_ACCOUNT_JSON        < play-store-key.json
gh secret set ASC_KEY_P8_BASE64           < AuthKey_ABC1234567.p8.b64
gh secret set ASC_KEY_ID                  --body "ABC1234567"
gh secret list
```

Read from a file or stdin — never `--body "$(cat secret)"`, which puts the value in the process table
and in shell history. `gh secret list` prints names only, which is what makes it safe for an agent to
run and quote.

**Prefer an environment secret with required reviewers over a plain repository secret** for anything
that can reach production. Both this plugin's workflow references say so
(`[plugin: skills/ios-build-sign/references/github-actions.md]`,
`[plugin: skills/android-build-sign/references/github-actions.md]`): repository secrets are readable
by any workflow in the repo, including one added by a pull request that changes the workflow file.

### Local files, and where each tool looks

| Credential | Local location | Read by |
| :--- | :--- | :--- |
| ASC `.p8` | `~/.appstoreconnect/private_keys/AuthKey_<KEYID>.p8`, `chmod 600` | `altool` (by key ID), `notarytool` (by path), `xcodebuild` (by path) |
| ASC JSON key file | `fastlane/asc_key.json` | `pilot`/`deliver` via `--api_key_path` |
| Play service account | `fastlane/play-store-key.json` | `supply` via `Appfile` `json_key_file(...)` |
| Upload keystore | `~/.android-keystores/<app>-upload.jks` — **outside the repo** | Gradle `signingConfigs` |
| Keystore credentials | `keystore.properties` (gitignored) or env vars | Gradle |

The ASC JSON key-file form has a trap: **`key_content` and `key_filepath` are invalid inside it** —
the hash form accepts `filepath` instead, *"a common silent failure"*
`[plugin: skills/app-store-publish/references/asc-api-key.md §4]` `[verified]` there.

### Never

- Never commit any of these. This repo's `.gitignore` blocks `*.jks`, `*.p8`, `*.p12`,
  `*service-account*.json`, `play-store-key*.json`, `keystore.properties`, `*.pem`, and `*.b64` — but
  *"that stops a commit, not a leak"* `[plugin: skills/ios-build-sign/SKILL.md]`.
- Never pass a password as a command-line argument outside a script fed from a secret manager — it
  lands in shell history and the process table
  `[plugin: skills/android-build-sign/SKILL.md]`.
- Never echo a credential while debugging. The instinct to `cat` the key to "check it looks right" is
  exactly how keys end up in CI logs, which are retained and often world-readable.
- Never write a real-looking placeholder. A fake `.p8` produces a confusing failure three steps later
  instead of a clear one now.

---

## 3. Pre-flight verification

Run these before the release run. Every downstream error is misleading until authentication passes
`[plugin: skills/play-store-publish/SKILL.md]` — so this is not optional politeness, it is the
cheapest debugging you will ever do.

`mobile-release-doctor` reports **presence** for all of it in one call. These commands report
**validity**, which is the different and more useful question.

### 1. Play service-account JSON

```bash
fastlane run validate_play_store_json_key json_key:fastlane/play-store-key.json
```

Without Ruby, the plugin's own uploader does a real round trip — it inserts an edit and immediately
deletes it, *"the cheapest round-trip that proves both authentication and app-level authorisation"*
`[plugin: skills/play-store-publish/references/service-account.md]`:

```bash
python3 skills/play-store-publish/references/upload_aab.py whoami \
  --package com.example.app --key play-store-key.json
```

| Failure | Meaning |
| :--- | :--- |
| `401 Invalid Credentials` | Token invalid/expired, wrong scope, or **clock skew on the runner** |
| `403 insufficient permissions` | Service account not invited, or invited without app access |
| `403 … API has not been used in project N` | `gcloud services enable androidpublisher.googleapis.com` in **that** project |
| `404 No application was found` | Wrong package name, or the app was never created in Play Console — a HUMAN step |
| Intermittent `403` right after setup | **Grant propagation. Wait a few minutes and retry once before debugging anything.** This is the single most common false alarm |

### 2. Upload keystore and passwords

```bash
keytool -list -v -keystore ~/.android-keystores/myapp-upload.jks -alias upload
```

Prompts for the password, so it proves the store password and the alias in one call. Confirm the
validity date is beyond **October 22, 2033** — Play's floor
`[plugin: skills/android-build-sign/SKILL.md]`.

Against a built artifact, to prove the build actually used this key:

```bash
keytool -printcert -jarfile app/build/outputs/bundle/release/app-release.aab
```

Compare the SHA-256 against Play Console → Release → Setup → App signing → **Upload key
certificate**. A mismatch is the *"signed with the wrong key"* rejection
`[plugin: skills/play-store-publish/SKILL.md]`, and it is a comparison, not a guess.

### 3. Apple distribution certificate

```bash
security find-identity -v -p codesigning | grep "Apple Distribution"
```

Zero results means release signing will fail no matter what else is right — **`Apple Development` is
not a substitute**. Verify the base64 secret decodes to an importable `.p12` before trusting CI:

```bash
base64 -d "$DIST_CERT_P12_BASE64_FILE" > /tmp/c.p12 && \
  openssl pkcs12 -info -in /tmp/c.p12 -nokeys -passin pass:"$DIST_CERT_P12_PASSWORD" | \
  grep -E 'subject|issuer'
rm -f /tmp/c.p12
```

Confirm the private key came with it (`-nokeys` omitted shows a `PRIVATE KEY` block). A certificate
without its key signs nothing and imports without complaint.

### 4. App Store Connect API key

There is no dedicated "test this key" command for `altool`. The cheapest real check is a validation
run against a build you already have `[plugin: skills/app-store-publish/references/asc-api-key.md §5]`:

```bash
xcrun altool --validate-app -f build/export/MyApp.ipa -t ios \
  --apiKey "$ASC_KEY_ID" --apiIssuer "$ASC_ISSUER_ID" --output-format xml
```

Authentication failures surface immediately and distinctly from binary problems. `--validate-app`
**consumes no build number**, which is what makes it the right pre-flight.

If the key is only for macOS notarization, `xcrun notarytool history` is the documented credential
test `[verified: TN3147]` per that page.

| Failure | Meaning |
| :--- | :--- |
| `401` / "Unable to authenticate" | **Individual key instead of a team key**, wrong issuer id, or the `.p8` is not in a searched directory `[plugin: skills/app-store-publish/SKILL.md §4]` |
| Auth OK, upload rejected | A binary problem, not a credential problem. Switch to the ITMS table |

### 5. Provisioning profile

```bash
security cms -D -i profile.mobileprovision | plutil -p - | \
  grep -E 'application-identifier|ExpirationDate|ProvisionedDevices|get-task-allow'
```

Pass criteria for App Store distribution `[plugin: skills/ios-build-sign/SKILL.md]`: no
`ProvisionedDevices`, `get-task-allow` false, `application-identifier` matching every bundle in the
archive, expiry beyond the release date.

### 6. GitHub secrets

```bash
gh secret list
```

Names only. Diff that against the `${{ secrets.* }}` references in the workflow — a missing secret
resolves to an **empty string**, not an error, so the job fails somewhere unrelated with a confusing
message. This diff is the single highest-value CI check in this file:

```bash
grep -rhoE 'secrets\.[A-Z0-9_]+' .github/workflows/ | sed 's/secrets\.//' | sort -u > /tmp/wanted
gh secret list | awk '{print $1}' | sort -u > /tmp/have
comm -23 /tmp/wanted /tmp/have    # referenced by a workflow but not set
```

Also watch for `${{ SERVICE_ACCOUNT_JSON }}` written without the `secrets.` prefix — it resolves to
nothing, and it is called out explicitly in
`[plugin: skills/play-store-publish/references/github-actions.md]`.

---

## 4. Rotation

Rotating the Play **service-account key** has nothing to do with the app signing key or the upload
key `[plugin: skills/play-store-publish/references/service-account.md]`, which is worth stating
because the words look similar and the consequences do not.

```bash
gcloud iam service-accounts keys create play-store-key-new.json \
  --iam-account="play-publisher@PROJECT.iam.gserviceaccount.com"
# roll into CI secrets, verify one publish end to end, THEN:
gcloud iam service-accounts keys list  --iam-account="…"
gcloud iam service-accounts keys delete KEY_ID --iam-account="…"
```

Order matters: new key → CI updated → one successful publish → old key deleted. Deleting first is an
outage.

| What | Rotation | Blast radius |
| :--- | :--- | :--- |
| Play service-account key | Any time, safely | CI only |
| ASC API key | Revoke and create; `.p8` is single-download | CI only |
| Upload keystore | Requires a Play upload-key reset — HUMAN | One app |
| Apple distribution certificate | A team gets **one**; revoking invalidates existing profiles | **Every app on the team** |
| App signing key (Play-held) | Effectively never | Users cannot update |

The bottom two rows are why certificate work is GATE and not AUTO+CRED. See `idempotency.md` §2.
