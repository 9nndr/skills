---
name: cross-compilation
description: "Diagnose or configure toolchains, target ABI, sysroots, linker scripts, archive ordering and host/target dependency selection for embedded C and C++ builds."
---

# Cross Compilation

## Capture the exact failing invocation

Get target architecture, instruction set, endianness, ABI and floating-point policy, compiler/libraries/sysroot versions, command lines and link map. Identify startup objects, linker script, memory map and expected loader or runtime.

## Find the first incompatible artifact

1. Expand the compiler driver's actual options and search paths. Check sysroot use and build-machine helpers, package discovery and pkg-config selection. Compare compiler and linker inputs with ELF headers and target attributes from trusted toolchain programs.
2. For an undefined symbol, inspect provider/consumer symbol spelling, linkage, archive order, archive extraction and section retention in the map. Verify weak/strong definitions, extern C boundaries and LTO tool compatibility as indicated.
3. For a successful link that fails on target, inspect entry address, load/runtime regions, vector retention, startup copy/zero tables, stack alignment and dynamic interpreter/library requirements. Compare section and segment addresses to the artifact consumed by the loader.
4. Avoid broad linker flag changes until the map demonstrates their effects. Keep host tools, target tools and libraries pinned to their intended ABI. Use inspection workflows for unknown binaries to avoid executing them.

## Verify and deliver

For a library with mismatched ARM floating-point attributes, record the object origin and compile flags, rebuild that dependency with compatible ABI and inspect the new link result. Return exact invocations, ELF/map evidence, artifact sizes, remaining target boot checks and achieved L0–L5 levels.
