---
name: doctor
description: Diagnose a broken or absent mobile release setup. Reports what tooling is installed, which credentials are present and which are actually valid, what is misconfigured in the project and the CI workflows, and what is missing — then gives the exact command or click path to fix each one. Read-only; changes nothing.
when_to_use: Use for "why is my release broken", "what do I need to install", "check my release setup", "are my secrets right", "the build works locally but not in CI", "what credentials am I missing", or as the first command in an unfamiliar repo.
argument-hint: "[ios|android|both]"
arguments: platform
allowed-tools: Read Grep Glob
---

Diagnose the release setup of the project in the working directory. **Read-only. Change nothing** —
not a file, not a secret, not a track. Diagnosis and repair are separate runs so a diagnosis is always
safe to run.

Platform: `$platform` if given, otherwise both.

## Preconditions

None. This command exists for the case where nothing is set up. An empty directory produces a valid
report.

## What it changes on disk

**Nothing.** If a fix requires a file change, name the file and the change; do not apply it.

## Steps

### 1. Ground truth from the helper

```bash
mobile-release-doctor --project-dir . ${platform:+--platform $platform}
```

`mobile-release-doctor` is on the Bash tool's PATH while this plugin is enabled. It reports host,
toolchain, project type, credential **presence**, CI secret names, and a per-platform verdict. Every
line is prefixed `OK` / `MISSING` / `WARN` / `INFO`.

If the command is not found, the plugin's `bin/` is not on PATH — say so and fall back to running the
checks by hand from `skills/release-automation/references/credentials.md` §3.

### 2. Turn presence into validity

The doctor reports that a credential exists. It cannot report that it works — a service account that
was never invited in Play Console looks identical to one that was. Run the per-credential checks in
`skills/release-automation/references/credentials.md` §3 for each credential the doctor found:

| Credential | Check |
| :--- | :--- |
| Play service-account JSON | `fastlane run validate_play_store_json_key json_key:…`, or `upload_aab.py whoami` |
| Upload keystore | `keytool -list -v -keystore … -alias …` |
| Apple distribution certificate | `security find-identity -v -p codesigning \| grep "Apple Distribution"` |
| ASC API key | `xcrun altool --validate-app …` — consumes no build number |
| Provisioning profile | `security cms -D -i … \| plutil -p -` |

A `403` seconds after a service account was created is **grant propagation**, not a broken key. Wait
and retry once before reporting it as a failure — it is the most common false alarm in this whole area.

### 3. Project-level misconfiguration

Read, do not guess:

- **iOS** — `ios-build-sign` §Discover the project. The two that fail a build before signing is
  reached: the scheme must be **shared** (`xcshareddata/xcschemes/`, or CI sees no scheme at all) and
  its Archive action must use **Release**. Also `CODE_SIGN_STYLE`, `DEVELOPMENT_TEAM`, and whether
  every embedded bundle (widget, extension, watch app, App Clip) has a profile.
- **Android** — `android-build-sign` §Discover the project. `applicationId`, `versionCode`,
  `targetSdk` against the Play floor, `signingConfigs` on the `release` build type,
  `isMinifyEnabled`, and whether `./gradlew` is executable.
- **`xcode-select -p`** pointing at `/Library/Developer/CommandLineTools` — the CLT cannot archive.
- **Xcode version pinned on CI?** `macos-latest` rotates its default without notice, and a rotation
  changes both the SDK and the `method` values `-exportArchive` accepts.

### 4. CI wiring

The highest-value check in this command, because a missing secret resolves to an **empty string**
rather than an error, and the job then fails somewhere unrelated:

```bash
grep -rhoE 'secrets\.[A-Z0-9_]+' .github/workflows/ | sed 's/secrets\.//' | sort -u > /tmp/wanted
gh secret list | awk '{print $1}' | sort -u > /tmp/have
comm -23 /tmp/wanted /tmp/have    # referenced by a workflow but never set
comm -13 /tmp/wanted /tmp/have    # set but referenced by nothing — often a rename that half-landed
```

Also grep for `${{ SERVICE_ACCOUNT_JSON }}` and friends written **without** the `secrets.` prefix. That
resolves to nothing and is called out explicitly in
`skills/play-store-publish/references/github-actions.md`.

Note the keystore secret-name split described in
`skills/release-automation/references/credentials.md` §1 — this plugin's two Android workflow
references use different names (`UPLOAD_KEYSTORE_*` vs `KEYSTORE_*`). Report which the repo uses.
**Do not rename secrets as a side effect of anything.** A renamed secret is an outage.

### 5. Known failure signatures

If the user arrived with a symptom rather than a question, match it before running anything else:

| Symptom | Almost always |
| :--- | :--- |
| `errSecInternalComponent`, or signing hangs until the job times out | The missing `security set-key-partition-list` line — `skills/ios-build-sign/references/ci-keychain.md` §2 |
| `No profiles for 'com.example.app' were found` | An embedded bundle has no profile, not the host app |
| `Command CodeSign failed` | A wrapper message. Read the raw log above it, not the `xcbeautify` output |
| Play `signed with the wrong key` | Compare `keytool -printcert -jarfile` against Play Console → App signing |
| Play `Version code N has already been used` | Consumed permanently, including by deleted drafts |
| Play `401` / `403` | Service account not invited, API not enabled, or propagation |
| ASC `401` / "Unable to authenticate" | An **individual** key where a team key is required |
| Release approved but not live | Managed publishing is on. Check this before diagnosing a review delay |

## Where it stops

At a report. This command never installs, never writes, never uploads. It ends with a prioritised fix
list where each item is one of: a command to run, a file to change, a secret to set, or a Console
action for a person.

## Output

The verdict first, then blockers, then the fix list. Group by who has to act.

```
### Release setup — com.example.notes            2026-08-06

Android: BUILDABLE · uploads BLOCKED (no service-account JSON)
iOS:     NOT BUILDABLE on this host (Linux — needs a macOS runner)

BLOCKING
1. `SERVICE_ACCOUNT_JSON` referenced by android-release.yml:41, never set.
   → GCP IAM → Service Accounts → Keys → JSON, then invite the address in
     Play Console → Users and permissions with "Release to testing tracks".
2. targetSdk = 35, Play floor is 36 from 2026-08-31.  app/build.gradle.kts:34

MISCONFIGURED
3. ./gradlew not executable — chmod +x ./gradlew
4. Workflow writes ${{ SERVICE_ACCOUNT_JSON }} at line 41 — missing `secrets.` prefix,
   resolves to empty. This is why the job failed at upload with a auth error.

FOR A PERSON
5. Data safety form incomplete (cannot verify from here — Console only).

CLEAR
Upload keystore valid to 2052-12-21 · java 17 · mapping.txt retained · 4 of 5 secrets set
```

Then: `/mobile-release:preflight` for submission readiness, `/mobile-release:bootstrap` to create what
is missing.
