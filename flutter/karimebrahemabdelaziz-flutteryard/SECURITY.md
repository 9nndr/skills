# Security Policy

## What FlutterYard actually does on your machine

This matters more here than in a typical library, so it is stated plainly:

- FlutterYard ships **eight shell scripts** (`hooks/`) that your agent harness executes
  automatically — on every file write, on every shell command, at session start, and when the
  agent tries to stop. They run with your user's permissions, in your repository.
- They invoke your project's toolchain: `dart format`, `dart analyze`, `flutter`, and `fvm` when
  the project pins it.
- They write to `.flutteryard/run/events.jsonl` inside your project. That file records file paths,
  commands that ran, and analyzer output. It is `.gitignore`d by the installer and never leaves
  your machine. Set `FY_TELEMETRY=0` to turn the event stream off entirely.
- `viewer/serve.dart` binds a local HTTP server (default port 4321) to serve that file. It is
  `dart:io` only, has no authentication, and is intended for `localhost` use only. Do not expose
  it on a network you don't control.
- FlutterYard makes **no outbound network requests** of its own. Network access only happens
  through MCP servers you configure yourself (Figma, Maestro).

Review `hooks/` before installing into a repository you care about. That is a reasonable thing to
ask of any tool that runs on every edit, and the scripts are short enough to read.

## Supported versions

The latest released tag is supported. Fixes are not backported.

## Reporting a vulnerability

**Do not open a public issue.**

Report privately through GitHub Security Advisories:
[Report a vulnerability](https://github.com/KarimEbrahemAbdelaziz/FlutterYard/security/advisories/new)

Please include what an attacker gains, the steps to reproduce, and the affected script or version.

You can expect an acknowledgement within 7 days and an assessment within 30. If a fix is
warranted it ships in the next release, credited to you unless you'd rather it wasn't.

## Out of scope

- Vulnerabilities in Flutter, Dart, Widgetbook, Maestro, Figma, Claude Code, or Cursor — report
  those upstream.
- The absence of authentication on `viewer/serve.dart`, which is documented above and by design.
- Anything requiring an attacker to already have write access to your repository or shell.
