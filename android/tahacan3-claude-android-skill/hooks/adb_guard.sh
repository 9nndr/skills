#!/bin/sh
# Runs adb_guard.py with the first Python 3 that works. Without Python the guard is skipped (exit 0, no decision).
here="$(cd "$(dirname "$0")" && pwd)"
for py in python3 python py; do
  if command -v "$py" >/dev/null 2>&1 && "$py" -c 'import sys; sys.exit(sys.version_info[0] != 3)' >/dev/null 2>&1; then
    exec "$py" "$here/adb_guard.py"
  fi
done
exit 0
