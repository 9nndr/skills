# The automation matrix

Every step of a mobile release, classified. **AUTO** = do it. **AUTO+CRED** = verify the named
secret, then do it. **HUMAN** = prepare and hand over. **GATE** = irreversible or externally
visible; ask first regardless of class. **ONCE** = consumes something non-reusable.

Marks: `[plugin: path]` means the classification comes from that page in this plugin and inherits
its confidence mark. `[unverified]` means reasoned here, usually from the absence of an API — treat
it as a claim to disprove, not a fact.

Paths are relative to the plugin root.

---

## Phase 0 — Accounts, legal, identity

Nothing in this phase is automatable. It is also the longest phase in wall-clock time, so surface it
first when a project has no accounts yet.

| Step | Class | Notes | Source |
| :--- | :--- | :--- | :--- |
| Apple Developer Program enrolment | HUMAN | Legal identity + annual fee | `[unverified]` |
| D-U-N-S number (organisation enrolment) | HUMAN | Issued by Dun & Bradstreet, days to weeks | `[unverified]` |
| Apple Agreements, Tax, and Banking | HUMAN | Contract + bank details. A team key reads Sales and Finance *reports*; it signs nothing | `[plugin: skills/app-store-publish/references/asc-api-key.md]` |
| Accepting any updated Apple agreement | HUMAN | Blocks uploads silently until accepted | `[unverified]` |
| Play Console account creation + fee | HUMAN | | `[plugin: skills/play-store-listing/references/launch-timeline.md]` |
| Play identity verification | HUMAN | Runs in parallel with the first app's review | `[plugin: skills/play-store-listing/references/launch-timeline.md]` |
| Choosing organisation vs personal Play account | HUMAN (advise) | Organisation accounts are exempt from the closed-testing requirement — raise it **before** they register | `[plugin: .../launch-timeline.md]` `[snippet]` |
| Adding team members / granting roles | HUMAN | | `[unverified]` |

**What the agent does here:** explain the order, the costs, the latency, and the
organisation-vs-personal consequence. Then wait. A release plan that ignores this phase is wrong by
weeks.

---

## Phase 1 — App records and identifiers

| Step | Class | Credential | Skill | Source |
| :--- | :--- | :--- | :--- | :--- |
| Choose `applicationId` / bundle id | AUTO | — | `android-build-sign`, `ios-build-sign` | — |
| Set `applicationId` in Gradle | AUTO | — | `android-build-sign` | — |
| Set `PRODUCT_BUNDLE_IDENTIFIER` | AUTO | — | `ios-build-sign` | — |
| Register the bundle id in the Apple portal | AUTO+CRED | ASC **team** key | `ios-build-sign` (`skills/ios-build-sign/references/match.md`) | `[snippet]` — provisioning endpoints need a team key `[plugin: skills/app-store-publish/references/asc-api-key.md §2]` |
| Create the App Store Connect **app record** | HUMAN | — | — | `[unverified]`; the record must pre-exist `[plugin: skills/app-store-publish/SKILL.md]` |
| Create the Play **app entry** | HUMAN | — | — | *"The API cannot create an application"* `[plugin: skills/play-store-publish/references/service-account.md]` |
| Claim the package name by first upload | HUMAN-adjacent | — | — | Same source; the Console path is the reliable one |

The bundle id is **case-sensitive and unchangeable** once the App Store Connect record exists
`[plugin: skills/ios-build-sign/SKILL.md troubleshooting]`. Get it agreed before Phase 1, not during
Phase 5.

---

## Phase 2 — Signing material

| Step | Class | Credential | Skill | Source |
| :--- | :--- | :--- | :--- | :--- |
| Create the Android upload keystore | AUTO · GATE · ONCE | — | `android-build-sign` | Losing it is recoverable only via Play App Signing `[plugin: skills/android-build-sign/SKILL.md]` |
| Export the upload certificate `.pem` | AUTO | — | `android-build-sign` | — |
| Write `signingConfigs` reading env vars | AUTO | — | `android-build-sign` (`skills/android-build-sign/references/signing-configs.md`) | — |
| Enrol in Play App Signing | HUMAN | — | — | Console-side; required with an AAB `[plugin: skills/android-build-sign/references/play-app-signing.md]` |
| Register the upload certificate with Play | HUMAN | — | — | Console → Release → Setup → App signing |
| Upload-key reset after loss | HUMAN | — | — | *"request an upload key reset"* `[plugin: skills/play-store-publish/SKILL.md]` |
| Create the Apple Distribution certificate | AUTO+CRED · GATE | ASC team key | `ios-build-sign` | A team gets exactly **one** Apple Distribution certificate `[plugin: skills/ios-build-sign/SKILL.md]` — creating another may mean revoking |
| Create / regenerate provisioning profiles | AUTO+CRED | ASC team key | `ios-build-sign` (`skills/ios-build-sign/references/match.md`) | — |
| `fastlane match` initial adoption | HUMAN-decision · GATE | `MATCH_PASSWORD` + repo access | `ios-build-sign` | *"adopting `match` requires revoking your existing certificates"* `[plugin: skills/ios-build-sign/SKILL.md step 7]` |
| `match nuke` | HUMAN-decision · GATE | | `ios-build-sign` | Revokes the team's certificates. Never unattended |
| CI keychain create + import + partition-list | AUTO | the `.p12` secret | `ios-build-sign` (`skills/ios-build-sign/references/ci-keychain.md`) | The sequence is what fastlane runs |
| Create the ASC API key `.p8` | HUMAN · ONCE | — | — | Downloads **once**, Apple keeps no copy `[plugin: skills/app-store-publish/references/asc-api-key.md §1]` `[verified]` there |
| Place the `.p8` in a searched directory | AUTO | the `.p8` | `app-store-publish` | `~/private_keys`, `~/.private_keys`, `~/.appstoreconnect/private_keys` |

---

## Phase 3 — Version numbers

| Step | Class | Credential | Skill |
| :--- | :--- | :--- | :--- |
| Read current `versionCode` / `versionName` | AUTO | — | `android-build-sign` |
| Read `MARKETING_VERSION` / `CURRENT_PROJECT_VERSION` | AUTO | — | `ios-build-sign` |
| Bump `versionName` / `MARKETING_VERSION` | AUTO | — | either |
| Compute the next build number from the store | AUTO+CRED | ASC key | `app-store-publish` — `app_store_build_number`, not a git counter |
| Compute the next `versionCode` | AUTO | — | Higher than **every** code ever uploaded, on any track |

Both stores treat these as consumed on upload. See `idempotency.md` §1.

---

## Phase 4 — Build and sign

The most automatable phase in the whole release. If the host is right, all of it is AUTO.

| Step | Class | Precondition | Skill |
| :--- | :--- | :--- | :--- |
| Discover project, variants, artifact paths | AUTO | — | `android-cli` (`android describe`), `android-build-sign`, `ios-build-sign` |
| Install missing SDK packages | AUTO | network | `android-cli` |
| Boot an emulator / simulator | AUTO | — | `android-cli`, `store-screenshots` |
| `./gradlew bundleRelease` | AUTO | keystore + passwords in env | `android-build-sign` |
| Collect mapping + native symbols | AUTO | — | `android-build-sign` |
| `bundletool` / `apksigner` verification | AUTO | build-tools installed | `android-build-sign` (`skills/android-build-sign/references/verification.md`) |
| `xcodebuild archive` + `-exportArchive` | AUTO | **macOS with Xcode** | `ios-build-sign` |
| `codesign` verification | AUTO | macOS | `ios-build-sign` (`skills/ios-build-sign/references/verification.md`) |
| Write / repair the CI workflow | AUTO | — | `skills/ios-build-sign/references/github-actions.md`, `skills/android-build-sign/references/github-actions.md`, `skills/play-store-publish/references/github-actions.md` |
| Write the `Fastfile` | AUTO | — | `app-store-publish` (`skills/app-store-publish/references/Fastfile`) |

**The one hard wall:** there is no Linux, Docker, or WSL path to a signed `.ipa`
`[plugin: skills/ios-build-sign/SKILL.md]`. On Linux the agent can still edit the project, write
`ExportOptions.plist`, write the workflow, compute the build number, and prepare secrets. It cannot
produce a binary. Say that plainly instead of trying.

---

## Phase 5 — Store assets

| Step | Class | Credential | Skill |
| :--- | :--- | :--- | :--- |
| Build the capture plan (slots, counts, locales) | AUTO | — | `store-screenshots` §1 |
| Lock determinism (clock, seed, animations, notifications) | AUTO | — | `store-screenshots` (`skills/store-screenshots/references/determinism.md`) |
| Capture screenshots on simulator / emulator | AUTO | — | `store-screenshots` |
| `fastlane snapshot` / `screengrab` | AUTO | — | `store-screenshots` (`skills/store-screenshots/references/fastlane-setup.md`) |
| Measure every output against the slot spec | AUTO | — | `store-screenshots` — never report a file done without measuring |
| ffmpeg resize / pad / strip alpha | AUTO | ffmpeg | `store-screenshots` (`skills/store-screenshots/references/ffmpeg-images.md`) |
| Record and cut an App Store preview | AUTO | ffmpeg | `store-preview-videos` |
| `ffprobe` verification | AUTO | ffprobe | `store-preview-videos` |
| Re-record on a **physical** device | HUMAN | — | Apple asks for footage "captured on device" `[plugin: skills/store-preview-videos/SKILL.md]` |
| Choose the poster frame | HUMAN · GATE | — | App Store Connect only; changing it after approval forces resubmission |
| Upload the Play promo video to YouTube | HUMAN | — | Play takes a **URL**, not a file `[plugin: skills/store-preview-videos/SKILL.md]` |
| Write `video.txt` with the YouTube URL | AUTO | — | `store-preview-videos` |
| Feature graphic, icon at spec | AUTO (if source art exists) | — | `play-store-listing` (`skills/play-store-listing/references/asset-specs.md`) |

---

## Phase 6 — Metadata

| Step | Class | Credential | Skill |
| :--- | :--- | :--- | :--- |
| Draft name, subtitle, description, keywords, What's New | AUTO | — | `app-store-review` (`skills/app-store-review/references/metadata-limits.md`) |
| Enforce character and byte limits | AUTO | — | Same — App Review Notes are **4000 bytes**, not characters |
| Write `fastlane/metadata/android/<locale>/…` | AUTO | — | `play-store-publish` (`skills/play-store-publish/references/fastlane-supply.md`) |
| Write `fastlane/screenshots/…` | AUTO | — | `store-screenshots` §5 |
| Draft the App Review notes | AUTO | — | `app-store-review` §5 |
| Push metadata to the store | AUTO+CRED · GATE | ASC key / Play JSON | `deliver` overwrites store metadata from local files — largest blast radius of any upload path `[plugin: skills/app-store-publish/SKILL.md §1]` |
| Create the reviewer demo account | HUMAN | — | Must not expire `[plugin: skills/app-store-review/SKILL.md §5]` `[verified]` there |
| Enter demo credentials in the Sign-in fields | HUMAN | — | Structured fields, **not** the Notes field |

---

## Phase 7 — Compliance and declarations

Almost entirely HUMAN, and entirely preparable. For each row the agent produces the exact answers;
the human types them into a form.

| Step | Class | What the agent prepares | Source |
| :--- | :--- | :--- | :--- |
| Play **Data safety** form | HUMAN | The full answer sheet, derived from `releaseRuntimeClasspath` and the **merged** manifest | `[plugin: skills/play-store-listing/references/app-content.md]` |
| **IARC content rating** questionnaire | HUMAN | Which answers change if content changed | Same |
| **Ads** declaration | HUMAN | Whether an ad SDK is in the bundle — a "no ads" declaration shipping an ad SDK is a straightforward rejection | Same |
| **Target audience and content** | HUMAN | The Families consequence of any under-13 band | Same |
| Conditional forms (news, financial, health, government, data deletion) | HUMAN | Which apply, and why | Same |
| **Restricted-permission declaration** | HUMAN | The narrower-API replacement that makes the form unnecessary | `[plugin: skills/play-store-listing/references/restricted-permissions.md]` |
| Privacy policy URL | HUMAN (hosting) | The policy text, and `curl -sSI` proof the URL is live and 200 | `[plugin: .../app-content.md]` |
| Apple **App Privacy** questionnaire | HUMAN | Per-bucket answers including third-party SDK collection, which counts as yours | `[plugin: skills/app-store-review/SKILL.md §3]` |
| `PrivacyInfo.xcprivacy` | **AUTO** | The file itself, with approved reason codes only | `app-store-review` (`skills/app-store-review/references/privacy.md`) — 17 approved codes; invent none |
| Purpose strings in `Info.plist` | **AUTO** | The keys, matched to frameworks the binary actually links | `app-store-review` §1 |
| Export compliance (`ITSAppUsesNonExemptEncryption`, `uses_non_exempt_encryption`) | **AUTO** | Both, set before upload to avoid the Console prompt | `app-store-publish` §2 |
| Age rating tiers | HUMAN | The recommended tier and the reasoning | `app-store-review` (`skills/app-store-review/references/metadata-limits.md`) |

Note the two AUTO rows in a HUMAN phase. `PrivacyInfo.xcprivacy` and the purpose strings are files in
the repo, and since **2024-05-01** an app that does not describe its required-reason API use is not
accepted `[plugin: skills/app-store-review/SKILL.md §3]` `[verified]` there. Write them.

---

## Phase 8 — Upload

| Step | Class | Credential | Skill |
| :--- | :--- | :--- | :--- |
| `altool --validate-app` | AUTO+CRED | ASC key | `app-store-publish` — costs a minute, catches most ITMS errors before a build number burns |
| `altool --upload-app` | AUTO+CRED · ONCE | ASC key | `app-store-publish` |
| Wait for Apple processing | AUTO+CRED | ASC key | Build is not addressable by any other tool until processing completes |
| `fastlane pilot` to an **internal** group | AUTO+CRED | ASC key | No Beta App Review |
| Add the **first** build to a group | AUTO+CRED · GATE | ASC key | Sends it to **Beta App Review** `[plugin: skills/app-store-publish/SKILL.md §2]` `[verified]` there |
| Distribute to external testers | AUTO+CRED · GATE | ASC key | Externally visible |
| `validate_play_store_json_key` | AUTO+CRED | Play JSON | `play-store-publish` — run before anything else |
| Insert edit → upload AAB → commit | AUTO+CRED · ONCE | Play JSON | `play-store-publish`; nothing is live until commit succeeds |
| Upload `mapping.txt` + native symbols | AUTO+CRED | Play JSON | Same edit as the bundle |
| Upload to `internal` track | AUTO+CRED | Play JSON | Lowest-risk destination; prefer it as the default |
| Manage the closed-track tester list | AUTO+CRED | Play JSON | `PUT .../testers/{track}` `[verified: discovery document]` per `[plugin: .../launch-timeline.md]` |

---

## Phase 9 — Review and release

| Step | Class | Credential | Notes |
| :--- | :--- | :--- | :--- |
| Run the pre-submission audit | AUTO | — | `app-store-review` / `play-store-listing`. A single BLOCK means do not submit |
| Submit the version for review | AUTO+CRED · GATE | ASC key | Endpoint confidence is poor — only `POST /v1/buildUploads` is `[verified]` `[plugin: skills/app-store-publish/SKILL.md §3]`. Resolve before calling |
| Choose the release method (manual / automatic / dated) | HUMAN-decision | — | |
| Phased release on / off | HUMAN-decision · GATE | ASC key to set | Percentage schedule is `[unverified]` in this plugin — confirm in App Store Connect before promising a curve |
| Promote a Play track | AUTO+CRED · GATE | Play JSON | Moves an existing `versionCode`; does not re-upload |
| Staged rollout `userFraction` | HUMAN-decision · GATE | Play JSON | Start at 5–10%, never 100%. A double: `0.1`, not `10` |
| Halt / resume a rollout | AUTO+CRED · GATE | Play JSON | `status: "halted"`, then `inProgress` again |
| Complete a rollout to 100% | HUMAN-decision · GATE | Play JSON | Irreversible in effect |
| Press Publish under managed publishing | HUMAN | — | `[plugin: .../launch-timeline.md]` — check this before diagnosing any "stuck" release |
| Apply for production access (new personal account) | HUMAN | — | 12 testers / 14 days `[snippet]` |
| Request expedited review | HUMAN | — | A form, and a limited privilege `[plugin: skills/app-store-review/SKILL.md §5]` |
| Watch Android vitals / crash reports post-rollout | AUTO+CRED | Play JSON | Someone must actually be watching for 48 hours |

---

## Phase 10 — Docs and lookups

Always AUTO, always cheap, and the reason to stop answering store questions from memory.

| Step | Class | Skill |
| :--- | :--- | :--- |
| Resolve an Apple API, HIG, or policy question | AUTO | `apple-docs` |
| Resolve an Android / AGP / platform question | AUTO | `android-cli` (`android docs search`) |
| Refresh a stale spec number | AUTO | `app-store-review` (`skills/app-store-review/references/refresh-sources.md`) |

---

## Using this table

1. Enumerate the steps the task actually needs. Most tasks touch three phases, not ten.
2. Do every AUTO step. All of them, before interrupting anyone.
3. For each AUTO+CRED step, verify the credential (`credentials.md` §3). Missing → name it and stop.
4. For each HUMAN step, produce the artefact the human needs and the click path.
5. For each GATE step, stop and ask, with the cost of being wrong stated.
6. Report in that order. AUTO done · CRED blocked · HUMAN required · GATE awaiting approval.

A step not in this table is HUMAN until you can name the API that performs it.
