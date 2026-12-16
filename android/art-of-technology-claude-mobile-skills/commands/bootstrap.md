---
name: bootstrap
description: Set up a project's release plumbing from nothing — detect the project type, create or locate the signing material, write the CI release workflows, create the fastlane configuration, and stop at each step that needs a person. Produces a repo that can ship the hour credentials arrive. Never uploads anything.
when_to_use: Use for "set up releases for this project", "add a release pipeline", "wire up CI for the App Store", "we have no fastlane yet", "get this repo ready to ship", or on any greenfield mobile project with no release plumbing.
argument-hint: "[ios|android|both]"
arguments: platform
allowed-tools: Read Grep Glob
---

Build the release plumbing for this project. End with a repository that ships the moment credentials
land, and a short list of what a person must do.

Platform: `$platform` if given, otherwise detect and do both where both exist.

**Read `skills/release-automation/SKILL.md` first.** This command is the AUTO column of
`skills/release-automation/references/automation-matrix.md` Phases 1–4 executed in order, and it must stop at every HUMAN and
GATE row rather than improvising past it.

## Preconditions

- A git repository with an iOS and/or Android project in it. No accounts, credentials, or CI needed —
  their absence is the normal starting state and does not block this command.
- If nothing mobile is detectable, stop and ask rather than scaffolding a project.

## What it changes on disk

It writes, and it will say so per file:

| Path | What |
| :--- | :--- |
| `.github/workflows/<platform>-release.yml` | The release workflow, referencing secrets by name |
| `fastlane/Fastfile` | `beta` and `release` lanes |
| `fastlane/Appfile`, `Matchfile`, `Deliverfile` | As applicable |
| `fastlane/metadata/…`, `fastlane/screenshots/…` | Directory skeletons `deliver`/`supply` read |
| `ExportOptions.plist` | iOS only |
| `app/build.gradle[.kts]` | A `signingConfigs` block reading **env vars**, never literals |
| `keystore.properties.example` | Template. The real file stays gitignored |
| `~/.android-keystores/<app>-upload.jks` | **Outside the repo.** Only if none exists, and only after asking |
| `.gitignore` | Additions only, if signing patterns are missing |
| `release-notes/` | Answer sheets and the handover list |

It never writes a credential value, never commits, and never uploads.

## Steps

### 1. Detect

```bash
mobile-release-doctor --project-dir .
```

Take project type, toolchain, and existing credential presence from its output. Then the deeper
discovery: `ios-build-sign` §Discover the project, `android-build-sign` §Discover the project, or
`android describe --project_dir=.` if Google's `android` CLI is installed — never hardcode an artifact
path.

Report what you found before changing anything: project type, modules, variants or schemes, bundle
id / `applicationId`, current version numbers, whether fastlane and CI already exist.

**If plumbing already exists, do not overwrite it.** Diff, propose, and ask. `bootstrap` on a
configured repo is a repair job, and `/mobile-release:doctor` is the better entry point.

### 2. Accounts — stop here if they do not exist

Read `skills/release-automation/references/human-only.md` §1 and hand over the whole phase at once.
Nothing in it is automatable and it is the longest phase in wall-clock time.

**Raise this before they register anything:** an organisation Play account is exempt from the
closed-testing requirement that a new personal account triggers (12 testers, 14 continuous days,
`[snippet]` in `skills/play-store-listing/references/launch-timeline.md`). It is a five-minute
conversation that saves about three weeks, and it is only available *before* registration.

Continue with everything else while they do this. Do not block.

### 3. App records — HUMAN, prepared

The Play API cannot create an application, and the App Store Connect record must already exist with
the bundle id on it. Produce the exact values the creation forms ask for — bundle id / package name,
app name, primary language, category, one-line description — so it is filled in once without guessing.

Get the bundle id agreed **now**. It is case-sensitive and unchangeable once the App Store Connect
record exists.

### 4. Signing material

**Android.** Look for an existing keystore before creating one:

```bash
ls -la ~/.android-keystores/ 2>/dev/null; ls -la ./*.jks ./*.keystore 2>/dev/null
grep -rn "signingConfigs" --include=build.gradle --include=build.gradle.kts .
```

If none exists, this is a **GATE** — creating a keystore is a one-time, irreplaceable act, and
`keytool` onto an existing path is destructive. Ask, then use the `keytool -genkeypair` invocation in
`android-build-sign` §Create the upload keystore, keeping it in `~/.android-keystores/` and out of the
repo. Validity must run past **October 22, 2033**.

Then, and this matters more than the keystore: tell the person to back up the file and **both**
passwords in two independent places, now. A lost upload key is recoverable through Play App Signing; a
lost app signing key on an app not enrolled in Play App Signing means republishing under a new package
name.

Wire `signingConfigs` from `skills/android-build-sign/references/signing-configs.md`, reading env vars. No
password in a build file, ever.

**iOS.** Certificates and profiles need the ASC team key, so this is AUTO+CRED. With the key: follow
`skills/ios-build-sign/references/match.md` — and read its §2 first, because adopting `match` **revokes
existing certificates**, which is a team decision and a GATE. Without the key: write everything except
the material — `ExportOptions.plist`, the keychain setup step, the workflow — and list the secrets
needed.

Play App Signing enrolment and registering the upload certificate are HUMAN. Hand them over with the
click path.

### 5. Version numbers

Set `versionCode`/`versionName` or `MARKETING_VERSION`/`CURRENT_PROJECT_VERSION` to a sane starting
point, and wire the build number to come from the store rather than a git counter —
`app_store_build_number` on Apple. A local counter drifts from what the store has actually seen.

### 6. CI workflows

Write them from `skills/ios-build-sign/references/github-actions.md`,
`skills/android-build-sign/references/github-actions.md`, and
`skills/play-store-publish/references/github-actions.md`. Reference secrets by name; leave them unset. The
workflow is correct and inert until they exist.

Two things to get right while writing, not after:

- **Pin the Xcode version** (`sudo xcode-select -s /Applications/Xcode_16.4.app`). `macos-latest`
  rotates without notice and a rotation changes the accepted `-exportArchive` `method` values.
- Recommend an **environment secret with required reviewers** over a repository secret for anything
  that can reach production. Repository secrets are readable by any workflow in the repo, including one
  added by a pull request that edits the workflow.

### 7. fastlane

`Fastfile` from `skills/app-store-publish/references/Fastfile` and
`skills/play-store-publish/references/fastlane-supply.md`. `Appfile`, `Matchfile` if using match, the
`metadata/` and `screenshots/` trees at the paths `deliver` and `supply` actually read.

### 8. `.gitignore`

Confirm signing patterns are blocked: `*.jks`, `*.keystore`, `keystore.properties`, `*.p8`, `*.p12`,
`*.mobileprovision`, `*service-account*.json`, `*.b64`. Add what is missing. This stops a commit, not a
leak — say that when reporting it.

### 9. The secret shopping list

```bash
grep -rhoE 'secrets\.[A-Z0-9_]+' .github/workflows/ | sed 's/secrets\.//' | sort -u
```

That output is the list. Pair each with its source from
`skills/release-automation/references/credentials.md` §1, and the `gh secret set` line that installs
it — reading from a file, never `--body "$(cat …)"`.

### 10. Prove it as far as it can be proven

Run a build if the host can. Run `/mobile-release:preflight` for a readiness baseline. Do **not**
upload — bootstrap ends before the first upload, always.

## Where it stops

- Before **any** upload, submission, or track change.
- At the keystore-creation GATE.
- At every HUMAN row: accounts, app records, Play App Signing enrolment, App content forms.
- Before adopting `match` on a team that already has certificates.
- Before overwriting release plumbing that already exists.

## Output

Three lists, in this order, and nothing else:

1. **Written** — every file, one line each, and whether it was created or modified.
2. **Needed from you** — secrets with sources, Console forms with the answers already on disk, and
   account steps in dependency order.
3. **Awaiting approval** — GATE items, with the cost of being wrong.

Then the single next command: `/mobile-release:doctor` once secrets are set, or
`/mobile-release:ship-beta` once they are verified.
