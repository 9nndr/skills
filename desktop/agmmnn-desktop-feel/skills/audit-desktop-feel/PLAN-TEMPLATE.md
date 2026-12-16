# NN — <Plan title>

**Severity:** High | Medium | Low (say why if it differs from the rule's default)
**Rules:** DN-01, DN-02
**Skill to load:** desktop-native
**Estimated size:** S | M | L (by the work, see AUDIT.md: an async quit gate is L even in three files)
**Depends on:** none | NN (and why)

## Why

Two or three sentences: what the user sees today and why it gives the app away.

## Findings

| Rule | Location | Today |
| --- | --- | --- |
| DN-01 | `src/components/ui/button.tsx:14` | `cursor-pointer` in base variant |

## Changes

1. `src/components/ui/button.tsx` — remove `cursor-pointer` from the base class string.
2. `src/index.css` — add the DN-01 rule from the desktop-native skill.

## Out of scope

What this plan must not touch (other plans cover it).

## Verify

- [ ] From code: no `cursor-pointer` outside external links (`rg cursor-pointer src`).
- [ ] macOS: hover toolbar buttons, cursor stays an arrow.
- [ ] Windows: same.

## Done when

All boxes are checked, or the unverified ones are listed with the OS they need.
