---
name: yocto-development
description: "Build or debug Yocto and BitBake metadata, recipes, dependencies, layers, images, SDK output and reproducibility for embedded Linux targets."
---

# Yocto development

Use when BitBake parsing, tasks, sysroots, packages or image assembly drive the problem. Use embedded Linux development for behavior on the already assembled image.

## Establish target identity

Confirm board/SoC and any companion MCU, hardware revision, Yocto release and BitBake version, layer commits and compatibility, MACHINE and DISTRO, BSP/SDK version, compiler/version, and recipe and image software revisions. Mark a companion MCU as inapplicable when absent. Avoid release-specific syntax or decisions until identity is verified.

## Workflow

1. Identify the failing task and the first causal diagnostic. Inspect effective variables, overrides, recipe selection, applied appends and the relevant task's log and generated environment locally. Redact URLs, tokens and proprietary values before sharing outputs.
2. Trace build dependencies into the recipe sysroot and runtime dependencies into package/image metadata. Check native versus target providers, compiler/sysroot and task ordering. Make changes at the proper layer or recipe boundary and preserve reproducible source pins.
3. Rebuild the affected task with the smallest safe command and compare signatures or logs when needed. Preserve shared-state and download caches. Escalate to controlled clean rebuild only with a diagnosed artifact issue.
4. Test packaging or image content, SDK use or boot on the exact target as required. Verify any license metadata or source availability claims against the inputs.

Run [bitbake-log.py](scripts/bitbake-log.py) with `/path/console.log --json` for a large failure log. Use the [marker guide](references/build-log-format.md) before interpreting the first compiler error or task footer.

## Evidence and output

Deliver the metadata change and layer provenance, task and image evidence, achieved L0–L5 and remaining runtime checks. For example, validate a missing header against the recipe sysroot and build-time provider, then rebuild the actual image to check integration.
