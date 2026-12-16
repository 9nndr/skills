# Compose Circuit Skills

An agent skill for building, reviewing, refactoring, debugging, and testing Kotlin Android, Jetpack Compose, Compose Multiplatform, Kotlin Multiplatform app, and Slack Circuit features. It follows the open [agent skills](https://agentskills.io/specification) format, so it works in Claude Code, Codex, and any other agent that loads `SKILL.md` bundles.

## What It Covers

- Android app architecture, Jetpack Compose UI, Compose Multiplatform UI, and Kotlin Multiplatform app boundaries.
- Slack Circuit screens, presenters, UI state, UI events, factories, navigation, overlays, retained state, and SubCircuit.
- Compose UI architecture, performance, stability, previews, and accessibility.
- Repository, networking, coroutine, lifecycle, resilience, and security patterns.
- Android-only and Kotlin Multiplatform boundaries.
- Presenter, UI, navigation, networking, coroutine, accessibility, and review-focused testing.

## Install For AI Agents

This repository is the skill folder. Install it so the final path contains `SKILL.md` directly:

```text
compose-circuit-skills/
├── SKILL.md
├── agents/
└── references/
```

Avoid this shape because most skill loaders will not find the skill automatically:

```text
skills/
└── compose-circuit-skills/
    └── compose-circuit-skills/
        └── SKILL.md
```

Pick your agent below. Claude Code and Gemini CLI install with a single command; Codex and Copilot CLI both read the shared `~/.agents/skills/` directory, so one clone there covers both.

| Agent | Install | Skills directory |
| --- | --- | --- |
| Claude Code | `claude plugin marketplace add` | `~/.claude/skills/` |
| Codex | clone | `~/.agents/skills/` · `$CODEX_HOME/skills` |
| GitHub Copilot CLI | clone or `copilot skill add` | `~/.agents/skills/` · `~/.copilot/skills/` |
| Gemini CLI | `gemini skills install` | `~/.gemini/skills/` · `~/.agents/skills/` |
| Antigravity | clone | `~/.gemini/antigravity/skills/` |

<details>
<summary><b>Claude Code</b> — one command, no cloning</summary>

<br>

This repository doubles as a Claude Code plugin marketplace:

```bash
claude plugin marketplace add naufalprakoso/Compose-Circuit-Skills
```

```bash
claude plugin install compose-circuit-skills@compose-circuit-skills
```

The same two steps work inside a session as `/plugin marketplace add naufalprakoso/Compose-Circuit-Skills` and `/plugin install`. Claude Code invokes the skill automatically when a task matches its description; you can also request it by name.

**Update**

```bash
claude plugin marketplace update compose-circuit-skills
```

**Verify and validate**

```bash
claude plugin details compose-circuit-skills
```

Expect `Skills (1)  compose-circuit-skills` in the component inventory.

To validate a local clone or fork before installing it:

```bash
claude plugin validate --strict /path/to/compose-circuit-skills
```

Prefer a manual install instead? Clone into `~/.claude/skills/compose-circuit-skills` and skip the plugin entirely.

</details>

<details>
<summary><b>Codex</b> — CLI, Agents Desktop</summary>

<br>

**Install**

```bash
mkdir -p "$HOME/.agents/skills"
git clone https://github.com/naufalprakoso/Compose-Circuit-Skills.git \
  "$HOME/.agents/skills/compose-circuit-skills"
```

If your setup uses `$CODEX_HOME/skills` instead, install there:

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills"
git clone https://github.com/naufalprakoso/Compose-Circuit-Skills.git \
  "${CODEX_HOME:-$HOME/.codex}/skills/compose-circuit-skills"
```

Restart the app or start a new session, then invoke:

```text
$compose-circuit-skills
```

**Update**

```bash
git -C "$HOME/.agents/skills/compose-circuit-skills" pull
```

**Verify and validate**

```bash
test -f "$HOME/.agents/skills/compose-circuit-skills/SKILL.md" && echo installed
```

If you have the Codex skill validator locally:

```bash
python3 /path/to/skill-creator/scripts/quick_validate.py \
  "$HOME/.agents/skills/compose-circuit-skills"
```

</details>

<details>
<summary><b>GitHub Copilot CLI</b></summary>

<br>

Copilot CLI discovers personal skills from `~/.copilot/skills/` and `~/.agents/skills/`, so cloning into the shared directory is enough:

**Install**

```bash
mkdir -p "$HOME/.agents/skills"
git clone https://github.com/naufalprakoso/Compose-Circuit-Skills.git \
  "$HOME/.agents/skills/compose-circuit-skills"
```

Or clone anywhere and register that directory:

```bash
copilot skill add /path/to/compose-circuit-skills
```

> Do not use `copilot skill add <url>`. That form creates a skill from a single `SKILL.md` fetched over HTTPS, which drops the `references/` folder this skill depends on. Clone the repository instead.

**Update**

```bash
git -C "$HOME/.agents/skills/compose-circuit-skills" pull
```

**Verify and validate**

```bash
copilot skill list | grep compose-circuit-skills
```

</details>

<details>
<summary><b>Gemini CLI</b></summary>

<br>

Gemini CLI installs skills straight from a Git URL:

**Install**

```bash
gemini skills install https://github.com/naufalprakoso/Compose-Circuit-Skills.git
```

Add `--scope workspace` to install into the current project instead of your user scope. If your network blocks Gemini's clone step, install manually into `~/.gemini/skills/` instead:

```bash
mkdir -p "$HOME/.gemini/skills"
git clone https://github.com/naufalprakoso/Compose-Circuit-Skills.git \
  "$HOME/.gemini/skills/compose-circuit-skills"
```

Gemini also reads `~/.agents/skills/`, which takes precedence over `~/.gemini/skills/` when the skill exists in both.

**Update**

```bash
gemini skills uninstall compose-circuit-skills
gemini skills install https://github.com/naufalprakoso/Compose-Circuit-Skills.git
```

For a manual install, `git -C "$HOME/.gemini/skills/compose-circuit-skills" pull`.

**Verify and validate**

```bash
gemini skills list | grep compose-circuit-skills
```

Expect `[Enabled]`. A `Skill conflict detected` line means the skill exists in both `~/.agents/skills/` and `~/.gemini/skills/`; remove one copy.

</details>

<details>
<summary><b>Antigravity</b></summary>

<br>

Antigravity loads skills from `~/.gemini/antigravity/skills`.

**Install**

```bash
mkdir -p "$HOME/.gemini/antigravity/skills"
git clone https://github.com/naufalprakoso/Compose-Circuit-Skills.git \
  "$HOME/.gemini/antigravity/skills/compose-circuit-skills"
```

**Update**

```bash
git -C "$HOME/.gemini/antigravity/skills/compose-circuit-skills" pull
```

**Verify and validate**

```bash
test -f "$HOME/.gemini/antigravity/skills/compose-circuit-skills/SKILL.md" && echo installed
```

Then start a new session and prompt for a Compose or Circuit task; the skill should activate automatically.

</details>

<details>
<summary><b>Other AI coding agents</b> — portable instruction bundle</summary>

<br>

Automatic discovery depends on whether the agent supports `SKILL.md` bundles. If yours has its own skills directory, clone into it using the same layout as above. For agents that do not auto-load skills, use the repository as a portable instruction bundle:

1. Point the agent to `SKILL.md`.
2. Tell it to read only the relevant files under `references/`.
3. Use this starter prompt:

```text
Use the Compose Circuit Skills instructions in SKILL.md.
First inspect this repository's Gradle files, Circuit version, Compose version,
module conventions, and existing Screen/Presenter/Ui patterns. Load only the
reference files relevant to the task before implementing or reviewing.
```

**Verify and validate**

```bash
test -f /path/to/compose-circuit-skills/SKILL.md && echo installed
```

The skill is plain Markdown with `name` and `description` frontmatter, so any agent that can read files can use it even without skill support. Ask the agent to name which reference files it loaded — that confirms it resolved `references/` and did not only read `SKILL.md`.

</details>

## Usage

Invoke explicitly:

```text
$compose-circuit-skills Implement a new ProductDetails Circuit screen.

$compose-circuit-skills Review this presenter for state, coroutine, and navigation problems.

$compose-circuit-skills Refactor this Compose ViewModel feature into Slack Circuit.
```

The skill can also be invoked implicitly for Kotlin Android, Compose, Compose Multiplatform, KMP app, or Slack Circuit work involving UI, presenters, navigation, retained state, accessibility, networking, coroutines, tests, or migration to Circuit. It is not intended for generic Kotlin backend, server-side Kotlin, CLI tools, or non-app library work unless Android, Compose, KMP, or Circuit guidance is requested.

## Structure

```text
.
├── SKILL.md                     # Entry point: routing, workflow, output rules
├── LICENSE
├── .claude-plugin/
│   └── marketplace.json         # Claude Code plugin manifest
├── agents/
│   └── openai.yaml
└── references/                  # Loaded on demand — see table below
```

## References

`SKILL.md` loads only the references a task needs, never all of them. Each file stands alone, so you can also link or read one directly.

| Reference | Covers |
| --- | --- |
| [architecture-state.md](references/architecture-state.md) | Circuit `Screen`, `Presenter`, `Ui`, `CircuitUiState`, `CircuitUiEvent`, and state ownership |
| [navigation-retention.md](references/navigation-retention.md) | Navigation, navigation results, overlays, retained state, SubCircuit |
| [compose-ui-performance.md](references/compose-ui-performance.md) | Compose UI structure, recomposition, stability, previews |
| [accessibility-quality.md](references/accessibility-quality.md) | Semantics, touch targets, contrast, and accessibility checks |
| [coroutines-lifecycle.md](references/coroutines-lifecycle.md) | Coroutines, `Flow`, scoping, cancellation, lifecycle-aware collection |
| [data-networking.md](references/data-networking.md) | Repositories, data sources, DTO boundaries, serialization |
| [network-resilience-security.md](references/network-resilience-security.md) | Retries, timeouts, error mapping, transport security |
| [codegen-di.md](references/codegen-di.md) | Circuit factories, codegen annotations, dependency injection wiring |
| [cross-platform.md](references/cross-platform.md) | Kotlin Multiplatform boundaries and `commonMain` vs platform source sets |
| [testing.md](references/testing.md) | Presenter, UI, navigation, coroutine, and accessibility tests |
| [clean-code-review.md](references/clean-code-review.md) | Review heuristics and evidence-anchored findings |
| [examples.md](references/examples.md) | End-to-end worked examples |
| [source-map.md](references/source-map.md) | Where to check official Circuit/Compose sources when an API is version-sensitive |

Which references load for which task is defined by the routing table in [SKILL.md](SKILL.md).

## License

Licensed under the [Apache License 2.0](LICENSE).
