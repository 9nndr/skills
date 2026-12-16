#!/bin/sh
# Markdown + structural lint via the validator (warnings + errors).
set -e
node packages/cli/bin/php-skills.mjs validate --all
