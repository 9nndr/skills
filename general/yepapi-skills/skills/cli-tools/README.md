# CLI Tools Skill

> Build polished command-line tools — argument parsing, interactive prompts, spinners, colors, and npm-ready publishing

## Install

```bash
npx skills add YepAPI/skills --skill cli-tools
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to build production-quality CLI tools with Commander.js for argument parsing, Clack for beautiful interactive prompts, ora for spinners, chalk for colored output, and cosmiconfig for config file discovery. It covers proper exit codes, error handling to stderr, the shebang line, and `bin` field setup for npm publishing. No more CLIs that swallow errors, print walls of unformatted text, or can't be used in CI pipelines.

## Key Features

- **Commander.js arg parsing** — Sets up commands, options, and arguments with clear descriptions that automatically generate `--help` output users can actually read
- **Interactive prompts** — Uses `@clack/prompts` for beautiful text inputs, selects, confirms, and multi-selects with cancel handling and validation
- **Spinners and progress** — Shows `ora` spinners during long operations with status messages that update, then succeed or fail with clear icons
- **Config file discovery** — Uses `cosmiconfig` to automatically find config in `.toolrc`, `.toolrc.json`, `tool.config.js`, or a `package.json` key without the user specifying a path
- **CI-friendly design** — Every interactive prompt has a `--flag` alternative so the tool works in scripts and CI pipelines, with proper exit codes (`0` success, `1` error) for automation

## Use Cases

- You ask your AI to build a CLI and it scaffolds a Commander.js program with subcommands, typed options, shebang, and `bin` field in package.json ready to publish
- You prompt for a project initializer and it uses Clack prompts for interactive setup with cancel handling and an ora spinner during file creation
- You ask for a deployment script and it outputs errors to stderr with `process.exit(1)` and supports `--yes` to skip confirmations in CI
- You request a config-driven tool and it uses cosmiconfig to search for `.toolrc.json`, `tool.config.js`, and `package.json` keys automatically

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
