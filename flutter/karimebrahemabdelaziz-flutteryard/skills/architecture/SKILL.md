---
name: architecture
description: Design or review the layering and module boundaries of a Flutter app — feature slices, data/domain/presentation separation, dependency direction, and package splits. Use when structuring a new app, adding a feature that crosses boundaries, reviewing whether the architecture still holds, or when imports have become tangled.
allowed-tools: Bash, Read, Grep, Glob, Edit, Write
---

# architecture — boundaries that a script can check

An architecture rule nobody can verify is a preference. This skill's job is to state the project's
boundaries and then make them **mechanically enforceable**, so they survive contact with a deadline.

## When this applies

- Structuring a new app or a new feature.
- A change that crosses layer or feature boundaries.
- "Is our architecture still holding?" / imports have gone tangled.
- Considering a package/melos split.

## Read the profile first

`structure`, `state`, `di`, `melos`. **Do not propose migrating a working architecture.** A
feature-first Bloc app is not improved by being told it should be Riverpod. If `structure: mixed`,
that's a real finding — surface it, propose a direction, let the user choose.

## Default: feature-first with a thin shared core

```
lib/
├── core/                    # cross-cutting: errors, network, storage, extensions
├── design_system/           # tokens, themes, catalogued components   ← Widgetbook lives here
├── features/
│   └── checkout/
│       ├── data/            # DTOs, remote/local sources, repository impls
│       ├── domain/          # entities, repository interfaces, use-cases
│       └── presentation/    # widgets, screens, controllers/blocs
└── app/                     # routing, DI wiring, root widget, flavors
```

**Dependency direction, the one rule everything else serves:**

```
presentation ──▶ domain ◀── data
                   ▲
     (domain depends on nothing)
```

- `domain` imports no Flutter, no Dio, no Isar. Pure Dart. That's what makes it testable in
  milliseconds and what stops a UI change breaking business rules.
- `data` implements interfaces that `domain` declares.
- **Features do not import each other's internals.** Cross-feature needs go through `core`, through a
  shared domain interface, or through an explicit public barrel — never `../../other_feature/data/`.

Layer-first is a legitimate alternative for small apps. It stops scaling at roughly 5–6 features,
when every change touches four top-level folders. Say that once; don't relitigate it.

## Verification gate

Gate 0, plus the layering check:

```bash
dart run ${CLAUDE_PLUGIN_ROOT}/skills/architecture/scripts/check_layers.dart lib
```

It fails on:
- `domain/` importing `package:flutter/*` or any data-layer package,
- `domain/` or `data/` importing `presentation/`,
- one feature importing another feature's `data/` or `presentation/` internals,
- relative imports that escape the package (`../../`).

Wire it into CI. A boundary checked only during review is a boundary that erodes.

## When to split into packages

Split when there is a **real** reason, not for tidiness — every package adds a pubspec, a version, and
a build step:

- The design system is consumed by more than one app → split it. Also gives Widgetbook a clean home.
- A feature is genuinely optional per flavor.
- Build times are dominated by one large module.
- A team boundary needs an API boundary.

Under melos, record it in the profile and remember tests/analysis run per package.

## Report

```
Structure: feature-first, 7 features, core + design_system shared
Layering:  PASS  check_layers.dart — 0 violations across 312 files

⚠ features/checkout/presentation imports features/cart/data/cart_dto.dart
   → move the shared shape into a domain entity, or expose it via cart's barrel.
⚠ domain/order.dart imports package:flutter/material.dart (for Color)
   → domain must stay pure; move the colour mapping to presentation.
```
