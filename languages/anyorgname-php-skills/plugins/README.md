# Plugins

Optional skill packs that plug into the same compiler, graph, and validators as
core — **without forking** (§31). First-party plugins live here; external plugins
ship as `@scope/name` npm packages or git URLs with the identical contract.

## First-party plugins

| Directory | npm name | Pack(s) |
|-----------|----------|---------|
| `phpstan/` | `@php-skills/plugin-phpstan` | `phpstan` |

## Commands

```bash
php-skills plugin list                       # enabled/first-party plugins
php-skills plugin validate plugins/phpstan   # E028–E032 + manifest schema
php-skills plugin compile plugins/phpstan    # compile plugin packs into skills/
php-skills plugin init @acme/internal-skills # scaffold a new plugin tree
```

## Model

A plugin declares the skill **packs** it owns in `plugin.yaml`. First-party
monorepo plugins keep their atoms in the shared `knowledge/atoms/{pack}/` tree
(same pipeline, deterministic compile). External plugins carry their own
`knowledge/atoms/` and `graph/fragments/` and declare `requires.core`; they call
the published `@php-skills/cli` rather than vendoring the compiler.

A plugin MUST NOT redeclare a pack owned by another plugin (**E028**) or claim the
core package namespace (**E032**), and its `requires.atomVersion` must be
supported by the installed core (**E030**).
