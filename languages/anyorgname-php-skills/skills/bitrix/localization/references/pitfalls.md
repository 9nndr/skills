---
parent-skill: localization
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/localization/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Bitrix Localization

## Lang file encoding not matching the site

Saving a lang file in an encoding that differs from the site's charset (UTF-8 vs
windows-1251) renders Cyrillic and other non-ASCII text as mojibake.

**Why:** Bitrix reads the lang file bytes as-is; a charset mismatch corrupts every non-ASCII glyph.

**Fix:** Save every lang file in the site's charset (UTF-8 on modern installs) and keep
all languages consistent with the core encoding.

## Adding a code to one language only

Adding a message code to `lang/ru` but not `lang/en` (or vice versa) makes the
code render literally for every visitor on the missing language.

**Why:** There is no fallback translation; a code absent for the active language echoes itself.

**Fix:** Add each new code to every supported language directory at the same time, even if
the initial value is a placeholder pending translation.

## Calling getMessage without loading the file's messages

Calling `Loc::getMessage('CODE')` without a prior `Loc::loadMessages(__FILE__)`
(in entry points like AJAX handlers, agents, or CLI) returns the raw code string
instead of the translation.

**Why:** Messages are loaded per file; an unloaded file has no messages and getMessage echoes the code.

**Fix:** Call `Loc::loadMessages(__FILE__)` once near the top of every file that reads
messages, especially standalone entry points.

## Lang file path not mirroring the source file

Putting the lang file at a path that does not mirror the calling file (wrong
directory or wrong filename under `lang/<code>/`) makes Bitrix fail to find the
messages, so codes render literally.

**Why:** Message resolution rewrites the caller's path into the lang directory; a mismatch resolves to nothing.

**Fix:** Place the lang file at the exact mirrored path (same subdirectories and filename)
under each `lang/<lang-code>/`, matching the file that calls getMessage.
