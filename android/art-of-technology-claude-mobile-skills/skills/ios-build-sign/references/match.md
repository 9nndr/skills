# fastlane match

Confidence legend: `[verified]` read from a primary source on 2026-08-05, `[snippet]` search-result
excerpt only, `[unverified]` model knowledge. **Every option key and environment variable in §4 was
read from `match/lib/match/options.rb` and is `[verified]`.** The `Matchfile` Ruby layout, the
subcommand list, and the profile naming convention are `[unverified]` — `docs.fastlane.tools` was
blocked at the proxy during research.

## 1. What it is

Store the team's private keys, certificates and provisioning profiles **encrypted** in a shared
backend, and sync them onto every machine that needs to sign. `[verified:
https://raw.githubusercontent.com/fastlane/docs/master/docs/codesigning/getting-started.md]`

It solves the structural problem in `signing-concepts.md` §1: a team gets **one** Apple Distribution
certificate, its private key cannot be re-downloaded from Apple, and every developer and every CI
runner needs it. Without match, that key gets emailed around as a `.p12`.

## 2. The cost of entry

> Getting started with match requires **revoking your existing certificates**.
> `[verified: same page]`

Read that twice before running anything. Revoking the team's Apple Distribution certificate breaks
signing on every machine that has not yet synced from match — every developer's Mac, every CI
runner, every other repo in the organisation that shares the team. On a team of any size this is a
scheduled migration, not a Tuesday afternoon.

**When not to use match:**

- You cannot revoke the existing certificate (another team, another product, another vendor depends
  on it). Use `cert` + `sigh` instead — see §8.
- The project is a one-person app with one Mac and one CI runner. A `.p12` in a CI secret
  (`ci-keychain.md`) is less machinery for the same result.
- You do not control a private git repo or S3 bucket that only the signing team can read. The match
  storage is a distribution identity; whoever can read it and knows `MATCH_PASSWORD` can sign as you.
- The org already standardises on Xcode Cloud, which manages signing itself.

**When to use it:** more than one person or machine signs release builds, and you can schedule the
revocation.

## 3. Storage backends

Set with `storage_mode`. The accepted values, from the option definition: `git`, `s3`,
`google_cloud`, `gitlab_secure_files` `[verified: match/lib/match/options.rb]`.

### git

The default and the most common. A **private** repository holding AES-encrypted certificates and
profiles.

```ruby
storage_mode("git")
git_url("git@github.com:myorg/certificates.git")
git_branch("main")
```

Access on CI, one of:

- **Deploy key** — an SSH key with read-only access to the certificates repo, in
  `MATCH_GIT_PRIVATE_KEY`. Read-only is what CI should have.
- **Basic auth** — `MATCH_GIT_BASIC_AUTHORIZATION`, a base64 `user:token` pair.
- **Bearer token** — `MATCH_GIT_BEARER_AUTHORIZATION`.

`MATCH_SHALLOW_CLONE=true` speeds up a large history.

### s3

```ruby
storage_mode("s3")
s3_bucket("myorg-match")
s3_region("eu-central-1")
s3_object_prefix("ios/")     # optional, lets one bucket hold several teams
```

Credentials come from `MATCH_S3_ACCESS_KEY`, `MATCH_S3_SECRET_ACCESS_KEY` and, for assumed roles,
`MATCH_S3_SESSION_TOKEN` `[verified: options.rb]`. Preferable to git when your org already runs IAM
and you want per-role read access and object-level audit logging rather than repo permissions.

The bucket must not be public. Encryption is applied by match before upload, so a leaked object is
still AES-encrypted — but `MATCH_PASSWORD` is the only thing standing between a leaked bucket and a
signing identity.

## 4. Options and environment variables

**All `[verified: https://raw.githubusercontent.com/fastlane/fastlane/master/match/lib/match/options.rb]`.**

| Option | Environment variable |
|---|---|
| `type` | `MATCH_TYPE` |
| `readonly` | `MATCH_READONLY` |
| `app_identifier` | `MATCH_APP_IDENTIFIER` |
| `username` | `MATCH_USERNAME` |
| `storage_mode` | `MATCH_STORAGE_MODE` |
| `git_url` | `MATCH_GIT_URL` |
| `git_branch` | `MATCH_GIT_BRANCH` |
| `git_basic_authorization` | `MATCH_GIT_BASIC_AUTHORIZATION` |
| `git_bearer_authorization` | `MATCH_GIT_BEARER_AUTHORIZATION` |
| `git_private_key` | `MATCH_GIT_PRIVATE_KEY` |
| `shallow_clone` | `MATCH_SHALLOW_CLONE` |
| `s3_region` | `MATCH_S3_REGION` |
| `s3_access_key` | `MATCH_S3_ACCESS_KEY` |
| `s3_secret_access_key` | `MATCH_S3_SECRET_ACCESS_KEY` |
| `s3_session_token` | `MATCH_S3_SESSION_TOKEN` |
| `s3_bucket` | `MATCH_S3_BUCKET` |
| `s3_object_prefix` | `MATCH_S3_OBJECT_PREFIX` |
| `google_cloud_bucket_name` | `MATCH_GOOGLE_CLOUD_BUCKET_NAME` |
| `google_cloud_keys_file` | `MATCH_GOOGLE_CLOUD_KEYS_FILE` |
| `google_cloud_project_id` | `MATCH_GOOGLE_CLOUD_PROJECT_ID` |
| `gitlab_project` | `MATCH_GITLAB_PROJECT` |
| `keychain_name` | `MATCH_KEYCHAIN_NAME` |
| `keychain_password` | `MATCH_KEYCHAIN_PASSWORD` |
| `force` | `MATCH_FORCE` |
| `force_for_new_devices` | `MATCH_FORCE_FOR_NEW_DEVICES` |
| `platform` | `MATCH_PLATFORM` |
| `profile_name` | `MATCH_PROVISIONING_PROFILE_NAME` |
| `output_path` | `MATCH_OUTPUT_PATH` |
| `skip_set_partition_list` | `MATCH_SKIP_SET_PARTITION_LIST` |
| `team_id` | `FASTLANE_TEAM_ID` |
| `team_name` | `FASTLANE_TEAM_NAME` |

Note the last two do **not** follow the `MATCH_` prefix.

The **encryption passphrase is `MATCH_PASSWORD`** `[verified:
https://raw.githubusercontent.com/fastlane/fastlane/master/match/lib/match/encryption/openssl.rb]`.
The code reads `ENV["MATCH_PASSWORD"]` and errors with *"Neither the MATCH_PASSWORD environment
variable nor the local keychain contained a password."* On CI it must be set; there is no keychain
fallback worth relying on.

## 5. Matchfile

`fastlane/Matchfile`, plain Ruby. `[unverified — file layout; every key below is verified above]`

```ruby
git_url("git@github.com:myorg/certificates.git")
storage_mode("git")                     # git | s3 | google_cloud | gitlab_secure_files
type("appstore")                        # appstore | adhoc | development | enterprise
app_identifier([
  "com.example.myapp",
  "com.example.myapp.NotificationService",
  "com.example.myapp.WidgetExtension"
])
team_id("ABCDE12345")
git_branch("main")
readonly(true)                          # CI: never mutate the portal
```

**Every embedded bundle identifier must be listed in `app_identifier`.** Match generates one profile
per identifier, and a missing one is not discovered until `-exportArchive` fails.

## 6. Commands

`[unverified]` — the subcommand list is model knowledge; `docs.fastlane.tools/actions/match` was
proxy-blocked and the repo README is a redirect stub.

```bash
fastlane match init                    # writes fastlane/Matchfile interactively
fastlane match appstore                # App Store certificate + profiles
fastlane match development
fastlane match adhoc
fastlane match enterprise
fastlane match appstore --readonly     # never create anything — the CI default
fastlane match nuke distribution       # revoke and wipe. DESTRUCTIVE. See §7
```

Inside a Fastfile the action is `sync_code_signing`:

```ruby
sync_code_signing(
  type: "appstore",
  app_identifier: ["com.example.myapp", "com.example.myapp.NotificationService"],
  readonly: is_ci,
  api_key: api_key          # App Store Connect API key — see asc-api-key.md
)
```

`readonly: is_ci` is the right shape: a developer's machine may create a missing profile, CI may
not. Note that `setup_ci` already forces `MATCH_READONLY=true` (`ci-keychain.md` §4), so on CI this
is belt and braces.

## 7. `match nuke` — read before running

`match nuke distribution` **revokes** the team's distribution certificates and deletes the stored
material. It is the correct tool for a compromised key and for nothing else. After it runs:

- Every machine holding the old identity can no longer sign.
- Every existing provisioning profile referencing that certificate is invalid.
- Any app already on the App Store is unaffected — shipped binaries are not re-verified — but no
  new build can be produced until everyone re-syncs.

Never run it to "fix" a signing error. Diagnose with `verification.md` first.

## 8. When you cannot revoke: `cert` + `sigh`

`[verified: fastlane codesigning/getting-started.md]` — `cert` ensures a valid certificate **and its
private key** are installed locally; `sigh` ensures a valid provisioning profile matching the
installed certificate is installed locally.

```ruby
lane :beta do
  get_certificates           # invokes cert
  get_provisioning_profile   # invokes sigh
  build_app
end
```

No shared storage, no revocation, no `MATCH_PASSWORD`. The trade-off is that nothing is shared: each
machine ends up with its own view of the signing state, and `cert` may create a new certificate if
it cannot find a usable one — which, given the one-per-team limit, is its own hazard on a team.

## 9. Profile naming and ExportOptions

Match names its profiles `match AppStore <bundle_id>`, `match Development <bundle_id>`,
`match AdHoc <bundle_id>`, `match InHouse <bundle_id>` `[unverified]`. That exact string is what
goes into `provisioningProfiles` in `ExportOptions.plist` and into
`PROVISIONING_PROFILE_SPECIFIER`:

```xml
<key>provisioningProfiles</key>
<dict>
    <key>com.example.myapp</key>
    <string>match AppStore com.example.myapp</string>
    <key>com.example.myapp.NotificationService</key>
    <string>match AppStore com.example.myapp.NotificationService</string>
</dict>
```

Because it is `[unverified]`, do not hardcode it blind. After `match appstore` runs, read the name
back off the installed profile rather than assuming:

```bash
for p in ~/Library/MobileDevice/Provisioning\ Profiles/*.mobileprovision; do
  security cms -D -i "$p" | plutil -extract Name raw -
done
```

## 10. A CI lane end to end

```ruby
platform :ios do
  before_all { setup_ci }        # temp keychain, forces MATCH_READONLY=true

  lane :archive_appstore do
    api_key = app_store_connect_api_key(
      key_id:                ENV.fetch("APP_STORE_CONNECT_API_KEY_KEY_ID"),
      issuer_id:             ENV.fetch("APP_STORE_CONNECT_API_KEY_ISSUER_ID"),
      key_content:           ENV.fetch("APP_STORE_CONNECT_API_KEY_KEY"),
      is_key_content_base64: true
    )

    sync_code_signing(type: "appstore", readonly: true, api_key: api_key)

    build_app(
      workspace:        "MyApp.xcworkspace",
      scheme:           "MyApp",
      configuration:    "Release",
      clean:            true,
      export_method:    "app-store",     # gym still speaks the legacy name [unverified]
      output_directory: "build",
      output_name:      "MyApp.ipa",
      export_options: {
        signingStyle: "manual",
        provisioningProfiles: {
          "com.example.myapp" => "match AppStore com.example.myapp",
          "com.example.myapp.NotificationService" =>
            "match AppStore com.example.myapp.NotificationService"
        },
        uploadSymbols: true,
        manageAppVersionAndBuildNumber: false
      }
    )
  end
end
```

`build_app` is gym; its full option list is verified in
`[verified: https://raw.githubusercontent.com/fastlane/fastlane/master/gym/lib/gym/options.rb]`.
The `export_method: "app-store"` legacy spelling is `[unverified]` — gym has historically accepted
the pre-Xcode-15 name and translated it. If gym rejects it, run `xcodebuild -help` and use the
current value (`archive-export.md` §3).

Uploading the resulting `.ipa` is the `app-store-publish` skill's job, not this one's.

## 11. Checklist

- [ ] The revocation cost in §2 was understood and scheduled, or match was ruled out in favour of §8
- [ ] Storage is private, and read access is limited to people who may sign releases
- [ ] `MATCH_PASSWORD` is a CI secret and is not the same string as anything else
- [ ] Every embedded bundle identifier is in `app_identifier`
- [ ] CI runs readonly
- [ ] CI git credentials are read-only
- [ ] Profile names in `ExportOptions.plist` were read back off the installed profiles, not assumed
