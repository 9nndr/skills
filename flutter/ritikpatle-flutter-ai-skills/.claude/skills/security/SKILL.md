---
name: security
description: Security for a Flutter app and its repository — secrets, safe networking, what production builds must not contain, treating links/notifications/config/HTML/WebView values as untrusted, permissions, plus git hooks and CI guards against secret leaks, insecure code and malicious payloads (auto-run editor tasks, build-script hooks), and keeping AI-assistant config off release branches. Use for any security review, new permission/secret/external URL, a failing hook or CI check, or a suspicious file in the repo.
---

# Security

## Part 1 — In the app

### Secrets

- No API secrets in Dart code, assets or remote config — anything shipped can be extracted.
- Never commit keystores, `key.properties`, `*.pem`, Firebase native config or `.env*`.
- A leaked secret must be **rotated**; deleting it later doesn't remove it from history.
- No tokens or personal data in preferences or logs.

### Network

- HTTPS only; no "trust all certificates" code.
- App headers and device identity go only to your backend; third-party calls use a plain client.
- Production builds: no request logging, no HTTP inspector, no `print`.

### Untrusted input

| Source | Rule |
|---|---|
| Deep links, notification payloads | through one link handler; only known screens |
| HTML from the API | strip scripts, upgrade `http://` media before rendering |
| Values placed into WebView HTML/CSS | escape them |
| API / remote config JSON | nullable DTOs with defaults — bad values fall back |
| Outside links | only through the safe link helper |

### Permissions

Ask only when needed, explain why, handle "denied". A new permission is a native change.

- Explain in the app (a short sheet) **before** the OS prompt, at the moment the feature is used.
- "Denied forever" (Android) / denied (iOS): the feature degrades gracefully and offers a link to
  the system settings; never ask in a loop.
- **iOS App Tracking Transparency:** only if the app tracks users across other companies' apps or
  sites (some ad and attribution SDKs). Ask before any tracking starts; everything works if refused.

### Store privacy declarations

Google Play's Data safety form and the App Store privacy labels must match what the app and its
SDKs really collect (analytics, crash reports, device ids, ads). Update them whenever a new SDK or
data field is added.

## Part 2 — In the repository

### Guards to have

| Check | When | Catches |
|---|---|---|
| pre-commit | commit | staged secrets (gitleaks), payload files |
| post-merge | pull/merge | payload files arriving — delete them, warn loudly |
| pre-push | push | payload in the branch or new commits, AI config on release branches, code-rule violations (Semgrep) |
| on-demand scan | anytime | every branch at once, optional clean-up |
| CI workflows | every push/PR | the same checks server-side, which `--no-verify` can't skip |

Put detection in **one shared script** used by every hook and CI, so a new variant is added once.
A ready-made, project-neutral set (hooks, Semgrep rules, CI workflow, installer and self-test) is
**flutter-security-wfx-loot-local-prevention**: run its `install.sh /path/to/project`.
Activate hooks per clone (`git config core.hooksPath <hooks dir>`), and make the CI guards
**required status checks** in branch protection.

### Known malicious payload patterns ("wfx-loot")

- A tracked `.vscode/tasks.json` whose task has its `runOn` option set to `folderOpen`, often
  with the `task.allowAutomaticTasks` setting switched on to skip VS Code's prompt. The task runs a
  hidden loader script (seen as `.vscode/inj` or `.vscode/ini`) the moment the folder is opened in
  the editor. Fix: delete the whole tracked `.vscode/` folder, keep `.vscode/` in `.gitignore`, and
  block the pattern in hooks and CI.
- A script dropped into the project (e.g. under `android/`) and run from a Gradle `preBuild` hook
  or `exec`/`commandLine`, so it runs on every build.

If one appears: remove it, check every branch, and **rotate the credentials** (git tokens, SSH
keys) of the machine that pushed it.

### Static rules (Semgrep) worth enforcing

No trust-all certificates, no cleartext `http://`, no `print`, no `canLaunchUrl`, no hardcoded
colours or text in widgets, no inline asset paths, no `BuildContext` in ViewModels, no service
locator in widgets. False positives get `// nosemgrep: <rule>` with a reason.

### CI hygiene

Pin actions to commit SHAs; pass event values to scripts through `env:`, never `${{ }}` inside
`run:`; least-privilege `permissions:`.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
