---
parent-skill: bitrix
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/audit/bitrix/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Audit — Bitrix Smells

## Cross-link remediation to implementation skills

In each finding's `remediation`, point to the implementation skill that performs the fix — the
kernel-main-module skill for D7 migration and agents, the cache-layers skill for managed cache
and tags — so the reader knows exactly how to act.

**Why:** The audit finds and prioritises; linking to the how-to skill closes the loop from diagnosis to fix.

## Sample real files before claiming a smell

Open and read the actual component.php, agent registrations, and cache calls — do not infer
smells from directory layout or component names. Bitrix projects routinely defy conventions,
so confirm each smell against the real source before writing the finding.

**Why:** Unread assumptions about a Bitrix project produce false positives that waste review time.
