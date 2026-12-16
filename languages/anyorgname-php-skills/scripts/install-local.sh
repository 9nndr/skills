#!/bin/sh
# Install workspace dependencies and run a full build locally.
set -e
npm install --no-audit --no-fund
node packages/cli/bin/php-skills.mjs build
