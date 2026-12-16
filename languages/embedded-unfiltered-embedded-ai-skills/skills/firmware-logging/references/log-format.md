# Firmware log format

The bundled `scripts/firmware-log.py` streams regular text files with one event per line. Use decimal uptime in milliseconds, an uppercase level from TRACE through FATAL, and a component tag made of letters, digits, periods, underscores or dashes. Trailing message text is optional. For example, a normalized event can be `485 ERROR storage sync_failed`. Preserve original capture provenance when converting.

The summary counts valid and malformed rows, tallies levels, and counts clock regressions globally. Use `--component storage` for matched levels, `--limit 12` to cap evidence, and `--verbose` for warning and selected clock-regression evidence. Evidence includes source line numbers and omits message contents. An uptime decrease can indicate wrap, reset or log reorder. Parse errors, clock resets and lossy extraction need review of the affected span and original instrumentation.
