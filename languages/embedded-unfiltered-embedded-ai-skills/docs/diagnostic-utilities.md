# Diagnostic utilities

Each utility is installed with its owning skill and uses Python's standard library. Resolve the script relative to the selected skill's `SKILL.md` and pass the intended artifact. The script can run from any project directory. Use `--help` for command options, `--json` to feed downstream analysis and `--verbose` for additional evidence. The utilities read local files and print summaries. Preserve exact build identity and input locations for follow-up.

| Command | Inputs and evidence |
| --- | --- |
| `memory-report.py map` | GNU ld text map output sections, region coverage and file line numbers. [Artifact formats](../skills/memory-optimization/references/artifact-formats.md) |
| `memory-report.py stack` | GCC tab-separated .su records, bounds labels and compiler source locations. [Artifact formats](../skills/memory-optimization/references/artifact-formats.md) |
| `memory-report.py elf` | ELF32/ELF64 load segments, offsets and sizes from the program header table. [Artifact formats](../skills/memory-optimization/references/artifact-formats.md) |
| `fault-registers.py` | Supplied Cortex-M3/M4/M7 status values, known flags and uninterpreted bits. [Decoder scope](../skills/cortex-m-fault-analysis/references/register-decoding.md) |
| `firmware-log.py` | Normalized uptime, level and component text events, clock regressions and source lines. [Log format](../skills/firmware-logging/references/log-format.md) |
| `at-log.py` | Sanitized serial TX/RX text, terminal responses and ambiguous interleaving. [AT capture format](../skills/quectel-development/references/at-capture.md) |
| `nmea-log.py` | Checksum and GGA/RMC status summaries from standard-shaped printable sentences. [NMEA format](../skills/gnss-development/references/nmea-format.md) |
| `bitbake-log.py` | BitBake console and compiler diagnostic counts with input line references. Original excerpts and embedded paths require `--raw`. [Build log markers](../skills/yocto-development/references/build-log-format.md) |
| `task-stats.py` | Normalized task counters, lowest reported stack headroom and highest runtime contribution. [Task CSV contract](../skills/rtos-debugging/references/task-stats-format.md) |
| `trace-stats.py packets` | Sorted offline receive sequence IDs and unique-payload rate over a declared receive window. [Trace formats](../skills/firmware-performance/references/trace-formats.md) |
| `trace-stats.py latency` | Exact nearest-rank quantiles from exported integer microsecond measurements. [Trace formats](../skills/firmware-performance/references/trace-formats.md) |

The repository maintenance command [skill-tokens.py](../scripts/skill-tokens.py) uses the existing PyYAML dependency and remains in the checkout. [Token estimates](token-efficiency.md)

The [NMEA test fixture](../tests/fixtures/diagnostics/observations.nmea) uses independently generated synthetic coordinates, timestamps, and receiver fields. Its GGA and RMC checksums were computed by XORing the ASCII bytes between `$` and `*`. One GGA record deliberately flips the low checksum bit, and a separate malformed line tests format rejection.

The bundled utilities read artifacts directly. To create a report, use the executable from the same toolchain as the build. In Windows PowerShell, `Get-Command arm-none-eabi-gcc, arm-none-eabi-size, arm-none-eabi-objdump, arm-none-eabi-readelf -CommandType Application` checks PATH. You can also invoke a configured executable with `& $sizeExe -A $elf`, where `$sizeExe` is its full path. In Bash, use `command -v` or quote a full tool path and pass the arguments separately. Check the tool version and artifact path before capturing results. A missing build tool does not prevent analysis of an existing compatible report.
