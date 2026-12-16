---
name: design-system
description: Sync the project's live design tokens into .flutteryard/design-system.md — a Figma-variable-to-Dart-accessor map the agent uses instead of hardcoding colors, spacing, radii, or text styles. Use before building any widget from a design, when tokens are stale (>14 days), when the designer changed variables, or when asked "what colour/spacing should I use". Also use to audit a codebase for hardcoded design values.
allowed-tools: Bash, Read, Grep, Glob, Write, Edit
---

# design-system — know the current token values, not remembered ones

An agent that remembers a design system is an agent that ships last month's brand colour.

This skill maintains **`.flutteryard/design-system.md`**: a mapping from every design token to the
exact Dart expression that resolves it. `figma-to-widget` and `widget-craft` write code against that
map, which is what makes "no hardcoded values" enforceable rather than aspirational.

**Values live in Figma. The API lives in Dart. This file is the join.**

## When this applies

- Before building anything from a design (`figma-to-widget` calls this first).
- `design_system.synced` in the profile is >14 days old — the SessionStart hook will warn.
- The designer says variables changed.
- Auditing for hardcoded design values.

**Not** when the project has no design system (`design_system.source: none`). Then the honest advice
is to build one first — say that, don't fabricate a token map.

## Process

### 1. Read the profile

`design_system.tokens_path`, `design_system.figma_file`, `widgetbook.version`. If `tokens_path` is
empty, run `flutteryard:onboard` first.

### 2. Pull values from Figma (source of truth)

With the Figma MCP connected:

| Tool | Use |
|---|---|
| `get_variable_defs` | **The main one.** Colours, spacing, typography, radii for the selection or node. |
| `search_design_system` | (remote) Find components/variables/styles across the org's libraries. |
| `get_libraries` | (remote) Which libraries this file subscribes to. |
| `create_design_system_rules` | Generates a rules file for code generation — a good starting scaffold. |
| `get_code_connect_map` | Existing Figma-node → code-component mappings. Read before inventing names. |

If the Figma MCP is **not** connected, say so and fall back to the Dart side alone — but mark the
file `source: code-only` and do not claim the values are current. Ask the user to connect Figma
(`https://developers.figma.com/docs/figma-mcp-server/`) if design fidelity matters for the task.

### 3. Read the Dart side (the API the code must call)

```bash
grep -rn "extends ThemeExtension" lib/ | head -30
grep -rn "class .*Tokens\|class .*Colors\|class .*Spacing" lib/theme lib/design_system 2>/dev/null
```

Capture the **exact accessor expression** an engineer would type — `context.colors.brandPrimary`,
`Theme.of(context).extension<AppColors>()!.surface`, `AppSpacing.md`, `context.textStyles.titleLg`.
Read the extension's `copyWith`/`lerp` and its registration in `ThemeData.extensions` to be sure the
accessor actually resolves at runtime. An accessor that isn't wired into `ThemeData` is a null crash,
not a token.

### 4. Reconcile — this is where the value is

Compare Figma variables against Dart tokens and classify every mismatch:

| Finding | Meaning | Action |
|---|---|---|
| In Figma, not in Dart | Designer added a token | Report it; offer to add the Dart token |
| In Dart, not in Figma | Dead or ad-hoc token | Report it; likely deletion candidate |
| Both, **different values** | **Drift — the bug that matters** | Report loudly with both values; the code is stale until proven otherwise |
| Both, same value | Healthy | Record the mapping |

Never silently "fix" drift. Show the user both values and let them say which is authoritative —
sometimes the code is right and Figma wasn't updated.

### 5. Write `.flutteryard/design-system.md`

```markdown
# Design System — synced 2026-08-14 from Figma `AbC123` / lib/theme

## Colour
| Token (Figma)      | Value     | Dart accessor                    |
|--------------------|-----------|----------------------------------|
| color/brand/primary| #2F6BFF   | `context.colors.brandPrimary`    |
| color/surface/1    | #FFFFFF   | `context.colors.surface1`        |
| color/state/error  | #DC2626   | `Theme.of(context).colorScheme.error` |

## Spacing        (4pt scale)
| space/xs 4 | `AppSpacing.xs` | ... |

## Typography
| type/title/lg | Inter 20/28 w600 | `context.textStyles.titleLg` |

## Radius / Elevation / Motion
...

## Drift
⚠ color/brand/primary — Figma #2F6BFF, Dart #2F6AFF. Unresolved; ask before using.

## Rules for generated code
- Never write a literal Color, EdgeInsets number, BorderRadius number, or TextStyle size.
- Anything not in this table does not exist. Ask — do not invent a token name.
- Semantic over raw: `colors.surfaceDisabled`, not `colors.grey300`.
```

Then set `design_system.synced` and `design_system.source` in the profile. **Only those fields.**

### 6. Audit for hardcoded values (when asked, or when drift is high)

```bash
grep -rnE "Color\(0x|Colors\.[a-z]" lib/ --include=*.dart | grep -v /theme/ | head -40
grep -rnE "EdgeInsets\.(all|symmetric|only)\([^)]*[0-9]" lib/ --include=*.dart | head -40
grep -rnE "fontSize: *[0-9]|BorderRadius\.circular\([0-9]" lib/ --include=*.dart | head -40
```

Report as a ranked list with `file:line`. Exclude the token definitions themselves — that's the one
place literals belong.

The durable fix is a `custom_lint` rule, not vigilance. Offer to write one; see
`${CLAUDE_PLUGIN_ROOT}/shared/analysis_options.flutteryard.yaml`.

## Verification gate

Gate 0, plus:

- Every Dart accessor in the file **resolves** — spot-check by compiling a scratch widget that reads
  a sample of them, or by `dart analyze` on a file that references them. A token map full of
  accessors that don't exist is worse than no map.
- Every drift entry is either resolved or explicitly listed as unresolved. No quiet averaging.
