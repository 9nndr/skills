# Embedded systems AI skill catalog

Browse 45 standalone Codex skills by engineering domain, or search this page for a skill name, platform, or task. Each purpose comes from the linked skill's metadata.

Start with [profile membership](#profile-membership) to choose an installation bundle. The [original topic mapping](#original-topic-mapping) explains how 48 requested topics map to the 45 installed skills.

## Embedded firmware and architecture

| Skill | Engineering purpose |
| --- | --- |
| [driver-development](../skills/driver-development/SKILL.md) | Build or revise embedded peripheral and component drivers, including register setup, transactions, interrupt handling, polling and DMA ownership. |
| [embedded-architecture](../skills/embedded-architecture/SKILL.md) | Design embedded firmware architecture and define task, interrupt, driver, power and persistence boundaries against hardware and resource constraints. |
| [embedded-c-cpp](../skills/embedded-c-cpp/SKILL.md) | Implement or inspect embedded C and C++ at the language level, including undefined behavior, integer widths, lifetime, ISR sharing, MMIO and DMA buffer contracts. |
| [embedded-multimedia](../skills/embedded-multimedia/SKILL.md) | Design or troubleshoot embedded audio or video capture, buffering, encoding, playback and packetized streaming when DMA, timestamps, clock drift, packet loss or latency matter. |
| [embedded-storage](../skills/embedded-storage/SKILL.md) | Design or diagnose flash, EEPROM, LittleFS and embedded storage when erase/program geometry, acknowledgement, atomicity, wear, synchronization or recovery matters. |
| [firmware-development](../skills/firmware-development/SKILL.md) | Implement a production firmware feature or behavior change across initialization, runtime, shutdown and recovery, using existing architecture and interfaces. |
| [firmware-refactoring](../skills/firmware-refactoring/SKILL.md) | Restructure deployed embedded firmware while preserving external behavior, real-time constraints, binary interfaces and stored data across supported hardware variants. |

## Debugging and fault analysis

| Skill | Engineering purpose |
| --- | --- |
| [cortex-m-fault-analysis](../skills/cortex-m-fault-analysis/SKILL.md) | Analyze ARM Cortex-M HardFaults and configurable exceptions by decoding available status registers or correlating captured exception context with the matching firmware image. |
| [embedded-debugging](../skills/embedded-debugging/SKILL.md) | Investigate embedded and hardware-software failures using synchronized bench captures, fault records, reset evidence, exact binaries and peripheral state. |
| [firmware-logging](../skills/firmware-logging/SKILL.md) | Design embedded firmware diagnostics and trace pipelines with severity, event schemas, rate limits, timing provenance, crash evidence, or bounded storage and transport. |
| [production-failure-analysis](../skills/production-failure-analysis/SKILL.md) | Analyze deployed firmware incidents and field returns using versioned crash evidence, cohorts, hardware provenance, containment and corrective-action verification. |

## Resource optimization

| Skill | Engineering purpose |
| --- | --- |
| [engineering-calculators](../skills/engineering-calculators/SKILL.md) | Calculate embedded timer, PWM, UART, ADC, bus, buffering and power budgets, or compare firmware size and CRC from local artifacts. Use for reproducible calculations with explicit units and peripheral assumptions. |
| [firmware-performance](../skills/firmware-performance/SKILL.md) | Measure and improve embedded latency, jitter, CPU cost, DMA or cache overhead and throughput against explicit deadlines and workloads. |
| [memory-optimization](../skills/memory-optimization/SKILL.md) | Reduce or bound firmware flash, RAM, stack, heap and fragmentation costs using linker maps, allocation lifetimes and target high-water evidence. |
| [power-optimization](../skills/power-optimization/SKILL.md) | Diagnose excess current and improve battery-powered firmware using current traces, operating-state residency, radio retries and board leakage evidence. |

## Microcontroller platforms

| Skill | Engineering purpose |
| --- | --- |
| [esp32-development](../skills/esp32-development/SKILL.md) | Build, configure or diagnose ESP32 firmware where ESP-IDF targets, components, partitions, task affinity, watchdogs or radio and sleep modes drive decisions. |
| [stm32-development](../skills/stm32-development/SKILL.md) | Implement or bring up STM32 firmware with family-specific clocks, pin multiplexing, HAL or LL, startup, interrupts, DMA and low-power modes. |

## RTOS and operating systems

| Skill | Engineering purpose |
| --- | --- |
| [embedded-linux-development](../skills/embedded-linux-development/SKILL.md) | Develop or diagnose embedded Linux board software, device tree, kernel and userspace integration, service lifecycle or runtime resource behavior. |
| [freertos-development](../skills/freertos-development/SKILL.md) | Design or implement FreeRTOS task, queue, mutex, notification, timer, memory and ISR integration against the selected kernel and port. |
| [rtos-debugging](../skills/rtos-debugging/SKILL.md) | Investigate RTOS hangs, deadlocks, priority inversion, missed wakeups, starvation, stack overflow or scheduler latency from task and interrupt evidence. |
| [yocto-development](../skills/yocto-development/SKILL.md) | Build or debug Yocto and BitBake metadata, recipes, dependencies, layers, images, SDK output and reproducibility for embedded Linux targets. |

## Communication and connectivity

| Skill | Engineering purpose |
| --- | --- |
| [bluetooth-development](../skills/bluetooth-development/SKILL.md) | Design or debug BLE advertising, connection establishment, GATT, pairing, bonding, and throughput for an embedded peripheral or central, including failures tied to MTU, controller resources, or reconnects. |
| [cellular-connectivity](../skills/cellular-connectivity/SKILL.md) | Diagnose modem startup, SIM readiness, network registration, packet attachment and data context failures on owned cellular IoT devices. Use the platform SDK skill for application integration or SDK APIs. |
| [communication-protocols](../skills/communication-protocols/SKILL.md) | Design or diagnose UART, SPI, I2C, CAN and RS485 links when framing, arbitration, electrical timing or DMA ownership determine correctness. |
| [gnss-development](../skills/gnss-development/SKILL.md) | Integrate GNSS receivers and investigate acquisition, fix quality, time-to-first-fix, receiver messages, antenna conditions and time synchronization. |
| [iot-networking](../skills/iot-networking/SKILL.md) | Design or repair MQTT and HTTP sessions, delivery semantics, telemetry queues and application reconnect behavior on embedded IP links. |
| [network-debugging](../skills/network-debugging/SKILL.md) | Localize IP, DNS, TCP, UDP or TLS failures using aligned device logs, endpoint settings and authorized packet captures. |
| [quectel-development](../skills/quectel-development/SKILL.md) | Integrate a specific Quectel modem or OpenCPU SDK using the matching AT dialect, task APIs, power and serial control, and module firmware. |

## Hardware and electronics

| Skill | Engineering purpose |
| --- | --- |
| [datasheet-analysis](../skills/datasheet-analysis/SKILL.md) | Extract and reconcile embedded datasheet, reference manual, device appendix and silicon errata requirements for a specific part or peripheral. |
| [hardware-analysis](../skills/hardware-analysis/SKILL.md) | Analyze embedded schematics, board interfaces, power, reset, clocks and electrical margins when selecting components, preparing board integration or reviewing a hardware design. |
| [hardware-validation](../skills/hardware-validation/SKILL.md) | Plan or conduct physical validation of board and firmware combinations using calibrated fixtures, environmental corners, hardware-in-the-loop measurements, and requirement acceptance limits. |

## Security and reliability

| Skill | Engineering purpose |
| --- | --- |
| [bootloader-ota](../skills/bootloader-ota/SKILL.md) | Design or verify bootloader handoff, image signing and compatibility checks, OTA install, trial boot, confirmation, recovery and rollback on embedded products. |
| [embedded-security](../skills/embedded-security/SKILL.md) | Review and harden embedded firmware trust boundaries, credential lifecycle, secure boot configuration, defensive parsing and production debug access. Apply to authorized defensive design, review and remediation. |
| [firmware-reliability](../skills/firmware-reliability/SKILL.md) | Design fault containment, degradation, watchdog supervision and recovery for embedded firmware, or investigate changes to reset policy, progress checks and retry budgets. |

## Engineering workflows and verification

| Skill | Engineering purpose |
| --- | --- |
| [build-system-engineering](../skills/build-system-engineering/SKILL.md) | Design or repair embedded CMake, Make and Ninja build graphs, board variants, generated artifacts, dependency tracking and incremental rebuilds. Use cross-compilation for target ABI and sysroot issues. |
| [ci-cd-engineering](../skills/ci-cd-engineering/SKILL.md) | Develop or repair firmware CI pipelines, build matrices, artifact provenance, test gates, and hardware-runner scheduling. Use release management for artifact acceptance, distribution and rollback decisions. |
| [cross-compilation](../skills/cross-compilation/SKILL.md) | Diagnose or configure toolchains, target ABI, sysroots, linker scripts, archive ordering and host/target dependency selection for embedded C and C++ builds. |
| [embedded-review](../skills/embedded-review/SKILL.md) | Review existing embedded code or patches for concrete regressions in hardware behavior, timing, concurrency, memory, persistence and recovery. |
| [engineering-risk-analysis](../skills/engineering-risk-analysis/SKILL.md) | Construct or update an embedded engineering risk register, failure mode analysis or mitigation review for safety, reliability, manufacturability, supply, integration and release risks. |
| [firmware-release-management](../skills/firmware-release-management/SKILL.md) | Assemble or audit an embedded firmware release, including artifact identity, size and compatibility gates, evidence traceability, signing, release notes, deployment readiness and rollback. |
| [firmware-testing](../skills/firmware-testing/SKILL.md) | Define or implement firmware tests across host mocks, simulator, target software and hardware-in-the-loop, with requirements traceability, timing and fault injection coverage. |
| [python-engineering](../skills/python-engineering/SKILL.md) | Build or maintain offline Python tools for embedded build artifacts, fixtures, logs and data conversion with deterministic output and robust input validation. |
| [requirements-engineering](../skills/requirements-engineering/SKILL.md) | Elicit, refine and trace measurable embedded product and firmware requirements, with defined conditions, tolerances, priorities, and acceptance evidence before implementation or qualification. |
| [system-design-review](../skills/system-design-review/SKILL.md) | Challenge embedded system designs, tradeoffs and decision assumptions across hardware, firmware, power, timing, storage and interconnect with evidence and counterexamples. |
| [technical-documentation](../skills/technical-documentation/SKILL.md) | Write or revise firmware interface specs, design records, bench procedures, integration guides and release documentation with precise versioning and verifiable instructions. |

## Profile membership

Profiles overlap. The MCU, Linux, and IoT profiles include all core skills.

| Profile | Skills | Membership |
| --- | ---: | --- |
| **core** | 9 | `embedded-architecture`, `embedded-c-cpp`, `datasheet-analysis`, `embedded-debugging`, `embedded-review`, `firmware-development`, `firmware-testing`, `hardware-validation`, `requirements-engineering` |
| **mcu** | 21 | Core plus `stm32-development`, `esp32-development`, `freertos-development`, `driver-development`, `rtos-debugging`, `cortex-m-fault-analysis`, `hardware-analysis`, `communication-protocols`, `memory-optimization`, `firmware-performance`, `power-optimization`, `engineering-calculators` |
| **linux** | 18 | Core plus `embedded-linux-development`, `yocto-development`, `cross-compilation`, `build-system-engineering`, `network-debugging`, `embedded-multimedia`, `ci-cd-engineering`, `firmware-performance`, `memory-optimization` |
| **iot** | 24 | Core plus `quectel-development`, `cellular-connectivity`, `gnss-development`, `communication-protocols`, `iot-networking`, `bluetooth-development`, `network-debugging`, `embedded-security`, `bootloader-ota`, `embedded-storage`, `firmware-reliability`, `firmware-logging`, `power-optimization`, `engineering-calculators`, `firmware-performance` |
| **complete** | 45 | All catalog skills. |

## Original topic mapping

<details>
<summary>See the original 48 requested topics and three consolidations</summary>

## Core embedded engineering

| Requested | Implemented | Rationale for consolidation |
| --- | --- | --- |
| `embedded-architecture` | [embedded-architecture](../skills/embedded-architecture/SKILL.md) |  |
| `embedded-c-cpp` | [embedded-c-cpp](../skills/embedded-c-cpp/SKILL.md) |  |
| `embedded-review` | [embedded-review](../skills/embedded-review/SKILL.md) |  |
| `datasheet-analysis` | [datasheet-analysis](../skills/datasheet-analysis/SKILL.md) |  |
| `hardware-analysis` | [hardware-analysis](../skills/hardware-analysis/SKILL.md) |  |
| `firmware-development` | [firmware-development](../skills/firmware-development/SKILL.md) |  |
| `driver-development` | [driver-development](../skills/driver-development/SKILL.md) |  |
| `firmware-refactoring` | [firmware-refactoring](../skills/firmware-refactoring/SKILL.md) |  |

## Debugging and optimization

| Requested | Implemented | Rationale for consolidation |
| --- | --- | --- |
| `embedded-debugging` | [embedded-debugging](../skills/embedded-debugging/SKILL.md) |  |
| `rtos-debugging` | [rtos-debugging](../skills/rtos-debugging/SKILL.md) |  |
| `cortex-m-fault-analysis` | [cortex-m-fault-analysis](../skills/cortex-m-fault-analysis/SKILL.md) |  |
| `memory-optimization` | [memory-optimization](../skills/memory-optimization/SKILL.md) |  |
| `firmware-performance` | [firmware-performance](../skills/firmware-performance/SKILL.md) |  |
| `power-optimization` | [power-optimization](../skills/power-optimization/SKILL.md) |  |
| `hardware-software-debugging` | [embedded-debugging](../skills/embedded-debugging/SKILL.md) | Both start by correlating firmware events with signals, reset state and board evidence. One entry point owns this evidence path. |
| `production-failure-analysis` | [production-failure-analysis](../skills/production-failure-analysis/SKILL.md) |  |

## Platform engineering

| Requested | Implemented | Rationale for consolidation |
| --- | --- | --- |
| `stm32-development` | [stm32-development](../skills/stm32-development/SKILL.md) |  |
| `esp32-development` | [esp32-development](../skills/esp32-development/SKILL.md) |  |
| `freertos-development` | [freertos-development](../skills/freertos-development/SKILL.md) |  |
| `embedded-linux-development` | [embedded-linux-development](../skills/embedded-linux-development/SKILL.md) |  |
| `yocto-development` | [yocto-development](../skills/yocto-development/SKILL.md) |  |
| `quectel-development` | [quectel-development](../skills/quectel-development/SKILL.md) |  |
| `gnss-development` | [gnss-development](../skills/gnss-development/SKILL.md) |  |

## Communication and connectivity

| Requested | Implemented | Rationale for consolidation |
| --- | --- | --- |
| `communication-protocols` | [communication-protocols](../skills/communication-protocols/SKILL.md) |  |
| `iot-networking` | [iot-networking](../skills/iot-networking/SKILL.md) |  |
| `cellular-connectivity` | [cellular-connectivity](../skills/cellular-connectivity/SKILL.md) |  |
| `bluetooth-development` | [bluetooth-development](../skills/bluetooth-development/SKILL.md) |  |
| `network-debugging` | [network-debugging](../skills/network-debugging/SKILL.md) |  |
| `embedded-multimedia` | [embedded-multimedia](../skills/embedded-multimedia/SKILL.md) |  |

## Reliability, security and storage

| Requested | Implemented | Rationale for consolidation |
| --- | --- | --- |
| `embedded-security` | [embedded-security](../skills/embedded-security/SKILL.md) |  |
| `bootloader-ota` | [bootloader-ota](../skills/bootloader-ota/SKILL.md) |  |
| `embedded-storage` | [embedded-storage](../skills/embedded-storage/SKILL.md) |  |
| `firmware-reliability` | [firmware-reliability](../skills/firmware-reliability/SKILL.md) |  |
| `watchdog-recovery` | [firmware-reliability](../skills/firmware-reliability/SKILL.md) | Watchdog supervision and recovery share the progress, reset-loop and safe-state contract. |
| `firmware-logging` | [firmware-logging](../skills/firmware-logging/SKILL.md) |  |
| `firmware-testing` | [firmware-testing](../skills/firmware-testing/SKILL.md) |  |
| `hardware-validation` | [hardware-validation](../skills/hardware-validation/SKILL.md) |  |

## Build and development infrastructure

| Requested | Implemented | Rationale for consolidation |
| --- | --- | --- |
| `build-system-engineering` | [build-system-engineering](../skills/build-system-engineering/SKILL.md) |  |
| `cross-compilation` | [cross-compilation](../skills/cross-compilation/SKILL.md) |  |
| `ci-cd-engineering` | [ci-cd-engineering](../skills/ci-cd-engineering/SKILL.md) |  |
| `firmware-release-management` | [firmware-release-management](../skills/firmware-release-management/SKILL.md) |  |
| `python-engineering` | [python-engineering](../skills/python-engineering/SKILL.md) |  |
| `engineering-calculators` | [engineering-calculators](../skills/engineering-calculators/SKILL.md) |  |

## Documentation and engineering management

| Requested | Implemented | Rationale for consolidation |
| --- | --- | --- |
| `technical-documentation` | [technical-documentation](../skills/technical-documentation/SKILL.md) |  |
| `requirements-engineering` | [requirements-engineering](../skills/requirements-engineering/SKILL.md) |  |
| `system-design-review` | [system-design-review](../skills/system-design-review/SKILL.md) |  |
| `critical-thinking` | [system-design-review](../skills/system-design-review/SKILL.md) | Assumption testing and counterexamples are part of the same evidence-based design review. |
| `engineering-risk-analysis` | [engineering-risk-analysis](../skills/engineering-risk-analysis/SKILL.md) |  |

</details>
