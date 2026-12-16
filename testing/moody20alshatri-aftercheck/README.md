# aftercheck

**Stop manually re-testing your whole app after every change.**

`aftercheck` is an [Agent Skill](https://github.com/rominirani/antigravity-skills) (the open `SKILL.md` standard) that analyzes what your recent code change might have affected — then actually *verifies* the affected areas with dummy data instead of just telling you what to go click on yourself.

Built for teams without an automated test suite, where "did I break anything else?" is normally answered by re-testing everything by hand.

```
you: "finished the order refactor, check what might break"

aftercheck:
  1. reads your git diff
  2. traces which other files reference what you changed
     (including DI/interface usage in C#, not just direct calls)
  3. actually calls the affected endpoints with fake data
  4. actually loads the affected pages and checks for errors
  5. compares screenshots against a visual baseline
  6. gives you a pass/fail report with evidence — not guesses
```

## Why

Most "AI coding assistant" workflows stop at *suggesting* what to test. `aftercheck` goes one step further: it runs the checks itself, with clearly-labeled dummy data, and only reports something as "working" if it actually observed that with a trace to back it up.

It also remembers. Every run is logged, so files that have caused regressions before get flagged as high-risk automatically in future runs — even for small-looking changes.

## Features

- 🔍 **Impact analysis** — traces changed code to everything that references it, including ASP.NET dependency-injection patterns (interface-based calls, not just direct class references) and Next.js file-based routing.
- 🎯 **Confidence scoring** — flags generic/noisy matches (`low` confidence) separately from specific, trustworthy ones (`high` confidence), so you're not drowning in false positives.
- ✅ **Real verification, not just a checklist** — sends actual dummy requests to local backend endpoints and actually loads affected frontend pages, rather than just listing "go check this."
- 📸 **Visual regression detection** — screenshots affected pages and diffs them against a stored baseline to catch layout/CSS breakage that functional checks miss.
- 🧠 **Hotspot memory** — logs every run to build a history of which files tend to cause regressions, and prioritizes them automatically over time.
- 🛡️ **Safety guardrails built in** — refuses to send test requests to anything other than `localhost` by default, uses obviously-fake data, and enforces timeouts.
- 📋 **Evidence-based final report** — clearly separates what was actually tested and passed/failed from what's only flagged for manual review.

## Compatibility

`aftercheck` uses the open `SKILL.md` format, so it runs unchanged in **Google Antigravity**, **Claude Code**, **Cursor**, **Windsurf**, **GitHub Copilot**, **Cline**, and any other MCP-compatible agent that supports Agent Skills.

The included scripts currently assume an **ASP.NET backend + Next.js frontend** stack (the impact-analysis heuristics are tuned for C# and TypeScript specifically). Other stacks can still benefit from the workflow described in `SKILL.md`, but the bundled scripts would need adapting.

## Prerequisites

| Requirement | Needed for |
|---|---|
| [Node.js](https://nodejs.org) 18+ | Impact analysis, history/hotspots, endpoint verification |
| `git` | Impact analysis (reads `git diff`) |
| `grep` | Impact analysis (built-in on macOS/Linux; use WSL or Git Bash on Windows) |
| Python 3 + [Playwright](https://playwright.dev/python/) | Visual regression + frontend verification |
| [Pillow](https://pypi.org/project/Pillow/) (`pip install Pillow`) | Visual regression image diffing |

None of these are required just to *install* the skill — only when the corresponding check actually runs. If Playwright isn't available, `aftercheck` falls back to a manual checklist for the frontend portion instead of failing outright.

## Installation

Every agent that supports the `SKILL.md` standard reads skills from its own specific folder. `aftercheck` is the same set of files everywhere — you just copy it into the folder your tool expects. It's safe to install it for more than one tool in the same project at once.

First, get a local copy:

```bash
git clone https://github.com/Moody20alshatri/aftercheck.git /tmp/aftercheck
```

*(On Windows/PowerShell, replace `/tmp/aftercheck` with e.g. `$env:TEMP\aftercheck`, and `cp -r` with `Copy-Item -Recurse -Force` in the commands below.)*

**⚠️ Important:** after cloning, remove the nested `.git` folder before copying into your project — otherwise some agents (Antigravity confirmed) fail to discover the skill because they treat it as a separate git submodule and skip scanning it:

```bash
rm -rf /tmp/aftercheck/.git
```

### Quick reference

| Agent | Project-scope path | Global-scope path | Invoke |
|---|---|---|---|
| **Google Antigravity** | `<project-root>/.agents/skills/aftercheck/` | `~/.gemini/config/skills/aftercheck/` | `/aftercheck` or natural language |
| **Claude Code** | `<project-root>/.claude/skills/aftercheck/` | `~/.claude/skills/aftercheck/` | `/aftercheck` or natural language |
| **Codex** | `<project-root>/skills/aftercheck/` (repo root) | `~/.agents/skills/aftercheck/` | natural language (most common) |

### Google Antigravity

```bash
# Project-only (recommended to start)
mkdir -p <your-project-root>/.agents/skills
cp -r /tmp/aftercheck <your-project-root>/.agents/skills/aftercheck

# Or global (available in every project)
mkdir -p ~/.gemini/config/skills
cp -r /tmp/aftercheck ~/.gemini/config/skills/aftercheck
```

### Claude Code

```bash
# Project-only (recommended to start)
mkdir -p <your-project-root>/.claude/skills
cp -r /tmp/aftercheck <your-project-root>/.claude/skills/aftercheck

# Or global (available in every project)
mkdir -p ~/.claude/skills
cp -r /tmp/aftercheck ~/.claude/skills/aftercheck
```

### Codex

```bash
# Project-only — Codex looks for a skills/ folder at the repo root
mkdir -p <your-project-root>/skills
cp -r /tmp/aftercheck <your-project-root>/skills/aftercheck

# Or global
mkdir -p ~/.agents/skills
cp -r /tmp/aftercheck ~/.agents/skills/aftercheck
```

*(Exact paths can shift as these tools evolve — if a path above doesn't work, check your tool's current Skills documentation.)*

### Verify it's picked up

Open your agent in the project (start a new session, or reload/restart if it was already open) and ask something like:

> "What should I re-check after this change?"

Or check the slash-command list directly by typing `/` in the chat — `/aftercheck` should appear. If it doesn't trigger, invoke it explicitly the first few times:

> "Use aftercheck to verify this."

## Usage

`aftercheck` is designed to trigger naturally when you say things like:

- "what should I re-check"
- "did I break anything"
- "regression check"
- before opening a pull request

You don't need to remember exact commands — just describe what you want in your own words. If you'd rather be explicit, name it directly: *"run aftercheck."*

### What it stores

- `.agents/skills/aftercheck/history.json` — log of past runs, used for hotspot detection
- `.agents/skills/aftercheck/baselines/*.png` — visual regression baseline screenshots

Both are plain files under your project. Commit them if you want the whole team to share the same history/baselines, or add them to `.gitignore` if you'd rather keep them local per-developer. This repo's own `.gitignore` excludes them by default — adjust to your preference once installed in your project.

## How it works

```
aftercheck/
├── SKILL.md                  ← instructions the agent reads and follows
└── scripts/
    ├── find_impact.js        ← traces changed code to what references it
    ├── verify_endpoint.js    ← sends a dummy request to a local endpoint, traces the result
    ├── visual_regression.py  ← screenshots a local page, diffs against baseline
    ├── record_history.js     ← logs a run's outcome
    └── hotspots.js           ← ranks files by historical regression risk
```

`SKILL.md` is the only file the agent reads by default — the scripts are only executed when the workflow calls for them (this is the "progressive disclosure" pattern Agent Skills are built around, so your agent isn't overloaded with instructions it doesn't need yet).

## Limitations (please read before trusting it blindly)

- Impact analysis is **regex + text search, not a real call graph** (AST-based analysis is on the roadmap — see below). It will miss dynamic dispatch, reflection, and unconventional DI patterns.
- Interface tracking assumes the common `IThing` / `Thing` naming convention.
- Endpoint verification infers request shape from the controller's model class — complex or deeply nested models may need manual payload adjustment.
- This is not a replacement for a real automated test suite — it's a scoped, evidence-based bridge for projects that don't have one yet.

## Safety

- `verify_endpoint.js` and `visual_regression.py` both refuse to target any host other than `localhost`/`127.0.0.1` unless you pass `--allow-remote` explicitly.
- All dummy data is clearly prefixed (`TEST_`, `DUMMY_`) so it's never mistaken for real records.
- Mutating requests (POST/PUT/DELETE) are flagged for awareness before running, even against local dev.
- Full guardrail list is documented in `SKILL.md` under "Safety guardrails."

## Roadmap

Ideas being considered for future versions — contributions welcome:

- AST-based impact analysis (Roslyn for C#, `ts-morph` for TypeScript) as an opt-in, higher-accuracy mode
- Parallel multi-agent verification (backend + frontend checks running concurrently)
- Configurable `aftercheck-config.json` (thresholds, always-verify list, ignored paths)
- Auto-generated PR descriptions from the verification report
- Self-healing suggestions for common failure patterns

## Contributing

Issues and PRs welcome. If you adapt the impact-analysis heuristics for another stack (Django, Rails, Spring, etc.), a PR with a stack-specific variant would be genuinely useful to others.

## License

MIT — see [LICENSE](LICENSE).
