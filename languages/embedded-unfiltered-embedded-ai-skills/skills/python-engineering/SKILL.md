---
name: python-engineering
description: "Build or maintain offline Python tools for embedded build artifacts, fixtures, logs and data conversion with deterministic output and robust input validation."
---

# Python Engineering

## Identify formats and effects

Get supported Python versions and OSes, normal invocation, sample input variants, expected output and exit status, size constraints and whether writes are authorized. Define units, time zones, encodings and missing-value semantics with fixture inputs.

## Keep computation and I/O inspectable

1. Put calculations and parsing in ordinary functions with typed inputs where useful. Use argparse for CLI validation and separate standard output for results from standard error for diagnostics. Use the standard library when it covers the requirement.
2. Bound file reads or stream large inputs. Reject unsupported or ambiguous schema, check numeric domain and unit conversions, and handle truncation or invalid encodings explicitly. Sort only where ordering is semantically independent.
3. If replacing files, stage and validate output on the same filesystem and use atomic replacement where supported. Decide how to handle concurrent updates and interrupted work. Avoid implicit network, shell evaluation and credential access.
4. Test representative values, boundary/invalid values, CLI exit codes and independent working directories. Use reproducible fixtures and distinguish host portability claims from executed coverage.

## Verify and deliver

For a log latency tool, validate timestamp origin and wrap assumptions with an input fixture before computing differences. Return the utility, CLI examples, supported format and dependency information, tests and achieved L0–L5 evidence. Leave unsupported vendor variants explicit.
