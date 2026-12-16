---
name: play-permission-declarations
description: Audit an Android app's permissions against Google Play's restricted-permission policies and prepare the declarations - SMS and Call Log, background location, all files access (MANAGE_EXTERNAL_STORAGE), QUERY_ALL_PACKAGES, REQUEST_INSTALL_PACKAGES, photo and video (READ_MEDIA_IMAGES/VIDEO), exact alarms, full-screen intents, foreground service types, AccessibilityService, VpnService and Health Connect - with a script that reads AndroidManifest.xml (merged manifest preferred), honours tools:node="remove", and lists the policy, what Play asks for and the usual alternative for each finding; then draft the declaration text, prominent disclosure and demo video plan. Use when the user asks about a Permissions Declaration Form, a rejection for a sensitive or restricted permission, "remove a permission added by a library", or before submitting an app that uses location, SMS, storage, alarms or foreground services. Not affiliated with Google.
license: MIT
compatibility: Python 3.10+ standard library only. Offline and read-only.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Play permission declarations

Restricted permissions are the fastest way to get an update rejected, often because a library
added one you never use. First remove what is not needed; then declare the rest with a clear,
honest description and evidence.

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- "Play says I need a declaration for READ_MEDIA_IMAGES / background location / SMS"
- "Which permissions in my manifest will cause trouble on Play?"
- "How do I remove a permission a plugin adds?"
- Preparing the foreground service declaration and its video

## When not to use

- Data safety form answers in general: `play-data-safety` (this skill lists permission data types to carry over)
- Appeals after a rejection: `play-policy-appeal`, after fixing the manifest here

## Workflow

1. **Get the merged manifest** for the release build:
   `app/build/intermediates/merged_manifests/release/AndroidManifest.xml` (path varies by AGP
   version), or from an AAB/APK with `apkanalyzer manifest print app-release.apk`. Flutter: build
   `flutter build appbundle` first.
2. **Run the audit.**
   ```bash
   python3 scripts/permission_audit.py merged/AndroidManifest.xml
   python3 scripts/permission_audit.py merged/AndroidManifest.xml --min-severity medium --json
   ```
   Exit code 1 means at least one permission needs a declaration or a decision.
3. **Remove first.** For each finding ask: does a user-facing feature need this? If not, remove
   it, including library permissions, with
   `<uses-permission android:name="..." tools:node="remove" />` (add the `tools` namespace).
   Prefer the alternatives the script lists (photo picker, SMS Retriever API, `<queries>`,
   foreground-only location, WorkManager).
4. **Declare what remains** using [references/declarations.md](references/declarations.md): the
   core feature, why the permission is needed, why the alternative does not work, and where the
   user sees the feature. Keep it factual and consistent with the listing.
5. **Prominent disclosure.** For background location, accessibility and similar: an in-app screen
   before the system prompt that says what is collected, why, and how it is used, with accept and
   decline buttons. Draft it from the template in the reference.
6. **Video.** Plan a short screen recording that shows the feature using the permission, the
   disclosure and the system prompt. Upload as unlisted YouTube link if Play asks for one.
7. **Update Data safety** with the data types the script prints, then rebuild, re-run the audit
   and confirm only intended permissions remain. The user submits the forms.

## Output

```text
[HIGH] ACCESS_BACKGROUND_LOCATION - Location permissions (background)
    Play asks: declaration, a short video and a prominent disclosure before the prompt
    Alternative: foreground-only location while the feature is visible
[MEDIUM] READ_MEDIA_IMAGES - Photo and video permissions (added by image_picker 0.8)
Plan: remove READ_MEDIA_IMAGES (switch to photo picker); declare background location for trip tracking.
```
