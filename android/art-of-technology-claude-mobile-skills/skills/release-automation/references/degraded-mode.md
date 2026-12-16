# Degraded mode: useful work with no credentials

No store credentials is the **normal** state of a first session. It is not a blocked session — most of
a release is repository work, and all of that is available. This page is the ranked list of what to do
instead of asking for secrets and waiting.

The test for whether something belongs here: does it change files in the repo, or read the project, or
run a local tool? Then it needs no credential.

---

## 1. Ranked by value

### 1. Run both audits against the real project

The highest-value thing available with zero access, because it finds the problems that would have
wasted a review cycle.

- `app-store-review` — the executable sweep: purpose strings versus linked frameworks, `PrivacyInfo.xcprivacy`
  and its reason codes, placeholder and staging-URL greps, `TARGETED_DEVICE_FAMILY`, account deletion,
  icon alpha. Emits BLOCK / RISK / CLEAR per section.
- `play-store-listing` — target SDK versus the Play floor, restricted permissions versus the merged
  manifest, App content readiness, locale completeness, launch-timeline exposure. Emits PASS / WARN /
  FAIL.

Both read the project and nothing else. Run them **all the way through** — do not ask which sections
to run — and produce the verdict table. A BLOCK found now costs a file edit; the same BLOCK found
after submission costs days.

### 2. Fix everything the audits found that is a repo change

Most audit findings are file edits, and every one of them is AUTO:

| Finding | Fix, no credential needed |
| :--- | :--- |
| Missing purpose string | Add the `NS…UsageDescription` key to `Info.plist` |
| Missing / incomplete `PrivacyInfo.xcprivacy` | Write it, using only the 17 approved reason codes |
| `targetSdk` below the Play floor | Bump `targetSdk` / `compileSdk` |
| `QUERY_ALL_PACKAGES` with no eligible category | Replace with `<queries>` elements — **eliminates a declaration form** |
| `MANAGE_EXTERNAL_STORAGE`, broad media permissions | Replace with SAF / MediaStore / the photo picker |
| Unused permissions | Delete them |
| Placeholder or staging URLs reachable in the UI | Remove them |
| Icon with an alpha channel | Flatten to opaque RGB |
| No in-app account deletion (5.1.1(v)) | Implement the settings row against the existing endpoint |
| `minifyEnabled` off for release | Turn it on, keep `mapping.txt` |
| Export compliance unanswered | Set `ITSAppUsesNonExemptEncryption` |

The permission replacements are worth calling out separately: each one turns a **weeks-long human
review** into a manifest edit. That is the single largest schedule win available in degraded mode.

### 3. Generate the entire store asset set

Screenshots and preview videos need a simulator or emulator, `ffmpeg`, and nothing else.

- Build the capture plan: slots, counts, locales, and which device families the app actually declares.
- Lock determinism **first** — seeded data, fixed clock, no notifications, no animations. Doing this
  after a bad run means recapturing everything.
- Capture, then **measure every file** against its slot. Never report a screenshot done without
  `sips -g pixelWidth -g pixelHeight` or equivalent.
- Cut the App Store preview to the exact upload resolution (886 × 1920 for iPhone, not the screenshot
  size) and prove it with `ffprobe`.
- Write the files to the paths `deliver` and `supply` read, so the upload is one command later.

Two things stay HUMAN: real-device footage for a submitted preview, and the poster frame.

### 4. Write the CI workflows and the fastlane config

Write them **now**, with the secret *names* referenced and unset. The workflow is correct and inert;
it starts working the moment the secrets land.

- `.github/workflows/*.yml` from the workflow references in `ios-build-sign`, `android-build-sign`, and
  `play-store-publish`.
- `Fastfile` with `beta` and `release` lanes, `Appfile`, `Matchfile`, `Snapfile`, `Screengrabfile`,
  `Deliverfile`.
- `ExportOptions.plist` — but confirm the `method` value against `xcodebuild -help` on the real
  machine, never a hardcoded list.
- `signingConfigs` reading from env vars, so no credential is ever in the build file.
- Prefer an **environment** secret with required reviewers over a repository secret for anything that
  can reach production.

Then produce the exact shopping list:

```bash
grep -rhoE 'secrets\.[A-Z0-9_]+' .github/workflows/ | sed 's/secrets\.//' | sort -u
```

That output *is* the list of secrets to go and get. Hand it over with a one-line source for each, from
`credentials.md` §1.

### 5. Create the local signing material that has no store dependency

- **The Android upload keystore.** `keytool -genkeypair` needs no account. Validity beyond
  **October 22, 2033**. Keep it out of the repo, and tell the human to back up the file and both
  passwords in two independent places before doing anything else. GATE it — creating a keystore where
  one may already exist is destructive.
- The base64 encodings and the round-trip check (`credentials.md` §2), staged ready to paste.
- `keystore.properties` from a template, gitignored, values blank.

Not available: Apple certificates and profiles need portal access, which means the ASC key. `match`
needs the key and a repo.

### 6. Draft everything textual

- Store metadata for every locale, enforced against the limits — App name 30, subtitle 30, promotional
  text 170, keywords 100 total with **no spaces after commas**, App Review Notes **4000 bytes** (bytes,
  not characters).
- What's New, written specifically. Generic text on a feature release is a 2.3.12 rejection.
- The App Review notes: how to reach every gated feature in the fewest taps, the paragraph explaining
  any feature that *looks* like a violation, IAP test instructions.
- The privacy policy text.

### 7. Produce the compliance answer sheets

The forms are HUMAN. The answers are not. Write them to disk so the human types rather than decides:

```bash
./gradlew :app:dependencies --configuration releaseRuntimeClasspath > deps.txt
./gradlew :app:processReleaseManifest
grep 'uses-permission' app/build/intermediates/merged_manifests/release/AndroidManifest.xml
```

From that, produce a three-column table — **SDK → data type → Data safety answer** — plus the same for
Apple's App Privacy buckets. Reviewers diff the privacy policy against the declarations against actual
behaviour; producing all three columns and flagging every unmatched row is exactly the work nobody
wants to do by hand, and it is the top rejection cause.

Also verify the privacy policy URL is live, which needs no credential:

```bash
curl -sSI https://example.com/privacy | head -n 1     # expect 200, not a redirect to a login page
```

### 8. Compute the numbers you can

- `versionCode` / `versionName` / `MARKETING_VERSION` from the repo.
- Download size: `bundletool get-size total --apks=app.apks` against the 4 GB cap.
- The **build number caveat**: without the ASC key you cannot know what the store has seen. Compute a
  candidate, label it a candidate, and say it must be re-derived from `app_store_build_number` before
  upload. Do not present a local guess as the next build number.

### 9. Run the doctor and hand over the gap list

```bash
mobile-release-doctor --project-dir . 
```

Host, toolchain, project type, credential presence, CI secret names, and a verdict per platform. Its
output is the handover document: every `MISSING` line is either an install command or a credential to
go and get.

### 10. Answer the questions properly

`apple-docs` and `android docs search` need no store credential and are the reason to stop answering
policy and API questions from memory. If the release is blocked on a person for a day, spend it
resolving the specs the audits marked stale.

---

## 2. What is genuinely unavailable

Say these plainly rather than working around them.

| Blocked | Needs |
| :--- | :--- |
| Any upload, to either store | The respective credential |
| The real next build number | ASC key |
| Apple certificates and provisioning profiles | ASC team key |
| A signed `.ipa` | **macOS with Xcode** — no credential fixes a Linux host |
| Track state, review state, tester lists | The respective credential |
| Every Console form | A human |
| Knowing whether the Data safety answers match what the Console already has | A human, or the Console |

---

## 3. Never, to unblock yourself

1. **Never fabricate a credential**, and never write a placeholder that looks real. A fake `.p8`
   produces a confusing failure three steps later instead of a clear one now.
2. **Never commit a secret** to make a workflow run — not even briefly, not even in a private repo.
   The git history is the leak, not the current tree.
3. **Never report a step as done when it was skipped** for lack of access. Use the three words that
   distinguish the reasons: HUMAN, missing credential, GATE.
4. **Never weaken a check to make a green run.** Skipping `--validate-app`, disabling signing
   verification, or lowering `targetSdk` to avoid an error converts a caught problem into a shipped
   one.

---

## 4. What a good degraded-mode session looks like

Roughly, and in this order:

1. `mobile-release-doctor` — establish the ground truth.
2. Both audits, in full, against the real project.
3. Fix every repo-level finding, including the permission replacements that eliminate declaration
   forms.
4. Generate and measure the whole asset set.
5. Write the CI workflows, the fastlane config, and the keystore.
6. Draft all metadata and both compliance answer sheets to disk.
7. Hand over: one list of secrets with sources, one list of Console forms with the answers already
   written, one list of account steps in dependency order.

That is a release that is ready to ship the hour credentials arrive, and none of it required asking
for one. The person's total involvement is a list of forms and a list of secrets — which is the entire
point of the split.
