#!/bin/sh
# Full knowledge-core gate (mirrors CI). Run from repo root.
set -e
CLI="node packages/cli/bin/php-skills.mjs"
$CLI atoms validate --all
$CLI graph merge
$CLI graph validate
$CLI graph export
$CLI compile --all
$CLI score --all
$CLI compile --all
$CLI validate --all
$CLI eval --all
$CLI golden status
