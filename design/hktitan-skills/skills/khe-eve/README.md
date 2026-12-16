# khe-eve

Makes a coding agent build, change and verify projects on Vercel's eve framework the way that survives production: scaffolded by the CLI, written from the docs of the installed version, safe to run twice, closed to callers nobody chose, and proven by a real turn.

```bash
npx skills add HKTITAN/skills --skill khe-eve
```

## What it does

- `new`: scaffolds with `npx eve@latest init my-agent --non-interactive`, never by hand, then replaces the placeholder route auth.
- `add`: builds one capability (a tool, a connection, a channel, a schedule, dynamic instructions). It checks the registry before writing code, picks the slot, reads the one bundled doc page for it, and writes the approval, the idempotency key and an eval with the code.
- `verify`: runs the loop cheapest first: the gate, the typecheck, `eve info`, `eve build`, a headless `eve dev --no-ui`, one real turn over HTTP, then the evals.
- `ship`: answers ten pre-production checks from files and outputs, and says yes or no. It deploys only when you asked.
- Reads the installed eve version first, compares it with npm and says when the project is behind. It never upgrades unasked.
- Reports a turn that had no model credential as inconclusive, never as a pass.
- Ends every reply with what it could not verify.

## How it runs

![The verification loop: the gate, the typecheck, eve info and eve build need no model credential; the dev server, one real turn and the evals do, and only the turn proves the change](assets/flow.svg)

| Step | Command | Proves |
|---|---|---|
| 1 | `node scripts/eve-check.mjs . --gate` | None of 8 static faults is present; 10 more are warned about |
| 2 | `npm run typecheck` | Types (`eve build` does not check them) |
| 3 | `npm exec -- eve info --json` | eve discovers the files |
| 4 | `npm exec -- eve build` | It compiles and bundles |
| 5 | `eve dev --no-ui`, one turn over HTTP | The agent settles a turn |
| 6 | `npm exec -- eve eval --strict` | The asserted behaviour, on a live model |

## The five failures

| Name | What it is |
|---|---|
| Unmemoized | A fetch inside `defineDynamic`, outside `ctx.memo`: it runs before every model call |
| Twice-fired | A side-effecting tool with no idempotency key: a replay or a repeated call does it again |
| Open | No `approval` on a tool, every tool allowed on a connection, a route with no real authenticator |
| Hand-rolled | A scaffold, a channel or an API name written from memory |
| Unproven | "It builds" as the proof |

## When to use it

Use it when a repo has an `agent/` folder and `eve` in its `package.json`, or when you are about to start one. For Vercel deploy mechanics use `deploy-to-vercel` (Vercel), for the chat interface `khe-ui` or `ui-sdk` (Vercel). For the API itself, Vercel's own `eve` skill and the docs in `node_modules/eve/docs/` are the source; this skill holds the decisions and the proof.

## Invoke with

`/khe-eve [new <name> | add <capability> | verify | ship]`

Or in your own words: "build an eve agent", "add a tool to my agent", "my eve agent calls the API twice", "why does my defineDynamic run so often", "is this eve agent safe to deploy".

## Before and after

Before: the agent writes `agent/tools/refund.ts` from memory. Stripe is imported at the top of the file, the tool has no `approval`, the POST carries no key, and the handover says "builds clean". The first interrupted step refunds the customer twice.

After: the tool carries `approval: always()`, sends `refund:<session>:<charge>:<amount>` as its idempotency key and imports Stripe inside `execute`. An eval asserts the call parks on the approval card and never runs when denied. The handover pastes `Gate: eve-check passed`, the stream's `turn.settled`, and `Not verified:` an approved refund against live Stripe.

## Example prompts

- Build an eve agent that answers billing questions and can refund a charge.
- Add a Linear connection to my agent. Deleting an issue should need approval.
- My eve agent calls the pricing API on every step. Why does my defineDynamic run so often?
- Is this eve agent safe to deploy?

## Verify

```bash
node scripts/eve-check.mjs <project> --gate         # an eve project, or a slice with an agent/ folder
node scripts/eve-check.mjs <project> --gate --ship  # a deployed project: placeholder and dev-only auth fail too
node scripts/eve-check.mjs <project> --offline      # skip the npm version lookup
node scripts/eve-check.mjs --self-test              # the gate against its examples and pairs
node scripts/eve-check.mjs --help                   # every line
```

What it proves: no `fetch()` or `getSandbox()` in `defineDynamic` outside a memo, no definition built inside a memo, no connection policy comparing a bare tool name, no reserved `eve` name, none of the names eve 1.0 removed, no `ctx.channel.kind` comparison, no eval that asserts only `t.succeeded()`, no judge without a threshold. It warns, without failing, on a tool that looks side-effecting with no approval or no key, an open connection or route, dev-only auth, a hand-written channel the registry ships, a top-level SDK import, and a project with no evals. `placeholderAuth()` in a channel and an `auth` list of `localDev()` alone are warnings too, because the scaffold ships them as the working default; `--ship` makes both fail, and the `ship` job runs it. It prints the installed eve version beside the one this skill was written against and the latest on npm.

What it does not prove: it reads text and never typechecks, builds, starts or calls the agent. It cannot tell that a turn completes, that a key is stable or that an authenticator verifies anything. Passing is necessary, not sufficient.

## What is inside

```text
SKILL.md        the jobs, the hard rules, the steps
references/     deciding, durability, gates, verifying, shipping, staying-current, verify, review, teaching, sources
examples/       three gold slices of an eve project and a gold handover, typechecked against eve 1.7.0
teaching/       eighteen bad and good pairs, one per gate line
scripts/        eve-check.mjs, the gate
```

## Credit

eve, its CLI and its docs are Vercel's, published under Apache-2.0 at [vercel/eve](https://github.com/vercel/eve), with docs at [eve.dev/docs](https://eve.dev/docs). This skill is Harshit Khemani's reading, written against eve 1.7.0 in December 2026, not written or endorsed by Vercel. No file from eve is reproduced here.

Harshit Khemani. MIT.
