# TerraSuite Agent Skills

Three Agent Skills for agents that write or review Terraform against the
TerraSuite platform. Each one is a directory with a `SKILL.md` whose YAML
front-matter carries `name` and `description`.

The pack teaches the platform's conventions, not the platform's API. An
agent that has read these knows which command answers which question, what
the gate actually decides, and which actions are a human's to take.

| Skill | Use it when | Product surface it assumes |
|---|---|---|
| [`terrasuite-gate`](terrasuite-gate/SKILL.md) | Writing Terraform that will be merged, or reading a BLOCK verdict | `terrasuite gate`, `policy`, `budget`, `plans` — the terragraphd merge gate |
| [`terrasuite-module`](terrasuite-module/SKILL.md) | Authoring or reviewing a module for the registry | `terrasuite repos`, `scan`, `policy`, the modules.v1 registry |
| [`terrasuite-drift`](terrasuite-drift/SKILL.md) | Triaging drift between configuration and reality | `terrasuite drift`, `inventory` (terrainventory), the graph |

## Install

The pack is published as a standalone repository and installed from it
with the `skills` CLI:

```bash
# all three skills
npx skills add chris18191819/terrasuite-skills

# one skill
npx skills add chris18191819/terrasuite-skills@terrasuite-gate
```

`-g` installs for the current user instead of the project; `-a '*'`
installs for every supported agent. `npx skills add
chris18191819/terrasuite-skills -l` lists the pack without installing it.

The `skills` CLI is not a dependency of anything in this repository. It is
the install path for the pack.

## Published copy

The pack lives at <https://github.com/chris18191819/terrasuite-skills>,
public, so third parties can install it without access to this
repository. **This `skills/` directory is the source that published
repository is synced from** — the three `SKILL.md` files here are the
ones that ship. The published repository holds the same three skill
directories under `skills/` and carries its own root `README.md`. Change
a skill here first, then sync.

## What the skills need

- The `terrasuite` CLI on `PATH` (built by `make terrasuite` in this
  repository, which writes `.tunnel/bin/terrasuite`; or installed from a
  release).
- A reachable `terragraphd`. The CLI reads `TERRAGRAPH_URL` (default
  `http://localhost:8090`) and `TERRAGRAPH_TOKEN`.
- A bearer token with the right scope for the verb. Token creation is
  `terrasuite token create <name> <action[,action...]> [pattern] --plan
  <hobby|startup|scaleup|enterprise>`; the plan is required, because a
  plan-less credential skips the tier gates.
- A Scale-up plan for `terrasuite drift` and `terrasuite inventory`.
  Both are tier-2 surfaces and both answer `403` naming the plan on a
  hobby or startup credential.

`terrasuite` is one binary for the platform. Every verb is dispatched
in-process, so the flags, output and exit codes are the underlying
tool's own. `terragraphctl` is the standalone shim for the graph and
governance verbs and takes the same arguments.

Exit codes across the platform: `0` ok, `1` runtime error, `2` usage
error, `3` gate findings.

## What the pack does not do

- It does not apply infrastructure. No skill runs `tofu apply`, and the
  drift skill says so explicitly.
- It does not grant approval. An approval is bound to an identity, a head
  SHA and a plan digest, and it is a human's to give.
- It does not wrap the checkov or tfsec binaries. The platform ships a
  rule catalog and a Rego engine; see "The policy catalog is rules, not
  binaries" in the gate skill.
- It does not ship credentials. Every skill reads them from the
  environment.

## Layout

This directory:

```
skills/
  README.md
  terrasuite-gate/SKILL.md
  terrasuite-module/SKILL.md
  terrasuite-drift/SKILL.md
```

Each `SKILL.md` states the conventions the agent should follow and the
verification it must run before it claims success.
