---
name: rn-new-arch-migrate
description: Migrate a React Native app to the New Architecture (Fabric + TurboModules + Hermes) safely, and diagnose new-arch build/runtime errors. Use when upgrading RN, enabling newArchEnabled, or when a dependency breaks under the New Architecture.
---

# Migrating React Native to the New Architecture

The New Architecture (Fabric renderer + TurboModules + bridgeless) is the default on recent RN. Migrations fail mostly because of **one incompatible dependency**, not the core switch.

## Pre-flight: audit your dependencies first

Before flipping anything, list native deps and check each for new-arch support:

```bash
npx react-native config | grep -i name
```

For each native module, confirm the version you use supports Fabric/TurboModules (check its README/releases). **One unready lib will crash the whole app at startup** under the new arch — this is the #1 migration failure.

## Enable it

`android/gradle.properties`:
```properties
newArchEnabled=true
hermesEnabled=true
```

iOS:
```bash
cd ios && RCT_NEW_ARCH_ENABLED=1 pod install
```

Then a full clean build (see `rn-debug-build-failures` for the reset ladder).

## Symptom → cause map

| Symptom | Cause | Fix |
|---|---|---|
| White screen + immediate crash on launch | a native module isn't TurboModule-ready | find it (comment out suspects), upgrade or replace it |
| `Unable to find module for <X>` | old-arch-only native module | wait for a compatible release or interop-layer it |
| Layout/animation glitches | component relies on old Paper renderer internals | update to a Fabric-compatible version |
| Builds but `requireNativeComponent` warns | view manager not migrated | use the lib's Fabric component export |

## Strategy

- Upgrade RN and deps **first**, get it green on the **old** arch, *then* flip `newArchEnabled`. Don't change both at once — you won't know what broke.
- The interop layer lets many old modules run under new arch; try it before ripping a dependency out.
- If one critical lib has no new-arch version, it's valid to stay on the old arch until it ships one. Don't force it.

## Done when

- [ ] App launches and core flows work with `newArchEnabled=true`
- [ ] No "module not found" / TurboModule errors in logs
- [ ] Release build tested on a real device
