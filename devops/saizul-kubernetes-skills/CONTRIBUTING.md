# Contributing to kubernetes-skills

Thank you for helping! New checks, new skills, fixes, fixtures from real clusters
(redacted) and clearer docs are all welcome.

- [Ways to contribute](#ways-to-contribute)
- [Good first issues](#good-first-issues)
- [Development setup](#development-setup)
- [Repository layout](#repository-layout)
- [Write a new skill](#write-a-new-skill)
- [Quality bar](#quality-bar)
- [Pull request process](#pull-request-process)

## Ways to contribute

| Size | Idea |
| --- | --- |
| 10 minutes | Fix a typo, clarify a workflow step, add a row to a runbook table |
| 30 minutes | Add a fixture (manifest, `kubectl get -o json` output) that triggers a false positive or a missed finding |
| 1-2 hours | Add a check or option to an existing script (see below) |
| Half a day | Write a new skill from the template |

Comment on an issue before you start so nobody else picks the same one.

## Good first issues

Each of these is self-contained and touches one script and its test file.

1. **manifest-security-lint: `--baseline` file.** Accept a JSON file of accepted findings
   (rule + object + container) and report only new ones, for gradual adoption in CI.
2. **manifest-security-lint: `automountServiceAccountToken` on the ServiceAccount.** Treat
   a pod as not mounting the token when its ServiceAccount (in the same input) sets
   `automountServiceAccountToken: false`.
3. **manifest-security-lint: `--pss restricted|baseline`.** Report only the rules that the
   chosen Pod Security Standard level requires (the PSS column in `references/rules.md`).
4. **pod-troubleshooting: node conditions.** Accept `kubectl get nodes -o json` via
   `--nodes` and add `MemoryPressure`/`DiskPressure`/`NotReady` evidence to evictions and
   Pending pods.
5. **pod-troubleshooting: probe kill detection.** When events show `Liveness probe failed`
   followed by `Killing`, classify exit 137/143 restarts as probe kills.
6. **resource-sizing: Prometheus JSON.** Read the JSON from the Prometheus HTTP API
   (`/api/v1/query` result vectors saved to a file) in addition to CSV.
7. **helm-chart-authoring: `ci/` values coverage.** Report top-level values toggles
   (`*.enabled`) that no file in `ci/` turns on.
8. **rollout-and-rollback: HPA awareness.** Skip `single-replica` when an
   HorizontalPodAutoscaler in the input targets the workload with `minReplicas >= 2`.
9. **rbac-least-privilege: `--who-can VERB RESOURCE`.** Print every subject that can perform
   an action according to the input, like `kubectl auth can-i --list` in reverse.
10. **kubectl-cheatsheet: `--topics incident`.** A preset ordering (overview, events, logs,
    rollout) and a short header for incident channels.
11. **kustomize-overlays: components check.** Verify `components:` entries point at
    directories whose kustomization has `kind: Component`.
12. **mini YAML parser: multi-line plain scalars.** Support plain scalars that continue on
    the next, more-indented line (folded into one line), with tests in `tests/test_mini_yaml.py`.

## Development setup

```bash
git clone https://github.com/saizul/kubernetes-skills.git
cd kubernetes-skills
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt

python tools/validate_skills.py   # SKILL.md frontmatter, sections, links, marketplace listing
ruff check . && ruff format --check .
pytest
```

No cluster, kubectl, Helm or kustomize is needed for the tests.

To try your changes in Claude Code, either copy a skill to `~/.claude/skills/` or add your
checkout as a local marketplace:

```bash
claude plugin marketplace add ./kubernetes-skills
claude plugin install kubernetes-skills@kubernetes-skills
```

For Codex, copy the skill folder to `~/.agents/skills/`.

## Repository layout

```
.claude-plugin/
  marketplace.json      marketplace + plugin entry listing every skill
  plugin.json           plugin manifest (name, version, author)
skills/<name>/
  SKILL.md              frontmatter + workflow (the part agents read)
  scripts/*.py          standalone helpers, Python 3.8+ stdlib only
  references/*.md       detail loaded on demand
templates/skill/        copy this to start a new skill
tests/
  test_<skill>.py       one test module per skill
  test_mini_yaml.py     the embedded YAML parser (and that all copies are identical)
  fixtures/<area>/      manifests, kubectl JSON, kubectl top output, charts, kustomize trees
tools/validate_skills.py
```

## Write a new skill

1. Open a "New skill proposal" issue first so we can agree on scope.
2. Copy the template:
   ```bash
   cp -r templates/skill skills/my-skill
   mv skills/my-skill/scripts/your_script.py skills/my-skill/scripts/my_check.py
   ```
3. Edit `SKILL.md`:
   - `name` equals the folder name: lowercase letters, digits, single hyphens, max 64 chars.
   - `description` (max 1024 chars) says **what** it does with concrete keywords and **when**
     to use it, starting the second part with "Use when ...". This text decides whether
     the agent picks the skill, so list the phrases, kinds and error messages users actually
     type. It must not contain a colon followed by a space, or a space followed by `#`
     (YAML misparse risk; the validator rejects both).
   - Required sections: `## When to use`, `## When not to use`, `## Workflow`, `## Output`.
   - Workflow steps are imperative and numbered, with exact commands, decision points and
     the point where the agent must ask before changing anything in a cluster.
   - Keep it under 400 lines; move tables, runbooks and templates to `references/`.
4. Write the script: `argparse` with a useful `--help`, `--json` output, exit codes
   0 (ok) / 1 (findings) / 2 (error), offline, no cluster calls, never print secret values.
   Read input from files or `-` (stdin) so users can pipe `kubectl get -o json` in. If it
   reads YAML, paste the mini-yaml block from an existing script unchanged.
5. Add `tests/test_my_skill.py` with fixtures in `tests/fixtures/<area>/`. Cover a bad
   input, a good input with no findings, edge cases and the CLI exit codes.
6. Add the skill to `.claude-plugin/marketplace.json` (`plugins[0].skills`), the README
   skills table, the table in `AGENTS.md`, the bug report dropdown and `CHANGELOG.md`
   under "Unreleased".
7. Run the validator, ruff and pytest.

## Quality bar

- **Grounded in real output.** Field names, reasons and messages must match what the API
  server, kubelet, scheduler and kubectl actually emit. Build fixtures from real (redacted)
  output and note the Kubernetes version if behaviour differs across versions.
- **Safety first.** A skill must never tell the agent to apply, delete, drain, roll back,
  exec into pods or change RBAC without showing the command and getting confirmation.
- **Deterministic where it matters.** If a step is "parse this JSON and find X", write a
  script and test it instead of relying on the model reading 10,000 lines of `-o json`.
- **No secrets.** Scripts report secret names and keys, never values, in text and JSON.
- **Small and focused.** One skill, one job. Link to sibling skills instead of duplicating.

## Pull request process

1. Fork, create a branch (`feat/pod-troubleshooting-node-conditions`), make the change.
2. Run `python tools/validate_skills.py`, `ruff check .`, `ruff format --check .` and `pytest`.
3. Fill in the pull request template, including how you tested against real output.
4. A maintainer reviews within a week. Small, focused PRs are merged fastest.

By contributing you agree that your contribution is licensed under the MIT License.
