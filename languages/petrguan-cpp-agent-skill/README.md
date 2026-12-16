# C++ Expert Skill
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://github.com/PetrGuan/Cpp-Agent-Skill/blob/main/LICENSE)
[![GitHub Release](https://img.shields.io/github/v/release/PetrGuan/Cpp-Agent-Skill)](https://github.com/PetrGuan/Cpp-Agent-Skill/releases)
[![GitHub Stars](https://img.shields.io/github/stars/PetrGuan/Cpp-Agent-Skill?style=flat)](https://github.com/PetrGuan/Cpp-Agent-Skill/stargazers)

Expert guidance for any AI coding tool that supports the [Agent Skills open format](https://agentskills.io/home) — modern C++ best practices for memory management, concurrency, performance, error handling, API design, and code quality.

This repository distills practical C++ best practices (C++17/20) into actionable, concise references for agents and code review workflows.

## Who this is for
- Teams writing modern C++ who want correct, safe defaults
- Developers reviewing or refactoring C++ code for ownership, concurrency, and performance
- Anyone building high-performance C++ systems who wants consistent guidance from AI tools

## How to Use This Skill

### Option A: Using skills.sh
Install this skill with a single command:

```bash
npx skills add https://github.com/PetrGuan/Cpp-Agent-Skill --skill cpp-expert-skill
```

Then use the skill in your AI agent, for example:
> Use the cpp expert skill and review the current C++ code for memory safety and performance improvements

### Option B: Claude Code Plugin

#### Personal Usage
To install this Skill for your personal use in Claude Code:

1. Add the marketplace:

```bash
/plugin marketplace add PetrGuan/Cpp-Agent-Skill
```

2. Install the Skill:

```bash
/plugin install cpp-expert@cpp-expert-skill
```

### Option C: Cursor plugin (coming soon)
This repository is now packaged for Cursor plugin submission, but the marketplace listing is not live yet.

Once approved, you'll be able to install it from the Cursor Marketplace.

#### Project Configuration
To automatically provide this Skill to everyone working in a repository, configure the repository's `.claude/settings.json`:

```json
{
  "enabledPlugins": {
    "cpp-expert@cpp-expert-skill": true
  },
  "extraKnownMarketplaces": {
    "cpp-expert-skill": {
      "source": {
        "source": "github",
        "repo": "PetrGuan/Cpp-Agent-Skill"
      }
    }
  }
}
```

When team members open the project, Claude Code will prompt them to install the Skill.

### Option D: Codex / OpenAI-compatible tools
This repository includes an `agents/openai.yaml` manifest. Copy or symlink the `cpp-expert-skill/` folder into your Codex skills directory:

```bash
cp -R cpp-expert-skill/ "$CODEX_HOME/skills/cpp-expert-skill"
```

See [Codex skills documentation](https://developers.openai.com/codex/skills/) for details on where to save skills.

### Option E: Manual install
1) **Clone** this repository.
2) **Install or symlink** the `cpp-expert-skill/` folder following your tool's official skills installation docs (see links below).
3) **Use your AI tool** as usual and ask it to use the "cpp-expert" skill for C++ tasks.

#### Where to Save Skills
Follow your tool's official documentation, here are a few popular ones:
- **Codex:** [Where to save skills](https://developers.openai.com/codex/skills/#where-to-save-skills)
- **Claude:** [Using Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview#using-skills)
- **Cursor:** [Plugins documentation](https://cursor.com/docs/plugins) or [Enabling Skills](https://cursor.com/docs/context/skills#enabling-skills)

**How to verify**:

Your agent should reference the workflow/checklists in `cpp-expert-skill/SKILL.md` and jump into the relevant reference file for your task.

## What's Inside

This skill covers the full surface of modern C++ development -- from memory management and concurrency to API design and code quality -- without bloating your agent's task context. Reference files load on demand, so your agent gets deep guidance only for the topic at hand.

- **Memory management** -- RAII, ownership semantics, smart pointer selection, move semantics
- **Concurrency** -- threading primitives, synchronization, async lambda capture rules, task queues
- **Performance** -- data-oriented design, cache awareness, allocation discipline, container selection
- **Error handling** -- crash assertions, exceptions, flat error paths, `[[nodiscard]]`
- **API design** -- strong types, minimal surface area, const correctness, predictable lifecycle
- **Design patterns** -- Command, Observer/Reactor, Factory, modern C++ idioms (C++17/20)
- **Testing** -- Arrange-Act-Assert, test data builders, mock conventions, feature flag overrides
- **Style** -- naming conventions, header organization, interface patterns
- **Simplicity** -- "good taste", readability, early returns, minimal state, delete dead code

Non-opinionated: focuses on correctness, safety, and performance, not project structure or build systems.

## Skill Structure
<!-- BEGIN REFERENCE STRUCTURE -->
```text
cpp-expert-skill/
  SKILL.md
  references/
    api-design.md - Clean interfaces, minimal surface area, and type safety
    concurrency.md - Threading, synchronization, async patterns, and lambda capture rules
    error-handling.md - Assertions, exceptions, defensive coding, and return value patterns
    memory.md - RAII, ownership semantics, and smart pointer patterns
    patterns.md - Design patterns and modern C++ idioms (C++17/20)
    performance.md - Data-oriented design, cache awareness, and allocation discipline
    simplicity.md - Code quality principles, readability, and "good taste"
    style.md - Naming conventions, formatting rules, and code organization
    testing.md - Unit testing patterns, mock conventions, and test data builders
```
<!-- END REFERENCE STRUCTURE -->

## Contributing

Contributions are welcome! This repository follows the [Agent Skills open format](https://agentskills.io/home), which has specific structural requirements.

Please read [CONTRIBUTING.md](CONTRIBUTING.md) for:
- How to contribute improvements to `SKILL.md` and the reference files
- Format requirements and quality standards
- Pull request process

## About the author

Created by [Peter Guan](https://github.com/PetrGuan). This skill distills practical C++ knowledge into actionable guidance for AI assistants, covering modern C++ best practices from memory safety to performance-sensitive design.

## License

This skill is open-source and available under the MIT License. See [LICENSE](LICENSE) for details.
