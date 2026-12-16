---
name: terrasuite-drift
description: Triage drift in the TerraSuite platform — read the drift rows a check recorded, understand what declared-versus-live means, tell the two drift surfaces apart, and know what the drift-revert fixer does. Use when drift is reported on a stack, when a resource differs from its configuration, or when reconciling what Terraform declares against what the cloud account holds. The agent never applies anything and never edits infrastructure.
metadata:
  version: 1.0.0
---

# TerraSuite drift

Two surfaces answer "does the cloud still match the configuration". They
answer different questions, and mixing them produces a wrong answer.

| Surface | Question | Command |
|---|---|---|
| The gate's drift check | Does the repository's current plan still match the graph the platform ingested? | `terrasuite drift <stack>` |
| terrainventory | Does what the cloud account actually holds match what was declared? | `terrasuite inventory run` |

The first compares **plan against ingested graph**. The second compares
**declared graph against live cloud**. Neither one applies anything.

---

## Surface one — the drift check

### Run it

```bash
terrasuite drift <stack> [--head SHA] [--repo owner/name]
```

This re-runs the check: it clones the repository at the ref, runs
`tofu plan` in the sandbox, and diffs the planned resources against the
stack's stored graph (the drift reconciler). It
returns the report inline.

With no `--head`, the check uses the revision the stack was **last
deployed from** — the commit of the last applied plan
(the drift handler). Not the default branch:
a stack whose environment was introduced by a merged PR has no directory
for it on the default branch yet, and a check against the wrong revision
answers a question nobody asked.

`--head` must be a commit SHA or a plain ref name. A leading dash is
refused — it would parse as a `git` option.

The check needs the `write` capability and the `terrainventory`
entitlement; reading the rows back needs `read`. On a hobby or startup
credential both answer `403` naming the plan they need.

### Read it

```bash
terrasuite drift show <stack>
```

This does **not** re-run anything. It returns the open rows the last
check recorded and no later check has resolved:

```
{"stack": "acme/platform:prod", "count": 2, "differences": [...]}
```

Each row carries `address`, `urn`, `kind` and `detected_at`. The
expected and actual attribute blobs are stored but not serialised — the
row's contract is its identity (the drift store).
So `drift show` tells you **that** a resource drifted, not **what**
changed. The check's own response does carry the values, under
`expected` and `actual` (the drift reconciler) — read
them there, or from the drift check's own output, not from the stored
rows.

### The three kinds

| Kind | Meaning | Detected when |
|---|---|---|
| `modified` | the plan would change a stored resource | the plan records an update or replace |
| `added` | the plan creates something the graph does not have | the plan records a create for an unknown address |
| `missing` | a stored resource is not in the plan | the plan records a delete for it |

Data sources are skipped on both sides — a data source refreshes by
definition, so it is never drift
(the drift reconciler).

### Three facts about the rows

1. **A failed plan is an error, never a clean result.** If the plan
   fails, the check cannot prove there is no drift, so it returns an
   error (the drift reconciler). "No differences"
   means the plan ran and matched.
2. **Each check replaces the stack's open rows.** A difference the
   latest check no longer reports is resolved
   (the drift store). The rows describe the last
   moment, not a history.
3. **Drift at the gate is a warning.** The verdict carries
   `drift_found` and the reason text, but it is not a blocking reason
   (the gate handler). It reaches Rego as
   `input.drift_found`, so a team can write its own rule and make it
   blocking for them — that rule is theirs, not the platform's.

---

## Surface two — terrainventory (declared × live)

```bash
terrasuite inventory run -provider aws -region us-east-1 -format json
terrasuite inventory explain -format json <ref>
```

`terrasuite inventory` is the tier-2 tool. It is not the same verb as
`terrasuite tally`, which is the graph's per-stack counts.

`explain` takes one reference — a stack urn, an address, an ARN, or a
`type/id` — and shows both sides, the classification, and the facts
that were compared. Flags come before the reference; `explain` parses
flags the same way the rest of the platform does, so `explain <ref>
-format json` is a usage error.

### The four classifications

| Class | Meaning |
|---|---|
| `matched` | in both, and every comparable fact agrees |
| `drifted` | in both, and at least one comparable fact disagrees |
| `orphaned` | live, declared nowhere |
| `missing` | declared and in scope, not live |

### "Declared" is the last ingested graph

The declared side is the shared `resources` and `stacks` tables
(the declared-side scanner) — what the scanner ingested, that is, the
configuration as the platform last saw it. It is not the current
repository state, and it is not the plan.

If the declared side is unavailable — missing tables, a database error —
the run degrades to `declared_available: false` plus a warning. It then
reports the live side and classifies nothing. It never reports
"everything is an orphan".

### Only a small, named set of facts can be drift

The comparer table is the entire drift contract
(the inventory reconciler):

| Resource type | Declared attribute | Live attribute |
|---|---|---|
| `aws_instance` | `instance_type` | `instance_type` |
| `aws_instance` | `instance_state` | `status` |
| `aws_db_instance` | `instance_class` | `instance_class` |
| `aws_db_instance` | `status` | `status` |
| `aws_s3_bucket` | `acl` | `acl` |

A fact counts only when **both** sides state it. When one side is
silent the cell reads `(absent)` and the row is `n/a` — never drift
(the inventory reconciler). A deep-equal over every
provider attribute would flag every field a provider adds out of band,
and a report nobody trusts gets ignored.

Tag keys are comparable when both sides are known, on the same rule.

### Orphan grace and tag policy

- `-grace D` — the orphan grace window, default `168h` (7 days).
- `-tags FILE` — the tag policy YAML.
- `-owner-tags L` — owner-of-record tag keys, tried in order. Default
  `Owner,owner,team`.
- `-strict` — `run` exits `3` when there are findings (drift, missing,
  aged-out orphans). Without it, findings print and the exit is `0`.
- `-emit` — publish `orphan.found` and `tag.violation` to the event bus.
  Needs a write token.

Orphan grace is a window, not a filter. An orphan inside the window is
still reported, labelled `within-grace`, and it is not eligible for the
destroy suggestion. Past the window it is `past-grace`. An orphan whose
creation time is unknown never satisfies a grace window — it is
reported but never emitted (the inventory reconciler).

The suggestion is the operator's call: adopt it into the configuration,
or destroy it. A destroy is a queued item with an operator's approval,
not something a fixer does.

---

## What the drift-revert fixer does

There is an automated fixer for one drift case. It sits in the drift
remediation class (`class:drift`,
the remediation automations) and it opens a
**pull request**. It never applies, and it never commits
(the remediation worker).

Its rules, in order (the drift fixer):

1. **Non-prod only.** A stack whose environment contains `prod` is
   refused — "revert is auto-eligible on non-prod only". Production
   drift goes to a human, whichever mode it would have picked.
2. **`modified` rows only.** `added` and `missing` are
   configuration-shaped: the configuration already says what it wants,
   or no longer declares it, so no attribute rewrite reverts them. They
   are deferred with the note "needs a re-apply".
3. **Scalar attributes only.** Maps and lists are skipped — they are not
   an attribute rewrite.
4. **The target is the last applied snapshot.** The `expected` blob on
   the drift row is the stored graph's attributes.
5. **Risk is always review.** The fixer's risk class is "review", so it
   opens a PR. It never applies, whatever the automation is armed to do.

Two cases the fixer declines, with the reason it gives:

- **Runtime-only drift** — someone changed a value in the console and
  the configuration still says what the last apply wrote. There is no
  HCL diff to make; every edit lands as "already correct". The fixer
  reports that only a re-apply reconciles it.
- **Not attribute-shaped** — the drift is on `added` or `missing`
  resources. Same answer: a re-apply is the reconciler.

A PR that "reverts drift" and a re-apply are different things. The
revert restores the configuration to the last applied state. The re-apply
makes the cloud match the configuration. When the two disagree, the
configuration was wrong and the re-apply is the honest fix.

---

## Never

- **Never apply.** Not `terrasuite apply enqueue`, not `tofu apply`, not
  an `aws` CLI write. A drift report is a report. The agent's job is to
  say what drifted, what it means, and what a human should decide.
- **Never delete a drifted resource.** The "destroy" side of an orphan is
  a queued item with an operator's approval. An agent that deletes
  infrastructure because a row says `missing` is the failure this whole
  platform exists to prevent.
- **Never edit the configuration to match the cloud without a human.**
  Adopting reality into the configuration is a decision about which side
  is correct. The fixer does not make it either — the fixer only
  restores the last applied state, and only on non-prod.
- **Never treat an empty drift result as proof.** A failed plan is an
  error, not a clean report. Read the exit code and the error.
- **Never use `drift show` to decide what changed.** It does not carry
  the attribute values. Read them from the check's own output, or use
  `inventory explain` for the declared-vs-live detail.
- **Never confuse `terrasuite drift` with `terrasuite inventory`.**
  One is plan against graph, the other is declared against live.

## Conventions to follow

- Report the stack id, the head SHA checked, the row count and the kinds
  before any interpretation. A drift claim without the revision it was
  measured against is not a finding.
- Read the graph before recommending anything:
  `terrasuite graph <stack> <address> --dir down` shows what depends on
  the resource; `--dir up` shows what it depends on. A resource with
  dependents is a different decision from a leaf.
- `terrasuite query --stack <stack> --limit N` lists the stack's
  resources and their monthly cost, so a drifted resource can be priced.
- Check the lock before proposing a change:
  `terrasuite lock status <stack>`. A locked stack has an apply in
  flight, and a configuration change made now lands on top of it.
- Use `terrasuite timeline --action drift.checked --limit N` to see when
  drift was last checked for a stack.
- Distinguish the three drift states explicitly in a report: **the
  configuration is wrong** (the plan would change it — `modified`),
  **the configuration no longer declares it** (`missing`), or **the
  configuration never declared it** (`added` / `orphaned`). The
  remediation is different in each case.

## Verify before claiming success

1. `terrasuite drift show <stack>` returns a `count` and the rows. The
   count is the number of open differences, and it is the number the
   latest check produced — rows the check no longer reports are
   resolved, not forgotten.
2. The check ran against the revision you think it ran against. The
   check's own response carries `stack_id`, `head_sha`, `checked_at` and
   `clean`; the rows come back from `drift show` with their own
   `detected_at`. If you passed `--head`, it is your head.
3. The check did not error. A failed plan returns an error, and
   "no drift" is only true if the plan ran and `clean` is true.
4. For a declared-vs-live claim, `terrasuite inventory explain -format
   json <ref>` shows the classification and the facts that were compared
   — including the `n/a` rows, which are the ones that are not drift.
5. Nothing was applied and nothing was written. No `apply` command ran,
   no pull request was opened, no configuration file was edited.
6. The report states which revision was checked, which surface produced
   the finding, and what a human needs to decide.
