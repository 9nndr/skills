# actions-speedup

An agent skill for Claude Code, Codex and other coding agents that makes GitHub Actions faster and proves nothing was tested less.

It works in two passes:

- **Breadth pass:** a 16-item checklist of common CI waste, such as superseded runs left running, frozen caches, repeated work and Dockerfile layer order.
- **Depth pass:** scripts read your run history and logs and list mechanical leads (long silent pauses, cache signals, per-test times). The agent follows them into test helpers and build scripts until it finds where the time goes.

Every change is reported with its evidence, and with a before/after table that keeps the list of tests, the OS matrix and the required checks the same.

[中文说明](README.zh-CN.md)

## Install

```bash
npx skills add yuwen-cool/actions-speedup
```

Or copy this folder into your agent's skills directory (`~/.claude/skills/` for Claude Code, `~/.codex/skills/` for Codex). Then ask: "Our CI is slow, find out why."

Requirements: an authenticated `gh` CLI and Python 3.9+, standard library only.

## What it runs

| Script | Purpose |
|---|---|
| `ci_diagnose.py` | One command. Profiles run history, reads the logs of the slowest jobs in the two slowest workflows, scans workflow files, and prints numbered leads. Uses about 60–100 API calls and takes about a minute |
| `ci_profile.py` | Profile only; `--branch` compares a change's branch with its base |
| `test_times.py` | Per-test durations from CI logs; flags tests that take the same time on every run |
| `workflow_scan.py` | Static scan of workflow files for common waste |
| `test_scripts.py` | Offline tests for the scripts above |

Read-only by default: it does not run the repository's code or edit files until you agree, and asks before every write on GitHub.

## How well it works

Results come from blind tests on public repositories whose maintainers later merged a CI speedup PR. The agent got the repository and CI history from before the PR, without access to the PR, and its findings were scored against what the maintainers actually changed. See [evals/results.md](evals/results.md).

On six repositories scored against four approaches (21 ground-truth items):

| | Score | API calls per audit |
|---|---|---|
| @HiTw93's 10-point CI prompt | 14.5 | agent's own |
| **this skill** | 12 | ~60–100 |
| GitHub awesome-copilot `github-actions-efficiency` | 10.5 | agent's own |
| StarSling `ci-speedup` | 8.5 | 580–1,744 |

On eight more repositories, with two runs per approach and two graders (the author, and Codex grading blind), this skill and the prompt stayed within a few points of each other, with the prompt slightly ahead: 25.25 against 28.25 out of 62. On a private repository, the skill's changes took CI from 35 and 30 minutes to 9 and 6 minutes on real runs, with the same 4,121 tests.

**Where it differs:**

- **Causes inside the code.** It is strongest on causes inside tests and build scripts: a quadratic CMake configure step, tests sleeping 30 s each, the two leak tests that dominated a suite.
- **Hygiene.** It is weaker on cheap hygiene items: it sometimes judges a small saving not worth a change (a `go build -a`, a server compiled twice) where a simpler prompt just fixes it.
- **Caution.** It hands assurance-lowering changes, such as dropping matrix legs or gating tests off PRs, to you instead of making them.

**Limits:** one or two runs per approach per repository, two graders from the later rounds, one real run. Treat the scores as a sketch, not a ranking.

## Credits

Ideas this skill builds on, with thanks. No text or code was copied; an n-gram comparison against all of these sources found no shared run of 8 or more words outside standard workflow syntax (such as a `cancel-in-progress` expression).

- **@HiTw93**: the 10-point CI speedup prompt, adapted as checklist items 1–10. That includes splitting each job into queue / setup / work, cancelling superseded runs only on PRs, and building twice locally.
- **Owen Gretzinger**, *How I made our CI 20x faster*: enforce pre-push checks with a git hook instead of an instruction in the agent file, and swaps to faster tools.
- **@PaulSangleF**: format on edit, and capping concurrent heavy checks when many agents share a machine.
- **GitHub awesome-copilot `github-actions-efficiency`** (MIT): guardrails for safe changes, and reporting expected and measured savings separately.
- **GitHub awesome-copilot `github-actions-hardening`** (MIT): the security checks after a workflow edit.
- **StarSling `ci-speedup`** (MIT): reporting only what can be measured, and the long-pole framing.
- **@JexLau**: a before/after report that lists what did *not* change.

## License

MIT. See [LICENSE](LICENSE).
