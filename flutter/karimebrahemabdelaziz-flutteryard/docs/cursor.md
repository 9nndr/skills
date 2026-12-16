# FlutterYard on Cursor

FlutterYard runs on **Claude Code and Cursor from the same source tree.** Skills and agents are
byte-identical between them; only the hook wiring differs.

---

## Install

```bash
git clone https://github.com/KarimEbrahemAbdelaziz/FlutterYard
FlutterYard/tools/install-cursor.sh /path/to/your/flutter/app
```

That materialises:

```
your-app/.cursor/
├── skills/                    16 skills, copied verbatim
├── agents/                    7 agents, copied verbatim
├── hooks.json                 5 events → the shared shell scripts
└── flutteryard/
    ├── hooks/                 the same scripts Claude Code runs
    ├── shared/                profile schema · gates · lint baseline
    ├── viewer/                the run dashboard + demo-run.sh — see docs/viewer.md
    └── tools/                 fy-viewer.sh · fy-event.sh
```

Then open Cursor and run the `onboard` skill.

| Flag | Effect |
|---|---|
| `--link` | Symlink instead of copy. Edits to the FlutterYard clone take effect immediately; nothing can drift |
| `--check` | Report drift and exit non-zero. Suitable for CI |

**`hooks.json` is merged, never clobbered.** If your project already has hooks, yours are preserved
and a `.bak` is written. Re-running the installer refreshes only FlutterYard's own entries.

---

## Why an installer, when Claude Code just installs a plugin

Claude Code loads FlutterYard as a **plugin**, which lives in a plugin cache outside your project.
Cursor discovers skills and agents from the **project's own `.cursor/` directory**. Those two models
don't overlap, so the Cursor path has to place files in the repo. That's the whole reason the script
exists — it transforms nothing.

> Cursor also reads `.claude/skills/` and `.claude/agents/` as legacy-compatibility paths. If you
> vendor FlutterYard into a project's `.claude/` directory rather than installing it as a plugin,
> Cursor picks up skills and agents with no installer at all — you'd still need `.cursor/hooks.json`.
> The installer targets `.cursor/` because relying on a path documented as "legacy" is a bet on
> someone else's deprecation schedule.

---

## What maps to what

### Skills — full parity

Both harnesses implement the same Agent Skills format: a folder per skill, a `SKILL.md` with
`name` + `description`, and `references/` / `scripts/` / `assets/` loaded progressively.

Nothing is rewritten. The same 16 files serve both.

One difference worth knowing: Claude Code spells "don't auto-invoke this" as
`disable-model-invocation: true`; Cursor supports the same key. Cursor's `paths:` (glob-scoped
skills) has no Claude Code equivalent — FlutterYard doesn't use it, since its skills are chosen by
intent rather than by file type.

### Agents — full parity, one field differs

| | Claude Code | Cursor |
|---|---|---|
| Directory | `agents/` (plugin) | `.cursor/agents/` |
| Identity | `name`, `description` | `name`, `description` |
| Model | `model:` | `model:` (`inherit` default) |
| **Tool restriction** | `tools: Bash, Read, Grep, Glob` | `readonly: true` |
| Background | — | `is_background` |

`flutter-reviewer` carries **both** keys. Its "it reports, it cannot edit" boundary is enforced by
capability in each harness rather than by discipline in either. Unknown frontmatter keys are ignored
by both, so one file works everywhere.

### Hooks — where the work was

Cursor's hook system is the richer of the two: 20+ events against Claude Code's handful, plus
matchers, `failClosed`, and `loop_limit`. The events line up cleanly:

| FlutterYard hook | Claude Code | Cursor | Parity |
|---|---|---|---|
| `block-generated-edit` | `PreToolUse` | `preToolUse` + `matcher: Write` | **Full** — both hard-deny |
| `dart-format-analyze` | `PostToolUse` | `postToolUse` + `matcher: Write` | **Partial** — see below |
| `require-story-for-widget` | `PostToolUse` | `postToolUse` | **Full** — advisory either way |
| `session-profile-check` | `SessionStart` | `sessionStart` | **Full** |
| `stop-gate` | `Stop` | `stop` | **Full** |
| `observe-command` | `PostToolUse` + `matcher: Bash` | `afterShellExecution` | **Full** — purely observational in both |
| `widget-structure` | `PostToolUse` + `matcher: Write` | `postToolUse` + `matcher: Write` | **Partial** — same gap as `dart-format-analyze`; `widget-gate` catches it at Stop |
| `widget-gate` | `Stop` | `stop` + `loop_limit: 2` | **Full** |

`observe-command` is the one hook that never blocks anything: it reads the commands that ran and
reports them to [the viewer](viewer.md). Cursor's `afterShellExecution` hands it the command, output
and exit code at the top level of the payload; Claude Code nests the same three under `tool_input` /
`tool_response`. The script reads both spellings in order, so the classification is identical either
way.

The scripts themselves are shared. The only harness-specific code is a ~70-line adapter at the bottom
of `hooks/_lib.sh`:

```
Claude Code   exit 2 + stderr        = block
Cursor        {"permission":"deny"}  = block
              {"additional_context"} = advise
              {"followup_message"}   = don't finish yet
```

Detection is `CURSOR_VERSION`, which Cursor sets in every hook process. Override with
`FY_HARNESS=cursor|claude` when testing.

---

## The one real gap

> **Cursor's `postToolUse` cannot block.** Its output schema has no `permission` field — only
> `additional_context` and `updated_mcp_tool_output`.

That matters because `dart-format-analyze` on Claude Code is FlutterYard's strongest guarantee: an
agent that writes code which doesn't compile is stopped on the spot and handed the analyzer's own
error text. On Cursor, the same finding is delivered as context the agent sees immediately — but it
is not forced to act on it at that instant.

**Mitigation, in two parts:**

1. The context injection is written to be unmissable, and says plainly that it could not block.
2. **`stop-gate.sh`** — a `stop` hook that runs `dart analyze` over the files the task actually
   changed when the agent tries to finish. If the tree is red, Cursor gets a `followup_message` and
   the agent goes back to work; Claude Code's `Stop` hook exits 2 and refuses the stop.

So the guarantee shifts granularity: Claude Code enforces **"you cannot make one bad edit"**; Cursor
enforces **"you cannot finish the task with a broken tree."** The second is weaker per-edit and
arguably stronger per-task — which is why the stop gate now runs on Claude Code too. The port
improved the original.

Three properties keep the gate honest:

- **It only looks at files the task changed** (`git status`), so a repo that was already red doesn't
  make the gate un-passable.
- **It won't trap you.** The same failure twice in a row lets the agent stop, with a warning that
  Gate 0 did not pass. Cursor additionally caps re-entry with `loop_limit: 2`.
- **It never fires off its own follow-up** — Claude Code's `stop_hook_active` flag is checked.

---

## MCP servers

Identical. Maestro and Figma are ordinary MCP servers in both harnesses.

```bash
# Claude Code
claude mcp add maestro -- maestro mcp

# Cursor — .cursor/mcp.json
{ "mcpServers": { "maestro": { "command": "maestro", "args": ["mcp"] } } }
```

Cursor additionally offers `beforeMCPExecution` / `afterMCPExecution` hooks, which FlutterYard
doesn't currently use. A future gate could verify that Maestro actually ran on a real device rather
than trusting the agent's report — worth considering.

---

## Verifying the install

```bash
tools/install-cursor.sh --check /path/to/app     # drift → exit 1

# Simulate either harness against any hook:
echo '{"tool_name":"Write","tool_input":{"file_path":"lib/x.freezed.dart"}}' \
  | CURSOR_VERSION=2.4.0 .cursor/flutteryard/hooks/block-generated-edit.sh
# → {"permission":"deny","agent_message":"…"}

echo '{"tool_name":"Write","tool_input":{"file_path":"lib/x.freezed.dart"}}' \
  | FY_HARNESS=claude .cursor/flutteryard/hooks/block-generated-edit.sh; echo "exit=$?"
# → stderr + exit=2
```

Every hook was tested against both payload shapes, including Cursor's `afterFileEdit`, which puts
`file_path` at the top level instead of under `tool_input` — `hook_file_path()` in `_lib.sh` handles
all the variants.

---

## Not ported

- **The Claude Code plugin manifest** (`.claude-plugin/`). Cursor has no equivalent; the installer
  is the substitute.
- **Cursor Rules** (`.cursor/rules/*.mdc`). Rules are contextual guidance selected by glob; skills
  are actionable workflows selected by intent. FlutterYard's content is the latter, and Cursor
  supports skills natively, so converting to rules would lose progressive disclosure and bundled
  scripts for nothing.
- **Prompt-based hooks** (Cursor evaluates a natural-language condition with an LLM). Every
  FlutterYard hook is deterministic on purpose — an LLM deciding whether the analyzer passed would
  defeat the point.
