# Embedded Unfiltered AI Skills

**45 AI agent skills for embedded systems engineering**, packaged for Codex. Use five installation profiles to start with the workflows you need, from embedded firmware development and hardware debugging to architecture review, reliability, and firmware optimization.

[![Engineering skills: 45](https://img.shields.io/badge/engineering%20skills-45-blue)](docs/skill-catalog.md)
[![Installation profiles: 5](https://img.shields.io/badge/installation%20profiles-5-blue)](#installation-profiles)
[![Latest GitHub release](https://img.shields.io/github/v/release/embedded-unfiltered/embedded-ai-skills)](https://github.com/embedded-unfiltered/embedded-ai-skills/releases/latest)
[![License: Apache 2.0](https://img.shields.io/github/license/embedded-unfiltered/embedded-ai-skills)](LICENSE)
[![Python: 3.11 or later](https://img.shields.io/badge/Python-3.11%2B-blue)](docs/installation.md)
[![Verify skill library workflow on main](https://github.com/embedded-unfiltered/embedded-ai-skills/actions/workflows/verify.yml/badge.svg?branch=main&event=push)](https://github.com/embedded-unfiltered/embedded-ai-skills/actions/workflows/verify.yml?query=branch%3Amain)
[![Installer verification: Windows, Linux and macOS](https://img.shields.io/badge/installer%20CI-Windows%20%7C%20Linux%20%7C%20macOS-blue)](docs/compatibility.md#host-compatibility)

[Catalog](docs/skill-catalog.md) · [Profiles](#installation-profiles) · [Quick start](#quick-start) · [Examples](#practical-examples) · [Diagnostics](#diagnostic-utilities) · [Verification](#verification-and-compatibility) · [Documentation](#documentation)

## Key capabilities

- **Debug from evidence.** Correlate exact builds with fault registers, logs, task counters, and bench captures. Separate recorded facts from hypotheses.
- **Review architecture and reliability.** Examine embedded C and C++, drivers, hardware-software integration, firmware recovery, and safety assumptions.
- **Measure resource and timing costs.** Use deterministic Python utilities for local artifacts and calculations alongside the Codex skills.
- **Install and maintain selected skills.** Use the shared Python CLI or the PowerShell and Bash wrappers on supported hosts. Automated regression tests cover installer lifecycle and diagnostics.

## Engineering domains

| Domain | Example work |
| --- | --- |
| MCU firmware and RTOS | STM32, ESP32, ARM Cortex-M, FreeRTOS, and RTOS debugging |
| Embedded Linux and Yocto | Board software integration, cross-compilation, build failures, and artifact analysis |
| Connectivity and IoT development | Quectel modems, cellular registration, GNSS, Bluetooth, and protocol debugging |
| Hardware and optimization | Board review, timing and power budgets, memory use, and latency |
| Engineering workflows | Embedded architecture and design review, embedded security, firmware testing, and release evidence |

The [complete skill catalog](docs/skill-catalog.md) links to all 45 standalone definitions and explains how they cover 48 requested topics. For AI-assisted embedded engineering, start with the skill closest to the evidence you already have.

## Installation profiles

| Profile | Skills | Choose it for |
| --- | ---: | --- |
| `core` | 9 | Essential embedded engineering workflows |
| `mcu` | 21 | Microcontrollers, RTOS, and resource budgets |
| `linux` | 18 | Embedded Linux, Yocto, and cross-compilation |
| `iot` | 24 | Connectivity, OTA, and device reliability |
| `complete` | 45 | The full library |

Profiles overlap. Combine repeatable `--profile` and `--skill` options to install a custom set. [Exact profile membership](docs/skill-catalog.md#profile-membership)

<a name="install"></a>

## Quick start

Download the [v1.2.0 source ZIP](https://github.com/embedded-unfiltered/embedded-ai-skills/releases/download/v1.2.0/embedded-unfiltered-ai-skills-v1.2.0.zip) and compare its SHA-256 with the [published checksum file](https://github.com/embedded-unfiltered/embedded-ai-skills/releases/download/v1.2.0/SHA256SUMS.txt). Extract the archive, open a terminal in the extracted source directory, and use Python 3.11 or later.

### Windows PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B scripts/deploy.py install --profile core --dry-run
.\.venv\Scripts\python.exe -B scripts/deploy.py install --profile core
```

### Linux and macOS Bash

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
bash scripts/install.sh --profile core --dry-run
bash scripts/install.sh --profile core
```

User copies live in `~/.agents/skills/`. Use `--project ABSOLUTE_PATH` for an existing project's own installation. PowerShell wrappers, optional global instructions, and recovery are covered in the [installation guide](docs/installation.md).

<a name="refresh-or-remove"></a>

<details>
<summary>List, update, or remove installed skills</summary>

Use the same activated virtual environment or the explicit path to its interpreter.

```text
python -B scripts/deploy.py list
python -B scripts/deploy.py update --dry-run
python -B scripts/deploy.py update
python -B scripts/deploy.py uninstall --dry-run
python -B scripts/deploy.py uninstall --yes
```

Use the original `--project` argument for project scope. [Maintenance and recovery](docs/maintenance.md)

</details>

<a name="use-from-any-project"></a>

## Practical examples

Open Codex from your firmware project. Use the skill selector, or name an installed skill explicitly in your prompt:

- **Review a firmware patch.** “Use `$embedded-review` to review this DMA buffer ownership change. Point to concrete regressions and identify the evidence still missing.” Included in `core`.
- **Decode a fault snapshot.** “Use `$cortex-m-fault-analysis` to interpret this Cortex-M4 snapshot: CFSR `0x8200`, HFSR `0x40000000`. Explain what the registers establish.” Included in `mcu`.
- **Inspect an RTOS issue.** “Here are task runtime and stack counters before and after a timeout. Identify what I can compare and what I need to capture next.” Install `rtos-debugging` to make it available for selection.

[Usage and runtime discovery](docs/usage-guide.md) · [Synthetic evaluation cases](evaluations/README.md)

## Diagnostic utilities

Run the bundled Python utilities directly on local artifacts. This read-only example from the checkout decodes a synthetic register snapshot as JSON:

```text
python -B skills/cortex-m-fault-analysis/scripts/fault-registers.py --core cortex-m4 --cfsr 0x8200 --hfsr 0x40000000 --json
```

It reports `PRECISERR`, `BFARVALID`, and `FORCED`. Identifying the source instruction still requires the matching image and captured fault context. [Available utilities and input formats](docs/diagnostic-utilities.md)

## Operating modes

The optional [global engineering instructions](config/AGENTS.md) define conversational mode tokens. Use `/auto` by default, `/executor` for implementation, `/architect` for design, `/debugger` for diagnosis, `/reviewer` for findings, `/validator` for verification, or `/mentor` for explanation. `/modes`, `/status`, and `/skills` summarize the current context. [Installing global instructions](docs/installation.md#global-instructions)

<a name="verify"></a>

## Verification and compatibility

The v1.2.0 release commit passed hosted installer and regression jobs on Windows, Ubuntu, and macOS with Python 3.11 and 3.14. Native Windows 11 also discovered all 45 user skills and loaded the optional global instructions. Windows 10, WSL2, and power-loss recovery remain unverified. Linux-specific workloads such as Yocto builds still need a suitable Linux environment. [Compatibility matrix](docs/compatibility.md#host-compatibility) · [Release CI run](https://github.com/embedded-unfiltered/embedded-ai-skills/actions/runs/47693494762)

<details>
<summary>Run repository checks</summary>

With the dependencies from `requirements.txt` installed:

```bash
python3 -B scripts/validate-skills.py
python3 -B -m unittest discover -s tests -v
for script in scripts/*.sh; do bash -n "$script" || exit; done
```

On Windows use the virtual environment's Python executable for the first two commands. [Verification framework and evidence limits](docs/verification-framework.md)

</details>

## Documentation

- [Install and troubleshoot](docs/installation.md) · [Troubleshooting guide](docs/troubleshooting.md)
- [Upgrade and recover managed skills](docs/maintenance.md) · [Optional Superpowers integration](docs/superpowers-integration.md)
- [v1.2.0 release notes](docs/release-notes-v1.2.0.md) · [Changelog](CHANGELOG.md) · [Token estimates](docs/token-efficiency.md)

## Roadmap

Proposed next steps are broader compatibility checks, more reproducible examples using synthetic artifacts, and a small searchable documentation site if it reduces onboarding friction.

## Contributions

Start with the [contribution guide](CONTRIBUTING.md) and [development workflow](docs/development-guide.md). Use synthetic examples and report what was actually verified. Follow the [security guidance](SECURITY.md) for sensitive reports.

## License

Original repository material is licensed under the [Apache License 2.0](LICENSE). External dependencies and referenced projects retain their own licenses. The [compatibility guide](docs/compatibility.md) links to the applicable upstream terms.
