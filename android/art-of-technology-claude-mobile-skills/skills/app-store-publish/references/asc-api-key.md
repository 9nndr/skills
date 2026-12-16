# App Store Connect API key

Confidence marks: `[verified]` = read off a primary vendor source on 2026-08-05. `[snippet]` =
secondary source only. `[unverified]` = not confirmed anywhere.

---

## 1. Create the key

`[verified: https://developer.apple.com/documentation/appstoreconnectapi/creating-api-keys-for-app-store-connect-api]`

1. App Store Connect → **Users and Access** → **Integrations** tab → **App Store Connect API** → **+**.
2. Assign a role (Admin, Developer, App Manager, Finance, Marketing, Sales, Customer Support …).
   *App Manager* or *Developer* is enough to upload; *Admin* is needed to manage provisioning.
3. Download the **`.p8` private key**. It can be downloaded **once**. Apple does not retain a copy —
   if it is lost, the only remedy is to revoke and generate a new one.
4. Record the **Key ID** (on the key's row) and the **Issuer ID** (shown once at the top of the Keys
   tab and shared across every key in the account).

### Where to put the file

`[verified: same page; search behaviour verified in TN3147]`

```
~/private_keys/AuthKey_ABC1234567.p8
~/.private_keys/AuthKey_ABC1234567.p8
~/.appstoreconnect/private_keys/AuthKey_ABC1234567.p8
```

The filename must be `AuthKey_<KEYID>.p8`. `altool` takes only the key **ID** and searches these
directories for the matching file — TN3147's example: "it might find a key file at
`~/.appstoreconnect/private_keys/AuthKey_T9GPZ92M7K.p8`."

```bash
mkdir -p ~/.appstoreconnect/private_keys
mv ~/Downloads/AuthKey_ABC1234567.p8 ~/.appstoreconnect/private_keys/
chmod 600 ~/.appstoreconnect/private_keys/AuthKey_ABC1234567.p8
```

---

## 2. Team key vs individual key

`[verified: fastlane docs app-store-connect-api.md]`

| | Team key | Individual key |
|---|---|---|
| Scope | All apps on the team, limited by the assigned role | The associated user's own access |
| Provisioning endpoints | **Yes — required for any provisioning access** | **No** |
| Sales and Finance | Yes | **No** |
| `notarytool` | Yes | **No** |

**Create the team key.** An individual key produces authentication failures that look like bad
credentials rather than like a scope problem, which is the single most time-wasting failure in this
whole area.

---

## 3. How each tool consumes it

| Tool | Flags | Confidence |
|---|---|---|
| `xcodebuild` | `-authenticationKeyPath <p8> -authenticationKeyID <id> -authenticationKeyIssuerID <uuid>` | `[snippet]` — quoting the man page |
| `xcrun altool` | `--apiKey <KEYID> --apiIssuer <ISSUER_UUID>` — the `.p8` is found by the search paths above | `[verified: TN3147]` |
| `xcrun notarytool` | `--key <path/to/AuthKey_X.p8> --key-id <KEYID> --issuer <ISSUER_UUID>` | `[verified: TN3147]` |
| `fastlane` | the `app_store_connect_api_key` action, a JSON key file, or an `api_key` hash | `[verified: fastlane docs]` |

Note the asymmetry: **altool takes the key ID, notarytool takes a path.**

---

## 4. fastlane

### The action

`[verified: fastlane docs app-store-connect-api.md]`

```ruby
lane :release do
  api_key = app_store_connect_api_key(
    key_id: "D383SF739",
    issuer_id: "6053b7fe-68a8-4acb-89be-165aa6465141",
    key_filepath: "./AuthKey_D383SF739.p8",
    duration: 1200,   # optional; MAXIMUM 1200 seconds
    in_house: false   # optional; may be required when using match/sigh
  )
  pilot(api_key: api_key)
end
```

The action also writes `Actions.lane_context[SharedValues::APP_STORE_CONNECT_API_KEY]`, so
downstream actions such as `pilot` pick it up with no argument at all `[verified]`.

### Env vars

All `[verified: fastlane/lib/fastlane/actions/app_store_connect_api_key.rb]`:

| Action param | Env var |
|---|---|
| `key_id` | `APP_STORE_CONNECT_API_KEY_KEY_ID` |
| `issuer_id` | `APP_STORE_CONNECT_API_KEY_ISSUER_ID` |
| `key_filepath` | `APP_STORE_CONNECT_API_KEY_KEY_FILEPATH` |
| `key_content` | `APP_STORE_CONNECT_API_KEY_KEY` |
| `is_key_content_base64` | `APP_STORE_CONNECT_API_KEY_IS_KEY_CONTENT_BASE64` |
| `duration` | `APP_STORE_CONNECT_API_KEY_DURATION` |
| `in_house` | `APP_STORE_CONNECT_API_KEY_IN_HOUSE` |
| `set_spaceship_token` | `APP_STORE_CONNECT_API_KEY_SET_SPACESHIP_TOKEN` |

On CI, pass the key as **base64 content** rather than a file — it survives secret storage cleanly:

```bash
base64 -i AuthKey_D383SF739.p8 | tr -d '\n'   # store the result as APP_STORE_CONNECT_API_KEY_KEY
```

then `is_key_content_base64: true` in the action.

### JSON key-file form

`[verified: fastlane docs]` — requires `key_id`, `issuer_id`, and `key` (**the contents** of the
`.p8`, newlines escaped). Optional: `duration` ≤ 1200, `in_house`.

```json
{
  "key_id": "D383SF739",
  "issuer_id": "6053b7fe-68a8-4acb-89be-165aa6465141",
  "key": "-----BEGIN PRIVATE KEY-----\nMIGT...\n-----END PRIVATE KEY-----",
  "duration": 1200,
  "in_house": false
}
```

Used as `pilot(api_key_path: "fastlane/asc_key.json")` or
`fastlane pilot distribute --api_key_path fastlane/asc_key.json` `[verified]`.

**`key_content` and `key_filepath` are invalid inside the JSON/hash form** — the hash form accepts
`filepath` instead `[verified]`. This mismatch is a common silent failure.

### Which fastlane tools accept the key

`[verified: fastlane docs]`

| Supports the API key | Does not |
|---|---|
| pilot, deliver, sigh, cert, match, download_dsyms, app_store_build_number | **produce** (Apple ID only, partial), **pem** |

precheck supports it **except for in-app purchases**.

### Other fastlane CI env vars

`[verified: fastlane docs best-practices/continuous-integration.md]`

- `FASTLANE_USER` / `FASTLANE_PASSWORD` — Apple ID fallback. Prefer the API key.
- `FASTLANE_APPLE_APPLICATION_SPECIFIC_PASSWORD` — needed with 2FA when pilot/deliver upload a
  binary using an Apple ID rather than an API key.
- `FASTLANE_SESSION` — a pre-generated `fastlane spaceauth` session, for 2FA accounts.
- `SPACESHIP_ONLY_ALLOW_INTERACTIVE_2FA` — prevents an interactive 2FA prompt on a headless runner.
- `LANG` / `LC_ALL` — must be a UTF-8 locale (`en_US.UTF-8`). Many CI images default to ASCII and
  fastlane breaks on non-ASCII changelog text.
- `MATCH_PASSWORD`, `FASTLANE_TEAM_ID`, `FASTLANE_TEAM_NAME` — see `ios-build-sign`.

**Prefer the API key over Apple ID + password**: no 2FA, better performance, documented API,
increased reliability `[verified]`.

---

## 5. Verify the key before anything else

There is no dedicated "test this key" command for altool. The cheapest real check is a validation
run against a build you already have:

```bash
xcrun altool --validate-app -f build/export/MyApp.ipa -t ios \
  --apiKey ABC1234567 --apiIssuer 6053b7fe-68a8-4acb-89be-165aa6465141 \
  --output-format xml
```

Authentication failures surface immediately and distinctly from binary problems. If the key is only
for notarization on macOS, `xcrun notarytool history` is the documented credential test
`[verified: TN3147]`.

Every downstream error is misleading until authentication passes. Check it first.
