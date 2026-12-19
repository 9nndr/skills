# RN2KMP Agent Skills

Agent Skills for migrating React Native apps to Kotlin Multiplatform and building Compose Multiplatform interfaces.

## Install

From the project you want to work on, install for Claude Code and Codex with the [Skills CLI](https://github.com/vercel-labs/skills):

```sh
npx skills add rn2kmp/skills
```

In Claude Code, use `/react-native-to-kmp`. In Codex, invoke `$react-native-to-kmp`. Try a request like:

> Use react-native-to-kmp to migrate the order detail screen to Compose. Keep the existing route and show how we can switch back during rollout.

## Catalog

| Skill | When to use it |
| --- | --- |
| [react-native-to-kmp](skills/react-native-to-kmp/SKILL.md) | Move an existing screen to Compose while keeping the route and back stack in React Native. |
| [compose-multiplatform-ui](skills/compose-multiplatform-ui/SKILL.md) | Build, port, or review Compose UI in a standalone app or during a React Native migration. |

## Repository structure

```text
skills/<name>/SKILL.md      # portable entry point
skills/<name>/references/  # topic-specific instructions loaded on demand
evals/                    # scenarios for testing the skills
```

Use the [Agent Skills specification](https://agentskills.io/specification). Each skill lives in its own folder and the `name` in its YAML frontmatter matches the folder name. Keep the workflow in `SKILL.md` and link to local references for details the agent only needs in certain cases. Put reusable scripts or assets inside the skill that uses them.

A stack decision for a new mobile app and scaffolding a new KMP app are candidates for separate skills once each has its own workflow and evaluation scenarios. Claude Code and Codex marketplace manifests can point to the same `skills/` catalog if native plugin distribution is added.

## Development

```sh
npx skills add . --list
```

Use the [migration evaluation scenarios](evals/react-native-to-kmp.md) on a clean checkout before claiming a skill works end to end. Record the agent and model, repository revision, commands run and results by platform.

[RN2KMP documentation](https://rn2kmp.dev/) · [Pokédex migration example](https://github.com/rn2kmp/demo-pokedex)
