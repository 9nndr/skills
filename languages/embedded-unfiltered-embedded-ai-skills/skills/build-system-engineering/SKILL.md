---
name: build-system-engineering
description: "Design or repair embedded CMake, Make and Ninja build graphs, board variants, generated artifacts, dependency tracking and incremental rebuilds. Use cross-compilation for target ABI and sysroot issues."
---

# Build System Engineering

## Identify the build contract

Get normal developer and CI entrypoints, generator and tool versions, toolchain file, target variants, source inputs and supported artifact formats. Capture the effective configure, build and link invocations for the failing path.

## Repair graph ownership

1. Locate the earliest failing graph edge. Separate configure-time decisions, build-time dependencies and packaging. Check what causes each generated file to rebuild and which targets consume it, including byproducts and compiler-discovered dependencies.
2. Place includes, defines, standards, link libraries and flags at the owning target with correct propagation. Keep board variants in isolated output directories. Keep generator tools built for the host and product artifacts built for the target.
3. Make post-link stages consume the actual ELF and explicitly declare map, binary and metadata products. Ensure failures propagate through the default build and the declared output is present before success.
4. Record required versions and flags without relying on developer-global settings. Reuse the project's entrypoints and keep cache reset or directory cleanup scoped to disposable build outputs.

## Verify and deliver

For an intermittently stale generated header, compare clean and incremental builds and touch a true generator input. Build under parallelism, switch board variants, and check that unrelated artifacts stay stable. Return the dependency and artifact changes, reproduction and achieved L0–L5 evidence. Document what the build matrix leaves uncovered.
