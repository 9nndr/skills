# Embedded Unfiltered AI Skills v1.2.0

Install and manage 45 embedded engineering skills through a shared Python CLI, with PowerShell entry points on Windows and Bash entry points on Linux and macOS. The five installation profiles are `core`, `mcu`, `linux`, `iot`, and `complete`.

- Install per user or per project. Update and uninstall check package ownership and identity, and recovery can resume an interrupted transaction.
- Protected moves refuse occupied destinations. The installer retains archives when it detaches an original package or needs manual recovery.
- Markdown validation now resolves document paths consistently before checking anchors and containment.
- Original repository material is licensed under the [Apache License 2.0](../LICENSE). External dependencies retain their upstream terms. The NMEA test fixture uses independently generated synthetic records.

See the [installation guide](installation.md) to install or upgrade. Preview managed changes with the update command's `--dry-run` option. See [maintenance](maintenance.md#interrupted-transaction) for recovery and [compatibility](compatibility.md) for filesystem and runtime requirements.

The merged implementation passed all six hosted Windows, Ubuntu, and macOS jobs on Python 3.11 and 3.14. Native Windows 11 discovery verified all 45 user skills and the optional global instructions. Windows 10, WSL2, and power-loss recovery remain unverified.
