# App Store Connect API key — the `.p8`, key ID, issuer ID

Confidence legend: `[verified]` read from a primary source on 2026-08-05, `[snippet]` search-result
excerpt only, `[unverified]` model knowledge. **Every fastlane environment variable name in §5 was
read from fastlane's own source and is `[verified]`.** Quote them exactly; a near-miss like
`APP_STORE_CONNECT_KEY_ID` is silently ignored and produces an authentication error three steps
later.

## 1. Create the key

`[verified: https://developer.apple.com/documentation/appstoreconnectapi/creating-api-keys-for-app-store-connect-api]`

1. App Store Connect → **Users and Access** → **Integrations** tab → **App Store Connect API** → **+**
2. Assign a role — Admin, Developer, App Manager, Finance, Marketing, Sales, Customer Support.
   For build upload and provisioning, **App Manager** or **Admin**.
3. Download the **`.p8` private key**. **It can only be downloaded once.** Apple does not retain a
   copy; a lost key must be revoked and regenerated.
4. Record the **Key ID** (10 characters, next to the key) and the **Issuer ID** (a UUID shown once
   at the top of the Keys tab, shared across every key in the account).

You now hold three secrets, and all three are needed together:

| Value | Shape | Example |
|---|---|---|
| Key ID | 10 alphanumeric characters | `ABC1234567` |
| Issuer ID | UUID | `6053b7fe-68a8-4acb-89be-165aa6465141` |
| Private key | PEM, `-----BEGIN PRIVATE KEY-----` | `AuthKey_ABC1234567.p8` |

## 2. Team key, not individual key

`[verified: https://raw.githubusercontent.com/fastlane/docs/master/docs/app-store-connect-api.md]`

- **Team key** — access to all apps, scoped by role. **Required for any provisioning-related API
  access.** This is the one to create.
- **Individual key** — the associated user's own access. Individual keys **cannot** use Provisioning
  endpoints, cannot access Sales and Finance, and cannot use `notarytool`.

If `match` or `sigh` returns a permissions error against a key that looks correct, check whether it
is an individual key. That failure mode looks exactly like a bad role.

## 3. Where the file goes

`[verified: the creating-api-keys page above, and
https://developer.apple.com/documentation/technotes/tn3147-migrating-to-the-latest-notarization-tool]`

Apple's documented search locations, named `AuthKey_<KEYID>.p8`:

```
~/private_keys/AuthKey_ABC1234567.p8
~/.private_keys/AuthKey_ABC1234567.p8
~/.appstoreconnect/private_keys/AuthKey_ABC1234567.p8
```

`altool` searches these paths by key ID — TN3147: *"`altool` uses the key ID to search for the key's
`.p8` file. For example, it might find a key file at
`~/.appstoreconnect/private_keys/AuthKey_T9GPZ92M7K.p8`."* `[verified]`

`xcodebuild` does **not** search; it takes an explicit path via `-authenticationKeyPath`, so the
file can live anywhere, including a temp directory that is deleted at the end of the job. On CI that
is the better choice.

```bash
chmod 600 ~/private_keys/AuthKey_ABC1234567.p8
```

## 4. Never commit it

The `.p8` is a private key that can upload builds, mutate provisioning, and — depending on the role
— read finance reports. It is not a password; it cannot be rotated by changing a string.

This plugin's `.gitignore` already blocks both `AuthKey_*.p8` and the broader `*.p8`. That prevents
an accidental `git add`; it does not make the file safe. Rules:

- Store it in a secret manager or CI secret, base64-encoded, never in the repo and never in a
  Dockerfile.
- Write it to disk only inside the build job, under `$RUNNER_TEMP`, and delete it in a cleanup step
  that runs `if: always()`.
- Never `cat` it, never `echo` it, never let it reach a log. Add `::add-mask::` for its contents if
  it must pass through a shell variable.
- If it leaks, revoke it in App Store Connect immediately. Revocation is instant and the only cure.

Base64 for a CI secret — **no line wrapping**, or the decode produces a corrupt key:

```bash
# Linux
base64 -w0 AuthKey_ABC1234567.p8 > key.b64
# macOS (no -w flag)
base64 -i AuthKey_ABC1234567.p8 | tr -d '\n' > key.b64
```

Then delete `key.b64` once it is pasted into the secret — it is the key in another coat.

Reconstruct it in the job:

```bash
mkdir -p "$RUNNER_TEMP/private_keys"
printf '%s' "$ASC_KEY_P8_BASE64" | base64 --decode \
  > "$RUNNER_TEMP/private_keys/AuthKey_${ASC_KEY_ID}.p8"
chmod 600 "$RUNNER_TEMP/private_keys/AuthKey_${ASC_KEY_ID}.p8"
```

## 5. The exact names each tool wants

### `xcodebuild`

Three flags, all required together `[snippet — quoting the `xcodebuild` man page; the flag names are
certain, the wording is second-hand]`:

```bash
-authenticationKeyPath     /abs/path/to/AuthKey_ABC1234567.p8
-authenticationKeyID       ABC1234567
-authenticationKeyIssuerID 6053b7fe-68a8-4acb-89be-165aa6465141
```

These are the **only** supported way to use `-allowProvisioningUpdates` on a machine with no
signed-in Xcode account `[unverified]`. Without them, xcodebuild falls back to the Xcode account
store, which on a fresh runner is empty.

`-authenticationKeyPath` wants an absolute path. A relative path resolves against xcodebuild's
working directory, which is not always yours.

### `xcrun altool`

```bash
--apiKey    ABC1234567
--apiIssuer 6053b7fe-68a8-4acb-89be-165aa6465141
```

`[verified: TN3147 documents `--apiKey`/`--apiIssuer` as altool credentials]`. There is no path
flag — the `.p8` must be in one of the §3 search directories. Upload itself belongs to the
`app-store-publish` skill; it is listed here only so the credential shape is in one place.

### `xcrun notarytool` (macOS distribution only — not used for iOS)

```bash
--key /path/to/AuthKey_ABC1234567.p8  --key-id ABC1234567  --issuer 6053b7fe-…
```

`[verified: TN3147]`. Individual (non-team) keys cannot use notarytool `[verified: fastlane
app-store-connect-api.md]`.

### fastlane

Environment variable names, **all verified** against
`[verified: https://raw.githubusercontent.com/fastlane/fastlane/master/fastlane/lib/fastlane/actions/app_store_connect_api_key.rb]`:

| `app_store_connect_api_key` parameter | Environment variable |
|---|---|
| `key_id` | `APP_STORE_CONNECT_API_KEY_KEY_ID` |
| `issuer_id` | `APP_STORE_CONNECT_API_KEY_ISSUER_ID` |
| `key_filepath` | `APP_STORE_CONNECT_API_KEY_KEY_FILEPATH` |
| `key_content` | `APP_STORE_CONNECT_API_KEY_KEY` |
| `is_key_content_base64` | `APP_STORE_CONNECT_API_KEY_IS_KEY_CONTENT_BASE64` |
| `duration` | `APP_STORE_CONNECT_API_KEY_DURATION` |
| `in_house` | `APP_STORE_CONNECT_API_KEY_IN_HOUSE` |
| `set_spaceship_token` | `APP_STORE_CONNECT_API_KEY_SET_SPACESHIP_TOKEN` |

Note the doubled `KEY_KEY` in `APP_STORE_CONNECT_API_KEY_KEY_ID` and
`APP_STORE_CONNECT_API_KEY_KEY_FILEPATH`. It looks like a typo. It is not.

Other fastlane CI environment variables `[verified:
https://raw.githubusercontent.com/fastlane/docs/master/docs/best-practices/continuous-integration.md]`:

| Variable | Purpose |
|---|---|
| `FASTLANE_USER` | App Store Connect / Developer Portal user |
| `FASTLANE_PASSWORD` | its password |
| `MATCH_PASSWORD` | match repo encryption passphrase |
| `FASTLANE_APPLE_APPLICATION_SPECIFIC_PASSWORD` | app-specific password, needed with 2FA when pilot/deliver upload a binary |
| `FASTLANE_SESSION` | pre-generated session from `fastlane spaceauth`, for 2FA accounts |
| `LANG` / `LC_ALL` | must be a UTF-8 locale, e.g. `en_US.UTF-8` |
| `SPACESHIP_ONLY_ALLOW_INTERACTIVE_2FA` | prevents interactive 2FA prompts in non-interactive mode |

Plus `FASTLANE_TEAM_ID` / `FASTLANE_TEAM_NAME` `[verified:
https://raw.githubusercontent.com/fastlane/fastlane/master/match/lib/match/options.rb]`.

With an API key you need **none** of `FASTLANE_USER`, `FASTLANE_PASSWORD`,
`FASTLANE_APPLE_APPLICATION_SPECIFIC_PASSWORD`, or `FASTLANE_SESSION`. fastlane's own reasons to
prefer the key: no 2FA, better performance, documented API, increased reliability `[verified:
fastlane app-store-connect-api.md]`.

Set `LANG` and `LC_ALL` regardless. Many CI images default to ASCII and the Ruby tooling breaks in
ways that do not look locale-related `[verified: fastlane continuous-integration.md]`.

## 6. fastlane usage forms

Action form `[verified: fastlane app-store-connect-api.md]`:

```ruby
lane :release do
  api_key = app_store_connect_api_key(
    key_id:                "D383SF739",
    issuer_id:             "6053b7fe-68a8-4acb-89be-165aa6465141",
    key_content:           ENV.fetch("APP_STORE_CONNECT_API_KEY_KEY"),
    is_key_content_base64: true,
    duration:              1200,   # optional, MAXIMUM 1200 seconds
    in_house:              false   # optional, may be required when using match/sigh
  )
  sync_code_signing(type: "appstore", readonly: is_ci, api_key: api_key)
end
```

`duration` is capped at 1200 seconds `[verified: same]`. It also populates
`Actions.lane_context[SharedValues::APP_STORE_CONNECT_API_KEY]`, so downstream actions pick it up
with no argument `[verified: same]`.

JSON-file form — requires `key_id`, `issuer_id`, and `key` holding the **contents** of the `.p8`;
`duration` (≤1200) and `in_house` optional `[verified: same]`:

```json
{
  "key_id": "D383SF739",
  "issuer_id": "6053b7fe-68a8-4acb-89be-165aa6465141",
  "key": "-----BEGIN PRIVATE KEY-----\nMIGT...\n-----END PRIVATE KEY-----",
  "duration": 1200,
  "in_house": false
}
```

Used as `pilot(api_key_path: "fastlane/D383SF739.json")`. Note that `key_content` and `key_filepath`
are **invalid** inside the hash/JSON form — the hash form accepts `filepath` instead `[verified:
same]`. This JSON file is as sensitive as the `.p8`; the plugin `.gitignore` blocks `api_key*.json`.

## 7. Which fastlane tools accept the key

`[verified: fastlane app-store-connect-api.md]`

| Tool | API key support |
|---|---|
| pilot, deliver, sigh, cert, match, download_dsyms, app_store_build_number | **Yes** |
| precheck | Yes, except for in-app purchases |
| produce | **No** — Apple ID only, partial support |
| pem | **No** |

## 8. Verifying the key works before you need it

Cheapest possible check, before an hour-long build depends on it:

```bash
fastlane run app_store_build_number \
  api_key_path:fastlane/asc_key.json \
  app_identifier:com.example.myapp \
  live:false
```

If that returns a number, the key, the issuer ID, the role, and the app record are all correct. If
it fails, every later error message is misleading — fix authentication first.

## 9. Checklist

- [ ] Team key, not individual key
- [ ] Role is App Manager or Admin
- [ ] Key ID, issuer ID and `.p8` all captured; the `.p8` is backed up somewhere that is not a repo
- [ ] File named `AuthKey_<KEYID>.p8`, mode `600`
- [ ] Base64 in CI produced with no line wrapping; local `.b64` deleted
- [ ] Cleanup step deletes the key file with `if: always()`
- [ ] Environment variable names copied character-for-character from §5
