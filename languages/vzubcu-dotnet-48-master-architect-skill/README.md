<p align="center">
  <img src="docs/images/hero-banner.svg" alt=".NET Framework Master Architect — compatibility-first AI guidance for net48 and net481" width="100%">
</p>

<h1 align="center">.NET Framework Master Architect Skill</h1>

<p align="center">
  <strong>Keep your AI coding agent grounded in the .NET Framework you actually ship.</strong><br>
  Compatibility-first guidance for C# developers maintaining legacy Windows enterprise systems.
</p>

<p align="center">
  <a href="https://github.com/vzubcu/dotnet-48-master-architect-skill/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/vzubcu/dotnet-48-master-architect-skill/actions/workflows/ci.yml/badge.svg"></a>
  <a href="https://github.com/vzubcu/dotnet-48-master-architect-skill/releases"><img alt="Latest release" src="https://img.shields.io/github/v/release/vzubcu/dotnet-48-master-architect-skill?color=7656ce"></a>
  <a href="https://agentskills.io/specification"><img alt="Agent Skills specification" src="https://img.shields.io/badge/Agent%20Skills-specification-7555eb"></a>
  <a href="#install"><img alt="Install with npx skills" src="https://img.shields.io/badge/install-npx%20skills-2563eb"></a>
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-2a9d79"></a>
</p>

<p align="center">
  <a href="#install">Quick start</a> ·
  <a href="#what-it-does">Capabilities</a> ·
  <a href="#how-it-works">Workflow</a> ·
  <a href="#validation">Validation</a> ·
  <a href="#contributing">Contribute</a>
</p>

## Install

Run in the project directory with Node.js and npm installed. The [Skills CLI](https://github.com/vercel-labs/skills) discovers the skill and lets you choose your agents.

```bash
npx skills add vzubcu/dotnet-48-master-architect-skill
```

Global installation for Codex, for example:

```bash
npx skills add vzubcu/dotnet-48-master-architect-skill --skill dotnet-48-master-architect -g -a codex
```

| Tested CLI installation destinations | Agent selector |
|---|---|
| OpenAI Codex | `codex` |
| Claude Code | `claude-code` |
| Cursor | `cursor` |
| GitHub Copilot | `github-copilot` |
| Gemini CLI | `gemini-cli` |
| JetBrains Junie | `junie` |
| Cline | `cline` |

Use `-g` for global installation or omit it for the current project. Review the skill source and CLI confirmation before installing. No separate npm package is required. The skill does not install .NET Framework, Python, or NuGet dependencies.

**[Installation and updates guide](docs/skills-cli.md)** · **[Download a versioned ZIP](https://github.com/vzubcu/dotnet-48-master-architect-skill/releases)**

<details>
<summary>Manual / offline installation</summary>

Clone the repository (or download and verify the release archive). Copy the entire `.agents/skills/dotnet-48-master-architect` directory to the location documented by your agent. Do not copy only SKILL.md.

```powershell
git clone https://github.com/vzubcu/dotnet-48-master-architect-skill.git
cd dotnet-48-master-architect-skill
.\scripts\install.ps1 -SkillsDirectory 'C:\path\to\project\.agents\skills'
```

The PowerShell installer refuses to overwrite an existing installation without `-Force` and retains a backup when replacing it. See [distribution guide](docs/distribution.md) and [client setup](docs/multi-agent-setup.md).

</details>

## Why this skill exists

A suggestion that is valid in modern .NET can be incompatible with a .NET Framework application. An API, compiler feature, NuGet asset or hosting change can introduce subtle deployment failures even when the change appears reasonable.

This skill is designed to help agents distinguish those environments. It prioritizes preserving your existing target and architecture, understanding the real build/runtime constraints, and making changes backed by evidence.

| Common risk | The skill's approach |
|---|---|
| Unrequested upgrade to modern .NET | Keep the exact target; migration is opt-in |
| Newer C# syntax in a legacy project | Inspect language settings; respect the supported default |
| Incompatible API or NuGet package | Inspect references and resolved assets; verify against the real target |
| ASP.NET Core patterns in System.Web | Preserve classic hosting and request lifecycle |
| Unverified build or test claims | Report actual commands, results and missing evidence |

## What it does

<table>
<tr>
<td width="50%" valign="top">

**Compatibility-first architecture**

Inspect project format, targets, language version, native dependencies, runtime and deployment requirements before editing.

</td>
<td width="50%" valign="top">

**Read-only compatibility inventory**

Optional Python scanner for declared properties, package references, resolved NuGet assets and heuristic API findings.

</td>
</tr>
<tr>
<td valign="top">

**15 focused specialist references**

Load only the guidance relevant to the task. Delegate when supported, or use the same guidance in a single agent.

</td>
<td valign="top">

**Incremental legacy maintenance**

Prefer minimal changes, characterization tests, regression checks and explicit architecture trade-offs.

</td>
</tr>
<tr>
<td valign="top">

**Windows-aware validation**

Guide real MSBuild, reference assemblies, IIS, WCF, UI threading, native dependencies and deployment checks.

</td>
<td valign="top">

**Portable distribution**

Skills CLI installation, mirrored bundles, reproducible ZIP, SHA-256 checksum and versioned releases.

</td>
</tr>
</table>

## Supported stack

![Technical coverage: desktop, web, data, services, build and security](docs/images/supported-stack.svg)

**Scope:** .NET Framework through 4.8.1, with net48 and net481 as the primary targets. Older versions require exact target, API and lifecycle checks. C# 7.3 is the supported default ceiling for the primary targets; preserve lower settings. Modern .NET migration is a separate, explicitly requested activity.

## How it works

![Five-step workflow: inspect, constrain, route, implement and validate](docs/images/workflow.svg)

The skill instructs agents to distinguish static findings from evaluated MSBuild properties, compile-time evidence from runtime behavior, and supported APIs from package-provided alternatives.

### Try these prompts

After installing and reloading your agent, ask it to use `dotnet-48-master-architect`. For example:

> Review this classic ASP.NET MVC 5 project for compatibility and security. Preserve net48, inspect the actual dependencies, and report findings with file and line references.

> Refactor this WPF ViewModel to avoid blocking the UI thread. Keep C# 7.3, add regression tests, and report what you can actually build and run.

> Investigate this EF6 query's performance. Propose the smallest compatible fix and explain how to measure the improvement.

> Plan a WCF modernization only as a separate migration path. Preserve the existing service contract and define validation and rollback.

### Run the optional inventory directly

From a clone of this repository, with Python 3.9 or newer:

```bash
python scripts/inspect_framework.py /path/to/legacy-solution
```

The installed bundle also contains `scripts/inspect_framework.py`. The scanner reads project and restore metadata and produces JSON without executing MSBuild or changing the project. Source/API checks are heuristic. It does not certify package compatibility, evaluate MSBuild or inspect secret configuration values. See [compatibility engine](docs/compatibility-engine.md).

## What's inside

| Specialist group | References |
|---|---|
| Application development | Desktop, Web, Data, Services |
| Engineering quality | Security, Test, Legacy Review, Performance |
| Compatibility and build | Compatibility, Build & Dependencies, Runtime & Operations |
| Enterprise delivery | Database, DevOps, Documentation |
| Explicit migration | Modernize |

The canonical skill folder is self-contained:

```text
.agents/skills/dotnet-48-master-architect/
├── SKILL.md                    # Orchestrator and compatibility rules
├── references/                 # 15 on-demand specialist references
└── scripts/
    └── inspect_framework.py    # Read-only inventory
```

Five additional identical mirrors support existing distribution paths. See [architecture decisions](docs/architecture-decisions.md).

## Validation

[![Skill CI](https://github.com/vzubcu/dotnet-48-master-architect-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/vzubcu/dotnet-48-master-architect-skill/actions/workflows/ci.yml)

The release 2.2.0 verification includes the following checks. The live CI badge above reports the current workflow status rather than a permanent certification.

| Evidence | Verified coverage |
|---|---|
| Agent Skills specification | All six bundles validated by the upstream reference validator |
| Static and Python tests | 27 tests; mirror and generated wrapper checks |
| Framework compilation | SDK-style and classic MSBuild, net48 and net481 |
| Runtime smoke | 14 assertions per target on Windows |
| NUnit / Moq | 14 tests per target on Windows |
| CLI installation | Seven agent destinations, Linux and Windows |
| Update flow | Changed-version update against an isolated two-commit Git source, both OSes |
| Packaging | Reproducible archive, SHA-256 and backup-preserving installer |

[View CI runs](https://github.com/vzubcu/dotnet-48-master-architect-skill/actions) · [Compiled examples](docs/compiled-examples.md) · [Evaluation protocol](docs/evaluation-cases.md)

**What is not established:** the Windows runner uses a 4.8.1 runtime, so execution on an exclusively 4.8 runtime is not yet verified. LocalDB integration tests are compiled but not run by default. CLI destination tests do not establish runtime skill activation or agent compliance. The evaluation harness prepares 48 client/scenario combinations; these behavioral evaluations remain unrun. No token savings or production performance improvements have been measured.

## Keeping the skill up to date

```bash
npx skills list
npx skills check
npx skills update dotnet-48-master-architect
```

See the [CLI guide](docs/skills-cli.md) for scope-specific options, installation paths and troubleshooting.

## Documentation

| Guide | Purpose |
|---|---|
| [Installation](docs/skills-cli.md) | Agent-specific installation and updates |
| [Compatibility engine](docs/compatibility-engine.md) | JSON inventory, findings and limitations |
| [Compiled examples](docs/compiled-examples.md) | Framework smoke projects and test commands |
| [Evaluation cases](docs/evaluation-cases.md) | Reproducible agent behavior assessment |
| [Distribution](docs/distribution.md) | Packaging, mirrors, offline installation and releases |
| [Architecture decisions](docs/architecture-decisions.md) | Design rationale and guardrails |
| [Changelog](CHANGELOG.md) | Version history |

## Contributing

Maintaining a legacy .NET Framework application? Your real-world compatibility cases are valuable.

- [Open an issue](https://github.com/vzubcu/dotnet-48-master-architect-skill/issues/new) with a minimal reproduction, target framework, compiler/toolchain and observed behavior.
- [Submit a pull request](https://github.com/vzubcu/dotnet-48-master-architect-skill/pulls) for improved guidance, regression tests or a missing specialist case.
- If this skill is useful, consider starring the repository so other Framework developers can discover it.

Run the repository checks before contributing:

```bash
python scripts/sync_bundles.py --check
python scripts/validate_skill.py
python -m unittest discover -s tests -p "test_*.py"
python scripts/package_skill.py
```

After editing snippets, regenerate compile wrappers with `python scripts/generate_fragments.py`. After editing canonical guidance or root specialists, run `python scripts/sync_bundles.py`. See the [distribution guide](docs/distribution.md) and [CI workflow](.github/workflows/ci.yml).

## Technical sources

[Microsoft C# language versioning](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/language-versioning) · [Framework TLS](https://learn.microsoft.com/en-us/dotnet/framework/network-programming/tls) · [WCF client cleanup](https://learn.microsoft.com/en-us/dotnet/framework/wcf/samples/use-close-abort-release-wcf-client-resources) · [EF6 performance](https://learn.microsoft.com/en-us/ef/ef6/fundamentals/performance/perf-whitepaper)

## License

[MIT](LICENSE). Open-source guidance for developers who still build, maintain and ship .NET Framework software.
