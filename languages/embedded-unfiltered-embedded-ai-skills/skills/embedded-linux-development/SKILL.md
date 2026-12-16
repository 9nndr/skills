---
name: embedded-linux-development
description: "Develop or diagnose embedded Linux board software, device tree, kernel and userspace integration, service lifecycle or runtime resource behavior."
---

# Embedded Linux development

Use for target Linux runtime, driver binding, device-tree integration or service behavior. Use Yocto development for recipes, layers and image assembly.

## Establish target identity

Confirm SoC and any companion MCU, board and silicon revisions, BSP/SDK, bootloader and kernel versions/config, device-tree source and active blob, compiler and target ABI, distro/rootfs and service versions. Mark a companion MCU as inapplicable when absent. Keep board-specific decisions gated on identity.

## Workflow

1. Trace boot provenance from bootloader to live rootfs. Verify the running device tree, driver binding, regulators/clocks/GPIO, kernel config, permissions and service dependencies before changing a board interface.
2. Establish whether evidence lies in kernel, process or system service. For rising memory, compare PSS/anonymous mappings, page cache and slab, cgroup limits and workload duration. Attribute a trend before calling it a leak. Account for allocator retained arenas and mmap lifecycle.
3. Verify userspace/kernel ABI and real device contracts. Keep errors and restarts bounded. Confirm cross-built binaries, kernel modules and deployable images match target runtime and board revision.
4. Exercise cold boot, service restart, device removal and workload on authorized devices where relevant. Preserve a known-good image and recovery console before deployment changes.

## Evidence and output

Provide concrete logs, configuration or patch, runtime checks and achieved L0–L5. For example, correlate growth in anonymous PSS with allocation lifetime over steady workload phases before profiling a suspected userspace leak.
