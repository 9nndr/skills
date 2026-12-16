#!/usr/bin/env python3
"""Validate the source library before deployment."""
import sys

sys.dont_write_bytecode = True
from deploy import main


if __name__ == "__main__":
    sys.argv.insert(1, "validate")
    raise SystemExit(main())
