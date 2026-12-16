---
name: terrasuite-module
description: Author and review Terraform modules for the TerraSuite module registry and catalog — the directory layout the scanner indexes, the namespace/name/provider identity, semver versioning and pinning, the MOD-001 and MOD-002 rules, and what the registry expects of a published module. Use when writing a module, preparing one for the catalog, reviewing a module change, or answering why a module call was denied.
metadata:
  version: 1.0.0
---

# TerraSuite modules

A module in this platform is a **directory holding at least one `.tf`
file**. That is the whole definition. The scanner walks a repository and
every such directory becomes a module
(the module scanner). There is no marker file and
no manifest.

The same rule decides what the catalog's folder picker offers, because
both sides call `scan.ModuleFolders`
(the folder scanner). A folder the picker can name
is a folder the scanner will index.

---

## What the scanner will and will not index

Skipped, always (the scanner):

```
.git   .terraform   .terragraph   vendor   node_modules
```

Any directory whose name starts with `.` is skipped too, and the walk is
capped at 16 levels of nesting. `.tf.json` files do not count — only
`.tf`.

A directory that does not parse contributes nothing rather than failing
the walk. One broken file does not cost the repository its other
modules — but it does cost that directory its module row.

---

## Identity

A registry module is `namespace/name/provider` — exactly three
slash-separated segments (the upgrade checker).

```hcl
module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "6.7.3"
}
```

Anything else is not a registry module:

| Source form | Example | Registry module? |
|---|---|---|
| `namespace/name/provider` | `terraform-aws-modules/vpc/aws` | yes |
| local | `./modules/vpc`, `../shared/vpc` | no |
| git | `git::https://…?ref=v1.2.3` | no |
| http | `https://example.com/vpc.zip` | no |

`namespace` is the GitHub organization and `name` is the repository, for
the org-private registry (the module registry).

---

## Versioning

A published version is a **semver git tag on the module's repository**.
`major.minor.patch`, exactly — a partial version such as `v1` is not a
release and is skipped
(the module registry).

- `v1.2.3` and `1.2.3` are different tags that publish the same version.
  The download URL carries the tag, not the normalized version, so the
  tag is the artifact.
- Prerelease and build metadata are accepted and normalized away
  (`1.2.3-rc.1` publishes as `1.2.3`).
- Versions list newest first.

A tag published after a release is immutable. Fixing a broken module
means a new version, not a moved tag.

---

## The two rules that deny a module call

### MOD-001 — a registry module must pin a version

An unpinned call resolves whatever the registry calls latest at init
time, so today's plan and tomorrow's are different programs
(`terragraph/policies/modules.rego:54`).

```hcl
version = "6.7.3"   # exact pin
```

A bare version string is an exact pin, not a range.

MOD-001 does not apply to local, git or http sources — those carry their
own reference.

### MOD-002 — prod stacks may only use allowlisted namespaces

On a prod stack, a registry module's namespace must be in the baseline
allowlist (`terragraph/policies/modules.rego:94`):

```
terraform-aws-modules   aws-ia   cloudposse   hashicorp
```

Two ways out, and both are an operator's decision, not an agent's:

- **Widen** — drop a `flags.rego` in `POLICY_DIR` with
  `package terragraph.flags` and
  `module_namespaces := {"your-org"}`. It is read as
  `data.terragraph.flags.module_namespaces`.
- **Lift** — `allow_unverified_modules := true` in the same document.
  It lifts the rule entirely.

Your own org's namespace is deliberately absent from the baseline: an org
that wants its own modules on prod says so once, in its own overlay.

**MOD-002 keys on `input.env == "prod"`, and the merge gate's policy
input carries no `env`** (the gate handler). It
fires in the scan path (`terrasuite scan ... -env prod`) and in
`terrasuite policy eval` with `env` set in the input document. Run the
scan with the environment to see it.

---

## What the registry serves

The org-private registry speaks the Terraform `modules.v1` protocol
(the module registry):

```
GET /.well-known/terraform.json
GET /v1/modules/{namespace}/{name}/{provider}/versions
GET /v1/modules/{namespace}/{name}/{provider}/{version}
GET /v1/modules/{namespace}/{name}/{provider}/{version}/download
```

The discovery document is deliberately ungated. Every data endpoint runs
authentication first — a fetch spends the installation's GitHub
credential, so an unauthenticated request never gets that far.

`terraform login` writes a credentials block with `token = "tg_…"`. In CI
the token is an environment variable: `TF_TOKEN_terragraph_example_com`,
with the dots in the hostname replaced by underscores.

---

## Registering a module in the catalog

1. The repository must be visible to the connected GitHub account.
2. The scanner must have indexed it:

   ```bash
   terrasuite repos list
   terrasuite repos scan acme/platform
   terrasuite repos status
   terrasuite repos scan --all
   ```

3. The folders the catalog can offer:

   ```bash
   terrasuite repos folders acme/platform
   ```

   The repository root is not offered as a folder — registering the root
   is what plain `owner/name` already means. A human picks the folders
   that become catalog modules; the agent can propose the list.

4. The module needs a README. The catalog serves the README from its
   local mirror, falling back to the registry's own copy, and to an
   empty string if neither is reachable
   (the catalog API). A module with no README gets an
   empty one, so ship one. Generate it:

   ```bash
   terrasuite docs run -dir modules/vpc -out README.md
   ```

   `terrasuite docs sweep` checks freshness across a multi-repo config
   and can open refresh PRs; `terrasuite docs watch` re-checks on
   `plan.completed` and `state.changed` events. A stale README is a
   **warning** at the gate, not a block — unless a team writes its own
   rule against it.

---

## The review bar

What the platform enforces, and what a reviewer will ask.

**Enforced by the gate:**

- Every registry module call pins a version. (MOD-001)
- Every variable that a module declares is read by the scanner into the
  catalog row — a variable with no `type` and no `description` shows up
  empty in the catalog (the module scanner).
- A variable with no `default` is a required input, and the catalog's
  input table says so.

**Expected in review:**

- The directory holds one module. A directory with two unrelated modules
  produces one catalog row that describes only part of the code.
- The module does what its name says, and the README says what it does
  not do.
- The interface is the smallest one that works. Every variable is
  something a consumer has to decide, and a variable with a default
  nobody overrides is a variable the module should not have.
- Outputs are described, not just named.
- A version bump is a new tag, not a moved one.

**What the platform will not tell you:** whether the module is the right
abstraction, whether the variables are the right set, or whether a
consumer will understand it. A README that states what the module does
and what it does not do is the only thing standing in for that.

## Conventions to follow

- One module per directory, and the directory name says what the module
  is. The directory *is* the module.
- Pin every version. `version = "x.y.z"` on every registry call, and a
  new tag for every release.
- Keep the module's directory free of state, plan files, `.terraform/`
  and credentials. The scanner skips the tool directories, but they are
  still in the repository.
- Describe every variable and output. The catalog row is built from
  those descriptions.
- No `provider` block in a reusable module. Provider configuration
  belongs to the root.
- Check what consumes the module before you change it. A version bump is
  a breaking change for anyone who pinned the old one:
  `terrasuite query --type "aws_*" --stack <stack>` shows the resources
  in the estate, and `terrasuite graph <stack> <address> --dir up` shows
  what depends on one.
- A module with a computed default is not literal-only, so `hcl` scan
  mode will not cover it. Use a real plan for those.

---

## Checking a module change

```bash
terrasuite scan hcl -dir modules/vpc -strict
```

`hcl` mode synthesises a plan from literal-only HCL and evaluates it
before a plan exists. Three limits, all by design
(the HCL scanner):

- Only literal attribute values make it in. A value behind a reference or
  a function call is omitted and counted as unknown, so it can never
  produce a false positive — and a module with a computed default is
  not literal-only, so it is not covered.
- Every resource is a `create`. Delete and replace rules cannot fire.
- The synthetic document has no `configuration` section, so
  `configuration.root_module.module_calls` is absent — **MOD-001 and
  MOD-002 do not fire in `hcl` mode.** They read the module calls
  (`terragraph/policies/modules.rego:36`), and only a real plan has
  them. Check a pin with a plan or at the gate, not with `hcl` mode.

**A local scan is a subset of the gate.** The catalog assertions need
`input.checks`, and the daemon assembles that — the local engine has no
catalog, so `assertions.rego` has nothing to interpret. To run the full
set, use `terrasuite scan -remote` (evaluates through the core's
`/v1/policy/eval`, and therefore also sees the org's customer policies)
or ask the gate directly.

With a real plan:

```bash
terrasuite scan plan -strict -repo acme/platform -env prod plan.json
```

**Flags come before the file.** `scan plan` parses flags with Go's `flag`
package, which stops at the first non-flag argument, so
`scan plan plan.json -strict` reads `-strict` as a stray argument and
exits `2` on a usage error. The same rule applies to
`inventory explain` — flags first, reference last.

Flags: `-policies DIR` (the bundle directory; the default resolution is
the flag, then `$TERRASCAN_POLICIES`, then `./policies`, then
`../../terragraph/policies`), `-repo`, `-env`, `-strict`, `-format
text|json|md`, `-core`, `-token`, `-timeout`, `-v`.

**Pass `-policies` or set `TERRASCAN_POLICIES` explicitly.** The default
resolution is relative to the working directory, and a bundle that
resolves to a directory with no `.rego` files is an error, not a clean
scan (the HCL scanner).

`-strict` makes findings exit `3`. Without it the scan prints its
findings and exits `0` — a scan with violations is not a failure unless
you ask for it to be.

Other reads:

```bash
terrasuite policy list
terrasuite query --type "aws_*" --stack acme/platform:prod
terrasuite estimate -hcl modules/vpc
```

---

## Version bumps

The platform detects registry modules pinned behind the resolver's
latest and can open a version-bump PR that rewrites the
`version = "<current>"` line in place, leaving the rest of the file
byte-identical (the upgrade checker).

Known limits of that rewrite, which decide whether it works on your
file:

- The `source` and `version` assignments must each sit on their own
  line and use double quotes.
- The block is closed by brace counting, excluding strings and comments.
- The version line must pin exactly the version the platform expects.

A file styled differently is **skipped and reported**, never guessed. If
the bump did not happen, the module is still on the old version and the
gate still sees the old pin. That is the failure mode to check for.

---

## Never

- Never move or delete a published tag. Publish a new version instead.
- Never widen the MOD-002 allowlist or set `allow_unverified_modules`
  to make a plan pass. That is an operator's decision about which
  namespaces may reach production.
- Never unpin a module to "let it resolve". That is MOD-001's whole
  point.
- Never register a module folder the scanner would not index. The
  picker and the scanner share one rule, so a mismatch is a registration
  that never populates.
- Never claim a module is publishable without running the scan.

## Verify before claiming success

1. `terrasuite scan hcl -dir <module-dir> -strict` exits `0`, or exits
   `3` and you have quoted the findings. This mode does not check module
   pins — the pin check is the plan or the gate.
2. `terrasuite scan plan -strict -env prod plan.json` exits `0`. This
   is the path that carries `env` and the module calls, so it is the
   path that fires MOD-001 and MOD-002.
3. `terrasuite repos folders <owner/name>` lists the module's directory.
4. `terrasuite docs run -dir <module-dir>` produces a README with the
   module's inputs and outputs in it.
5. Every `source` line in the module's consumers has a `version` line
   next to it. `terrasuite policy eval --file input.json` reports no
   `MOD-001` violation — `terrasuite policy list` lists the catalog,
   not the bundle rules, so it is not the check for a pin.
6. If you changed a version, the tag exists and the plan resolves it:
   `tofu init` in the consuming root, then re-scan.
