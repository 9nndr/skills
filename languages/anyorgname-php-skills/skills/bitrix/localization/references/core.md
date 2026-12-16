---
parent-skill: localization
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/localization/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Bitrix Localization

## Prefix message codes to avoid collisions

Give message codes a stable, prefixed, uppercase name tied to the module or
component (e.g. `VENDOR_CATALOG_LIST_EMPTY`) instead of generic codes like
`TITLE` or `ERROR`.

**Why:** Generic codes collide across files and languages, so an unrelated phrase can
silently override yours when message sets merge.

## Mirror the source path under lang/<code>

Place each message file at a path that mirrors the calling file under
`lang/<lang-code>/` (e.g. messages for `.../component.php` live in
`.../lang/ru/component.php`), so `Loc::loadMessages(__FILE__)` resolves them.

**Why:** Bitrix resolves messages by rewriting the caller's path into the lang directory;
a mismatched path means getMessage returns the raw code.

## Load module messages explicitly where the include is implicit

In module code call `Loc::loadMessages(__FILE__)` once per file (or the legacy
`IncludeModuleLangFile(__FILE__)`) before reading messages, rather than assuming
another file already loaded them.

**Why:** Messages are scoped per file; without an explicit load the codes resolve to
themselves when the file is entered directly (AJAX, agent, CLI).
