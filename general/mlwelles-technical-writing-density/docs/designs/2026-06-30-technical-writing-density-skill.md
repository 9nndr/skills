# Design note: packaging technical-writing-density as an openskills skill

Status: implemented — 2026-06-30
Author: Michael Welles

> Scope note: most of this work (file layout, README wording, license text) is
> cheap to change and is not documented here. This note records the one decision
> that is expensive to reverse: how to handle the companion-skill dependency.

## Context

`technical-writing-density` began as a hand-placed local skill — a single
`SKILL.md` under `~/.config/agent/skills/`, with no install metadata. It refines
one rule from a separate, general writing skill, `writing-clearly-and-concisely`,
and is meant to load alongside it on technical documentation.

The goal: publish `technical-writing-density` as a public, MIT-licensed,
openskills-installable skill under the `mlwelles` GitHub account, and make the
two skills easy to install together.

## Goals

- A reader can install `technical-writing-density` with one documented command.
- A reader ends up with both skills, because this skill is inert without its
  companion.
- The companion always resolves to its maintained upstream version.

## Non-goals

- Modifying or re-authoring the companion skill.
- Changing the skill's content. This is a packaging task; the guidance ships
  verbatim from the tested local version.

## Decision

Publish `technical-writing-density` as a **standalone** repository that
**references** the companion rather than bundling it.

Distribution mechanics, fixed by how openskills 1.5.0 works:

- openskills has **no dependency mechanism** — no manifest field, no transitive
  install. Its `.openskills.json` records only `source`, `sourceType`,
  `repoUrl`, `subpath`, and `installedAt`.
- openskills **does** accept an `owner/repo/subpath` source, which installs
  exactly one skill from a multi-skill repo (`cli.js`, `installSpecificSkill`).

So the companion is installed by an explicit second command,
`openskills install <scope> softaworks/agent-toolkit/skills/writing-clearly-and-concisely`,
pinned to its upstream subpath. The README documents this two-step install and a
manual (no-openskills) path; an optional `install.sh` chains the two commands for
convenience.

## Alternatives considered

- **Bundle a copy of the companion in this repo.** One `openskills install`
  would then fetch both skills. Rejected: the companion is third-party work
  (`softaworks/agent-toolkit`) carrying its own bundled source texts and license.
  Copying it would redistribute another project's content under this
  repository's name and drift out of sync with upstream as they update it.
- **Contribute this skill into `softaworks/agent-toolkit`.** Installing that one
  repo would then yield both skills. Rejected: the requirement is to publish
  under the `mlwelles` account.
- **Wait for openskills to add dependencies.** Rejected: no such feature exists
  in 1.5.0, and the install is smooth enough with a documented second command.

## Consequences

- Installation is two commands (or one optional script), not one. The README
  states this plainly.
- The companion stays current with its upstream automatically; this repo never
  has to track upstream changes.
- If openskills later adds a dependency field, this skill can declare the
  companion and drop the second documented command.
