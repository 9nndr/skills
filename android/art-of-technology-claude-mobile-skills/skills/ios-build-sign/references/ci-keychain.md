# CI keychain setup

Confidence legend: `[verified]` read from a primary source on 2026-08-05, `[snippet]` search-result
excerpt only, `[unverified]` model knowledge. **Every `security` invocation and flag in §2 was read
out of fastlane's own source** — `create_keychain.rb` and `keychain_importer.rb` — so the sequence
is what fastlane actually runs, not a reconstruction.

## 1. Why this exists

A macOS CI runner has a login keychain that is either locked or not the one `codesign` will look in.
Importing a `.p12` into it and calling `codesign` produces one of two outcomes, both bad:

- **A GUI password prompt** on a machine with no GUI. The build hangs until the job timeout.
- **`errSecInternalComponent`** from codesign, which is the same problem reported as an error
  instead of a hang.

The cure is a purpose-built keychain, unlocked for the life of the job, with an explicit
**partition list** granting `codesign` access to the imported private key without prompting.

## 2. The sequence

Reproduce this exactly. Each line is doing something load-bearing.

```bash
set -euo pipefail

KEYCHAIN="$RUNNER_TEMP/build.keychain-db"
KEYCHAIN_PASSWORD="$(uuidgen)"          # fastlane's setup_ci uses an empty password; a random
                                        # one is equally fine as long as you keep it in a variable

# Create it, make it the default, unlock it, and stop it re-locking mid-build.
security create-keychain    -p "$KEYCHAIN_PASSWORD" "$KEYCHAIN"
security default-keychain   -s "$KEYCHAIN"
security unlock-keychain    -p "$KEYCHAIN_PASSWORD" "$KEYCHAIN"
security set-keychain-settings -lut 21600 "$KEYCHAIN"          # lock on sleep, 6h idle timeout

# Put it on the search list WITHOUT evicting the existing user keychains — those hold the
# Apple intermediate certificates the chain has to build through.
security list-keychains -s "$KEYCHAIN" $(security list-keychains -d user | tr -d '"')

# Import the Apple Distribution certificate and its private key.
security import cert.p12 \
  -k "$KEYCHAIN" \
  -P "$P12_PASSWORD" \
  -T /usr/bin/codesign \
  -T /usr/bin/security \
  -T /usr/bin/productbuild \
  -T /usr/bin/productsign

# CRITICAL. Without this, codesign triggers a blocking GUI password prompt.
security set-key-partition-list \
  -S apple-tool:,apple:,codesign: \
  -s \
  -k "$KEYCHAIN_PASSWORD" \
  "$KEYCHAIN"

# Prove it worked before spending 20 minutes on an archive.
security find-identity -v -p codesigning "$KEYCHAIN"
```

`[verified: https://raw.githubusercontent.com/fastlane/fastlane/master/fastlane/lib/fastlane/actions/create_keychain.rb
and https://raw.githubusercontent.com/fastlane/fastlane/master/fastlane_core/lib/fastlane_core/keychain_importer.rb]`
for `create-keychain -p`, `default-keychain -s`, `unlock-keychain -p`, `set-keychain-settings`,
`list-keychains -s`, `list-keychains -d user`, the full `import … -k … -P … -T …` form, and
`set-key-partition-list -S apple-tool:,apple:,codesign: -s -k <pw> <keychain>`.

### Line by line

| Line | What it does | What breaks without it |
|---|---|---|
| `create-keychain -p` | Makes a fresh keychain with a known password | — |
| `default-keychain -s` | Points tools that do not take an explicit keychain at this one | Xcode looks in the login keychain and finds no identity |
| `unlock-keychain -p` | Unlocks it for use | Every read prompts |
| `set-keychain-settings -lut 21600` | Lock on sleep; 21600 s = 6 h idle timeout | The **default is a 5-minute timeout**, so a long archive finds the keychain re-locked halfway through and fails with a prompt or `errSecInternalComponent` `[unverified — the 5-minute default]` |
| `list-keychains -s "$KEYCHAIN" $(…)` | Prepends the new keychain, **keeping** the existing user keychains | Dropping the others removes the Apple Worldwide Developer Relations intermediate from the search path, and the chain will not build |
| `import -T /usr/bin/codesign …` | Grants those four tools access to the imported key | Access is denied even after unlocking |
| `set-key-partition-list -S … -s -k` | Writes the ACL partition list that macOS actually consults | A blocking GUI prompt, or `errSecInternalComponent` |

The `-s` on `set-key-partition-list` is required on Catalina and later to avoid
`security: SecKeychainItemCopyAccess: A missing value was detected.` `[verified: keychain_importer.rb]`

Failure symptom if you skip `set-key-partition-list` entirely: `errSecInternalComponent` from
codesign, or a build that hangs waiting on an invisible UI prompt `[unverified]`.

## 3. Installing provisioning profiles

The keychain holds the identity; profiles are files.

```bash
PROFILE_DIR="$HOME/Library/Developer/Xcode/UserData/Provisioning Profiles"
LEGACY_DIR="$HOME/Library/MobileDevice/Provisioning Profiles"
mkdir -p "$PROFILE_DIR" "$LEGACY_DIR"

printf '%s' "$PROVISIONING_PROFILE_BASE64" | base64 --decode > "$RUNNER_TEMP/app.mobileprovision"

UUID="$(security cms -D -i "$RUNNER_TEMP/app.mobileprovision" | plutil -extract UUID raw -)"
cp "$RUNNER_TEMP/app.mobileprovision" "$PROFILE_DIR/$UUID.mobileprovision"
cp "$RUNNER_TEMP/app.mobileprovision" "$LEGACY_DIR/$UUID.mobileprovision"
```

Write to both directories — Xcode 16+ reads the first, older Xcode the second, and neither path was
verifiable from a primary source `[unverified]`. Repeat for every embedded target's profile.

Using `match` instead? It installs both the identity and the profiles for you; skip this section and
read `match.md`.

## 4. `fastlane setup_ci`

If the repo already uses fastlane, one action replaces §2 entirely.

`[verified: https://raw.githubusercontent.com/fastlane/fastlane/master/fastlane/lib/fastlane/actions/setup_ci.rb]`
— `setup_ci`:

1. runs **only** when `Helper.ci?` is true, or when called with `force: true`;
2. **skips entirely on non-macOS agents**;
3. **skips if `MATCH_KEYCHAIN_NAME` is already set** — so it will not fight an existing setup;
4. otherwise creates a temporary keychain with an **empty password**, and sets `MATCH_KEYCHAIN_NAME`
   and `MATCH_KEYCHAIN_PASSWORD=""`;
5. **sets `MATCH_READONLY=true`.**

That last point catches people out: **after `setup_ci`, match is readonly whether or not you asked
for it.** A CI lane that was supposed to create a missing profile will instead fail with a
"profile does not exist" error. That is the correct default — CI should not mutate your team's
signing state — but it needs to be a decision, not a surprise.

```ruby
platform :ios do
  before_all do
    setup_ci     # no-op on a developer's Mac, does the right thing on CI
  end
end
```

Because it is a no-op off CI, putting it in `before_all` unconditionally is safe.

## 5. Producing the `.p12`

`[unverified]` — no primary source read this session.

From a Mac that already has a working Apple Distribution identity:

1. Keychain Access → *My Certificates*
2. Find `Apple Distribution: My Company (ABCDE12345)` and **expand the disclosure triangle** — the
   private key must be visible beneath it. If it is not, this Mac has the certificate but not the
   key, and the export is useless.
3. Select **both** the certificate and the key → right-click → *Export 2 items…* → `.p12`
4. Set a strong export password. That password becomes the `-P` argument above and a second CI
   secret.

Command-line equivalent, when you hold a `.cer` from the portal and the matching `.key`:

```bash
openssl x509 -in distribution.cer -inform DER -out distribution.pem -outform PEM
openssl pkcs12 -export \
  -inkey private.key \
  -in distribution.pem \
  -out cert.p12 \
  -passout pass:"$P12_PASSWORD"
```

Base64 for a CI secret — **no line wrapping**, or the decoded file is corrupt and `security import`
fails with an unhelpful parse error:

```bash
base64 -w0 cert.p12 > cert.p12.b64          # Linux
base64 -i cert.p12 | tr -d '\n' > cert.p12.b64   # macOS
```

Delete the `.b64` immediately after pasting it into the secret store.

## 6. Cleanup

The keychain outlives the build step. On a self-hosted runner it outlives the *job*. Delete it in a
step that always runs:

```bash
security delete-keychain "$KEYCHAIN" || true
rm -f "$RUNNER_TEMP"/*.p12 "$RUNNER_TEMP"/*.mobileprovision
rm -rf "$RUNNER_TEMP/private_keys"
```

On GitHub-hosted runners the whole VM is destroyed, so this is belt and braces. On a self-hosted
runner it is the difference between a shared machine and a shared distribution certificate.

## 7. Checklist

- [ ] Keychain created under `$RUNNER_TEMP`, not in `~/Library/Keychains`
- [ ] `set-keychain-settings -lut 21600` set — the default timeout is shorter than your build
- [ ] `list-keychains -s` **appends** to the existing user keychains rather than replacing them
- [ ] `security import` includes all four `-T` flags
- [ ] `security set-key-partition-list … -s …` ran after the import
- [ ] `security find-identity -v -p codesigning` printed exactly the identity you expect
- [ ] Cleanup step runs `if: always()` and deletes keychain, `.p12`, profiles and `.p8`
- [ ] No secret was ever echoed into the log
