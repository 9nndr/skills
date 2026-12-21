#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
python3 -B scripts/toolkit.py check
python3 -B -m unittest discover -s tests -v
python3 -B examples/request_generation.py
