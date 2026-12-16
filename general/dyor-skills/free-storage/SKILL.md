---
name: free-storage
description: Recover disk space on a developer's Mac, where the problem is usually many medium-sized files in build folders, caches, simulators and old toolchains rather than a few big files. Scans and reports first, clears only what can be rebuilt or downloaded again, backs up release files, and can automatically remove old Kotlin/Native compilers when a new one is installed. Use when the user says "free up storage", "I'm running out of space", "disk is full", "System Data is huge", "clean up Xcode / Gradle / Android Studio", or "delete old Kotlin versions". Mac only.
version: 1.0.0
---

# Free storage

On a developer's Mac, searching for big files doesn't work: the space is in folders of many
medium files, and much of it shows up as "System Data" in Storage settings.

`scripts/free_storage.py` (Python 3, no dependencies) handles the repeatable part.

```bash
python3 scripts/free_storage.py scan
python3 scripts/free_storage.py clean --only builds,konan              # dry run
python3 scripts/free_storage.py clean --only builds,konan --yes        # permanent
```

## Workflow

1. **Scan** and show the user the sizes. Also run `df -h /System/Volumes/Data` before and
   after anything you delete, and report what was actually recovered.
2. **Dry run** the categories they might want. Read the list and the "keeping" lines.
3. **Ask**, then run with `--yes`. Deletion is permanent (Trash would free nothing). One
   approval covers only the categories you showed.
4. **Your call** items are never deleted by the script. Explain each trade-off, check what
   is in use, and get a separate yes for each.

## Settings

Optional, per machine, in `~/.config/free-storage/config.json`:

```json
{
  "projects_root": "~/Projects",
  "backup_dir": "~/free-storage-backups",
  "keep": ["folder-name-inside-a-build-folder"],
  "keep_kotlin": ["2.3.10"]
}
```

Without it, the first of `~/Projects`, `~/DyorProjects` or `~/code` is used.

## What the script protects

- **Build folders** are removed only if Git ignores them and tracks nothing inside, and no
  file in them changed in the last 30 minutes. A subfolder holding videos, CSV/TSV/JSONL,
  SQLite files or signing keys is kept. Other file types are **not** detected, so list any
  other hand-made data in `keep`.
- **Release files** (`mapping.txt`, `.aab`, `.ipa`, `.xcarchive`, release `.apk`) are copied
  to `backup_dir` and compared before deletion. Without the matching mapping file or archive,
  crash reports from a shipped build may be unreadable. Each run makes a new dated copy, so
  prune old backups, and keep a copy off this disk.
- **IDE LocalHistory** (the editor's record of source changes) is backed up before IDE caches go.
- Categories are skipped while their app or build tool is running.

## Kotlin/Native versions

JetBrains publishes the Kotlin/Native compiler, which turns Kotlin into native binaries (in a
KMP app, the iOS side; Android uses Kotlin/JVM). The Kotlin Gradle plugin downloads it into
`~/.konan/kotlin-native-prebuilt-<host>-<version>`, matching the project's Kotlin version.
Old versions pile up: one Mac had eleven, about 14 GB including dependencies. `~/.konan/dependencies` holds
shared toolchain downloads (such as LLVM); leave it.

The `konan` category keeps every version referenced under `projects_root` (version catalogs,
Gradle scripts, `gradle.properties`), everything in `keep_kotlin`, the newest installed
version, anything that arrived in the last 24 hours, and any version with open files. It removes nothing if it finds no references.
"Delete all but the newest" is deliberately not the rule: projects upgrade at different times.

Limits: it reads only checked-out files (not other branches), and skips `archive/`,
`_private/` and dependency folders. A wrongly removed version should download again on the
next build.

### Automatic pruning

```bash
python3 scripts/free_storage.py watch install     # also: status, uninstall
```

Installs a per-user launchd agent that runs the `konan` cleanup **without asking** when
`~/.konan` gains a version folder, and weekly on Mondays at noon. The log is
`~/Library/Logs/free-storage-konan.log`. This is persistent configuration: install it only
after the user agrees. It points at the script's current path, so install it from a stable
checkout (not a temporary worktree or a branch that may not stay checked out), and reinstall
if the repo moves.

## Lessons that save time

- `du` counts copy-on-write clones at full size. Chrome's
  `/private/var/folders/*/*/X/com.google.Chrome.code_sign_clone` can look like many GB while
  using little real space.
- When checking whether an app is running, don't `grep` a process list from a shell whose own
  command line contains the pattern; it matches itself. The script excludes its own process
  and parents. The same goes for `lsof` on the folder your shell is in.
- Deleting simulator runtimes uses `xcrun simctl runtime delete <id>`; check booted devices
  and project references first. A download asset can remain under
  `/System/Library/AssetsV2` afterwards. Don't remove system folders by hand.
- Apple Intelligence: System Settings > Apple Intelligence & Siri. Sources disagree on
  whether turning it off frees the model storage on macOS 26, so measure.
- A folder dated today, or named like a backup or crash capture, is someone's work. Keep it.
