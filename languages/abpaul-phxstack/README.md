# phxstack

`phxstack` is an agent-agnostic workflow for Elixir web applications: Phoenix,
LiveView, Ecto, Oban, OTP, and browser UI work. It keeps work local and
verifiable: clarify or grill unresolved decisions, write a spec, build the
next small step, check it, then push when the developer approves.

## Install

```bash
npx skills@latest add abpaul/phxstack --all -g
```

## Use

Start with `/phxstack <request>`. It chooses one workflow and stops when that
workflow is complete.

```text
nail → plan → build → check → push
```

Use only the steps the work needs. A clear, small fix can go straight to
`/phxstack-build`, then `/phxstack-check`.

| Command | Purpose |
|---|---|
| [`/phxstack`](./skills/phxstack/SKILL.md) | Route a phxstack request. |
| [`/phxstack-nail`](./skills/phxstack-nail/SKILL.md) | Resolve an unclear task or dependent design decisions. |
| [`/phxstack-plan`](./skills/phxstack-plan/SKILL.md) | Write a local spec with explicit non-goals. |
| [`/phxstack-build`](./skills/phxstack-build/SKILL.md) | Implement an approved local spec. |
| [`/phxstack-check`](./skills/phxstack-check/SKILL.md) | Check that the work works, matches its spec, and stays simple. |
| [`/phxstack-push`](./skills/phxstack-push/SKILL.md) | Commit and push an approved change. |
| [`/phxstack-counselors`](./skills/phxstack-counselors/SKILL.md) | Get three independent opinions for a consequential decision. |
| [`/phxstack-roast`](./skills/phxstack-roast/SKILL.md) | Pressure-test a product idea. |
| [`/phxstack-interview`](./skills/phxstack-interview/SKILL.md) | Capture product and business context. |
| [`/phxstack-simplify`](./skills/phxstack-simplify/SKILL.md) | Propose removals only. |
| [`/phxstack-document`](./skills/phxstack-document/SKILL.md) | Refresh repository documentation. |
| [`/phxstack-learn`](./skills/phxstack-learn/SKILL.md) | Record one durable lesson. |

## Elixir and UI work

For Elixir work, load only the relevant page from
[`phxstack-elixir`](./skills/phxstack-elixir/SKILL.md), then use its
[`verify.md`](./skills/phxstack-elixir/reference/verify.md) guidance to find
the project's real checks.

For browser UI, use the installed `impeccable` skill directly. phxstack does
not wrap it.

## Optional companion disciplines

These are independent skills, not another workflow: `prototype`, `research`,
`tdd`, `resolving-merge-conflicts`, `wizard`, and
[`phxstack-forward-implementation-first`](./skills/phxstack-forward-implementation-first/SKILL.md).
Use the last one alongside the active workflow when staged work or pipeline
metadata could distract from implementation and evidence.

## Apple platform skills

The repository also vendors 75 Apple-platform skills under the `apple-*`
namespace:

- 33 Prisma Labs Apple reference and implementation skills
- 23 Claude Apple category skills, with their nested modules
- 18 OpenAI iOS and macOS app-building skills
- 1 UIKit review skill

The source-qualified names prevent collisions between overlapping SwiftUI,
SwiftData, MapKit, and Liquid Glass skills.

## Naming

This package is named `PHXStack` and uses the `phxstack-*` prefix.

## License

[MIT](./LICENSE). Third-party skills and their licenses are in
[THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md).
