---
name: low-memory-mac-builds
description: One heavy job at a time on a Mac with 8 GB of RAM (also worth applying up to 16 GB), for Android, iOS and Kotlin Multiplatform work. Read BEFORE starting any Gradle or Xcode build, test run, archive or upload, before booting an Android emulator or iOS simulator, and before planning how to verify a change, including background builds and builds started by subagents or other agent sessions. Also use when the Mac is slow during mobile work, a Gradle daemon "disappeared unexpectedly", or an Xcode build fails with exit 65 in Compile Kotlin Framework. Includes a read-only check script. Mac only.
version: 1.0.0
---

# One heavy job at a time

Free disk space doesn't add memory. On a Mac with 8 GB (and often 16 GB), never overlap these:

- a Gradle build or test run (including one started by Xcode, Android Studio or a publishing tool)
- an Xcode build, test or archive
- a store upload
- a running Android emulator
- a booted iOS simulator

The one allowed pairing is a single simulator or emulator **with nothing building**, to run and test the app.

## Before starting any of them

Run the check from this skill's folder, naming what you are about to start:

```bash
./preflight.sh build        # or: simulator | emulator
```

Exit 0 means go. Exit 1 lists what is in the way.

- **Yours** (this session started it): finish it or stop it first.
- **Not yours** (another session, a publishing tool, the user): don't stop it. Wait, or ask.
- Run the check again right before each next step. Things change during a long build.

A background command, a subagent and another session all count. "It runs in the background" is not a reason to start a second one.

The check reduces mistakes; it doesn't lock anything. Two sessions checking at the same moment can both be told to go, and a build started inside an IDE is only noticed while its daemon is busy.

## Order for checking a change on Android and iOS

Finish and clean up each step before the next.

1. Unit tests and Android builds (one Gradle command).
2. `./gradlew --stop` (idle daemons can hold gigabytes).
3. iOS build with nothing booted: `-destination 'generic/platform=iOS Simulator'`.
4. `./gradlew --stop`, boot **one** simulator, test, then `xcrun simctl shutdown <udid>`.
5. Boot the emulator, test, then `adb -e emu kill`.
6. Device build and install last.

Tell the user up front that this is serial. Don't overlap steps to save time.

## Why

- A Gradle heap of 4 GB plus a Kotlin daemon of 3 GB (`org.gradle.jvmargs`, `kotlin.daemon.jvmargs` in `gradle.properties`) can claim about 7 of 8 GB. Check what your project sets.
- Seen on an 8 GB Mac: a verification build run beside a TestFlight archive got the Gradle daemon killed, and the archive failed (exit 65, *Compile Kotlin Framework*).
- Seen on the same Mac: iOS and Android builds at once, with an emulator and a simulator, left 137 MB of memory unused and 17.1 of 18.4 GB of swap in use (the Mac had also been up for 59 days). Shutting down just the emulator and simulator brought swap to 13.2 GB.

These are observations, not a benchmark. How much total time running serially saves has not been measured.

## If the Mac is already slow

Look at `sysctl vm.swapusage`, `memory_pressure` and `uptime`. Stop only your own jobs. After a long uptime with heavy swap, suggest a restart once no work is running.

## Making it stick

A skill is only read when an agent loads it. To remind every session, add one line to your agent's global instructions (for Claude Code, `~/.claude/CLAUDE.md`):

> Before any Gradle or Xcode build, test run or upload, and before booting an Android emulator or iOS simulator, use the `low-memory-mac-builds` skill and run its `preflight.sh`.
