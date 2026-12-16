---
name: terrasuite-gate
description: Use the TerraSuite merge gate from an agent — run a plan, get the PASS/BLOCK verdict, read the reasons, and work through a budget, approval or policy failure. Use when writing Terraform that will be merged, when asked whether a plan may ship, or when a gate check came back BLOCK. Assumes the terrasuite CLI and a reachable terragraphd. The agent never approves and never applies.
metadata:
  version: 1.0.0
---

# TerraSuite merge gate

The gate answers one question: **may this plan be applied?** It is a rule
engine plus a set of recorded facts — approvals, owners, budgets, a
head SHA. It is not a reviewer, and it is not an apply button.

Read this before the first `terrasuite gate` call.

---

## What the gate evaluates

One implementation, `evaluateGate` in
the gate handler, answers for every caller —
`GET /v1/gate`, the apply queue, the PR comment, the merge webhook. The
verdict is the conjunction of five checks:

| Check | Fails when | Where |
|---|---|---|
| Freshness | the current head no longer matches the plan's head | `handlers.go:300` |
| Policy | a Rego rule denies the plan | `handlers.go:330` |
| Approvals | fewer than required approvals are bound to this digest and head | `handlers.go:352` |
| Owners | the footprint names an owner of a touched resource who has not approved | `handlers.go:367` |
| Budget | the plan breaches the stack's delta cap or the PR's total cap | `handlers.go:376` |

The stack lock is read but does not block (`handlers.go:383`). Docs staleness
and drift are **warnings**: they are reported, and they never add a
blocking reason on their own (`handlers.go:307`, `handlers.go:315`).

### How approvals bind

An approval counts only when its plan digest equals the plan's digest and
its commit SHA shares a prefix with the plan's head SHA
(`handlers.go:353`). A re-plan changes the digest, so an approval for the
previous plan does not carry over. A commit that moved invalidates the
approval too — that is the freshness check.

`--required N` raises the approval floor above the server's own minimum of
one. It can never lower it: `required_approvals=0` would make any plan
mergeable from a query string, so the server ignores it
(`handlers.go:474`).

### How the owner gate turns on

The owner requirement comes from the footprint: a `CODEOWNERS` file and a
`.terrasuite/owners.yml` manifest, read from
the footprint manifest reader. A repository with no
footprint has no owner requirement and the check passes — adopting the
manifest is what turns it on, not upgrading the daemon
(the owners reader).

---

## The policy catalog is rules, not binaries

The platform does not run checkov or tfsec. It ships a catalog of their
checks translated into two things: Rego modules the OPA engine evaluates
on the plan JSON, and a data catalog of assertions the shipped
`assertions.rego` interprets.

The policy catalog holds 1,395 rows — 1,122 from checkov,
273 from tfsec. **584** of them are translated into enforced assertions.
The other 811 are `catalog` mode: listed, toggleable, and with no
assertion behind them (the catalog loader). A
catalog-mode row appearing in a report does not mean a rule fired.

A **policy pack** is a severity floor applied on top of the baseline:
`baseline` (no floor), `startup` (`critical`), `soc2` (`high`), `cis`
(`medium`) — the policies API. The floor flips
`on_missing: "pass"` atoms to `fail` for checks at or above that
severity, so a pack widens the enforced set. Every enforceable check is
on by default (`policyDefaultEnabled`, `policies.go:36`).

### A local scan is a subset of the gate

`terrasuite scan` evaluates the Rego bundles locally. It does **not**
run the 584 catalog assertions: `input.checks` is server state, and the
daemon assembles it (the policy engine). The
local engine has no catalog, so `assertions.rego` has nothing to
interpret and the catalog contributes nothing.

Two paths run the full set:

- the gate itself, and
- `terrasuite scan -remote`, which evaluates through the core's
  `/v1/policy/eval` and therefore also sees the org's customer policies
  and the enabled catalog.

Use the local scan for a quick pre-commit signal. Use the gate, or
`policy eval`, for the answer you are going to rely on.

### The gate's policy input does not carry `env`

The merge gate evaluates the plan artifact, the action counts and the
repo (the gate handler). The input document has
no `env` and no `cost`, so the environment-scoped rules — SAF-001,
SAF-003, MOD-002 — do not fire on the gate path. They fire where the
caller supplies the environment: `terrasuite scan ... -env prod`, and
`terrasuite policy eval` with `env` set in the input document. When a
rule you rely on matters, check it in the path you are actually using.

---

## The workflow

### 1. Produce the plan

```bash
tofu plan -out=plan.tfplan
tofu show -json plan.tfplan > plan.json
```

`plan.json` is the `tofu show -json` document. Everything downstream
reads that shape.

### 2. Ingest it

```bash
terrasuite stacks ingest acme/platform:prod --file plan.json
```

The stack id is `owner/repo:env`. The verb reads stdin when `--file` is
omitted: `cat plan.json | terrasuite stacks ingest acme/platform:prod`.

### 3. Find the plan id

```bash
terrasuite plans list --stack acme/platform:prod --limit 5
terrasuite plans show <plan-id>
terrasuite plans changes <plan-id>
```

`plans changes` lists the managed-resource changes in the stored
artifact. Use it to see what the plan actually touches.

### 4. Ask the gate

```bash
terrasuite gate <plan-id>
terrasuite gate <plan-id> --head <sha>
terrasuite gate <plan-id> --required 2
```

Output:

```
gate: BLOCK
  policy:   FAIL
  approvals: 0/1
  budget:   ok
  stale:    ok
  reason: policy denied
  reason: approvals stale or insufficient
```

Exit code is `3` when the verdict is BLOCK, `0` when it passes. `2` is a
usage error, `1` a runtime error — neither is a verdict.

### 5. Read the reasons

The CLI prints the summary, not the per-rule list. The violations behind
`reason: policy denied` are in the `policy_violations` array of the
`GET /v1/gate` JSON. The same engine answers them through the eval
verb, which takes a `policy.Input` document — `plan`, `actions`, `repo`,
and `env` if the rule needs it:

```bash
terrasuite policy eval --file input.json
```

That returns `passed`, `violations` (each with `rule`, `message`,
`severity`, `resource`) and `checked` — the number of rules evaluated.

To see the rules themselves and whether they are on:

```bash
terrasuite policy list
```

### 6. Fix and re-check

A new plan is a new digest, so ingest and gate again. The gate is
evaluated against a stored plan, not against your working tree.

---

## Handling a failure

### Policy denied

Fix the configuration. Do not work around it.

- Do not disable the rule. `terrasuite policy disable <id>` changes what
  every stack's gate enforces, and it is a decision, not a fix.
- Do not re-plan to dodge a rule. A rule that reads `input.actions` sees
  the actions of the plan you gave it.
- Do not edit the rule to fit the plan.

If a rule is genuinely wrong, that is a policy change: write the Rego,
test it, then save it.

```bash
terrasuite policy test <id> --file rule.rego --input-file input.json
terrasuite policy add <id> --file rule.rego --title "..." --severity high
```

`policy add` is administrative — it changes the gate for every stack in
the installation. Confirm with a human before running it.

### Budget failed

```bash
terrasuite budget get acme/platform:prod
terrasuite pr-budget get acme/platform
```

Two caps exist. The **stage cap** (`budget get`) is a per-stack monthly
delta. The **PR cap** (`pr-budget get`) is a total for one pull request
and is the extra headroom the gate allows one PR beyond the stage delta.

Read the budget message before changing anything:

```bash
terrasuite budget set acme/platform:prod <max-delta> [max-total]
terrasuite pr-budget set acme/platform <pr> <max-total>
```

**Do not raise a budget to make a gate pass.** The cap is a decision
about money, and the person who set it is the person who changes it. The
gate's job is to fail; the budget is what it fails against. Report the
numbers and let a human decide.

The correct automated response to a budget failure is to make the plan
cheaper, then re-price and re-gate:

```bash
terrasuite estimate plan.json
terrasuite estimate -hcl ./infra
```

`estimate` prices against the Postgres catalog and needs
`DB_HOST`/`DB_PORT`/`DB_USER`/`DB_PASSWORD`/`DB_NAME`. It is a separate
tool from the gate; the gate does not price, and a plan with no price is
not a budget failure.

### Approvals or owners missing

```bash
terrasuite timeline --action plan.approved --limit 20
```

An approval is a human act, bound to an identity, a head SHA and a plan
digest. The command that records one exists:

```bash
terrasuite approve <plan-id> <approver> <commit-sha>
```

**Do not run it.** An agent that approves its own plan makes the gate
meaningless — the check exists to answer "did someone other than the
author look at this?". Report which approver the gate is waiting for and
stop.

### Stale

`reason: plan is stale: head moved` means the commit moved after the
plan was made. Re-plan, re-ingest, re-gate. A stale approval does not
become valid again.

---

## What the gate does not decide

- **It does not decide whether the design is right.** It applies rules. A
  plan that breaks no rule passes, including a wrong one.
- **It does not see what is missing.** A resource absent from both the
  plan and the configuration is invisible to it.
- **It does not run, price or apply anything.** The gate reads a stored
  plan artifact. Running Terraform is a separate tool; pricing is
  `terrasuite estimate`; applying is `terrasuite apply enqueue`, which
  re-evaluates the gate server-side and refuses a plan that does not
  pass.
- **It does not compare the cloud to the plan.** That is drift — see the
  `terrasuite-drift` skill.
- **It does not prove the review was a good review.** It proves an
  approval is bound to this digest and this head. Who reviewed well is
  not a machine question.
- **It does not enforce the environment-scoped rules on the gate path.**
  See the section above; use `terrasuite scan` for those.
- **It does not apply.** Applying is a separate action with its own gate
  check, and it is a human's to trigger.

---

## Never

- Never run `terrasuite apply enqueue`. Applying is a human action. The
  server re-checks the gate before it queues, so the agent gains nothing
  by trying.
- Never run `terrasuite approve`. Not for your own plan, not for a
  teammate's, not "to unblock the test".
- Never run `terrasuite budget set`, `terrasuite pr-budget set`,
  `terrasuite policy disable` or `terrasuite policy delete` to turn a
  BLOCK into a PASS.
- Never edit a Rego bundle or a policy row to fit a plan.
- Never claim a plan passes without a `terrasuite gate` run that exited
  `0` for that plan id.

## Conventions to follow

- One stack id per directory. The stack id is `owner/repo:env`; use the
  same one the repository's other stacks use.
- Pin every module version. `MOD-001` denies a registry module call with
  no version. See the `terrasuite-module` skill.
- Keep changes additive where a rule says so. `SAF-002` denies a plan of
  ten or more actions that deletes more than 40% of them.
- Tag resources the platform's rules expect. `SEC-005` denies a prod
  resource with no `Env` tag, in the paths that carry `env`, and
  terrainventory's tag policy reports tag violations as findings.
- Read the graph before changing a resource:
  `terrasuite graph <stack> <address> --dir down` shows what depends on
  it. `--dir up` shows what it depends on.
- Keep the plan artifact. The gate reads the stored artifact; the plan
  id is the handle.

## Verify before claiming success

Run all of these. A claim without them is a guess.

1. `terrasuite gate <plan-id>` exits `0` and prints `gate: PASS`. Exit
   `3` is a BLOCK, `2` a usage mistake, `1` a runtime failure — none of
   them is a pass.
2. The plan id in the output is the plan you just ingested, not an older
   one. `terrasuite plans list --stack <stack>` shows what is there.
3. The head you gated on is the commit under review:
   `terrasuite plans show <plan-id>` and compare `head_sha`.
4. `terrasuite policy eval --file input.json` reports the violations you
   expect — zero for a clean plan, and the same rules the gate ran.
5. `terrasuite scan plan -strict plan.json` exits `0` locally, so the
   same plan is clean in the path that carries `env`. Flags go before
   the file: `scan plan` stops parsing flags at the first non-flag
   argument, so `scan plan plan.json -strict` is a usage error. This
   local scan is the Rego bundles only — the catalog assertions run in
   the gate, so a clean local scan is not a clean gate.
6. The price is unchanged by your edit, or you have said so:
   `terrasuite estimate plan.json`.
7. If you touched a module version, the pin rule still holds:
   `terrasuite policy eval --file input.json` reports no `MOD-001`
   violation for it. `terrasuite policy list` lists the catalog, not the
   bundle rules, so it is not the check for a pin.
