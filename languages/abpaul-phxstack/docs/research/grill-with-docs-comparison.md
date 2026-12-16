# `grill-with-docs` comparison

## Upstream behavior

[`grill-with-docs`](https://github.com/mattpocock/skills/blob/main/skills/engineering/grill-with-docs/SKILL.md)
is a user-invoked wrapper, not a separate interviewing method. It calls
[`grilling`](https://github.com/mattpocock/skills/blob/main/skills/productivity/grilling/SKILL.md)
and [`domain-modeling`](https://github.com/mattpocock/skills/blob/main/skills/engineering/domain-modeling/SKILL.md).

The interview takes a plan or design from the user. It builds a decision tree,
asks all currently unblocked questions in each round, gives a recommendation
for every question, waits for answers, and recomputes the next frontier. It
ends only when no questions remain and the user confirms the shared
understanding. The agent is expected to inspect the environment for facts it
can obtain itself. [Source](https://github.com/mattpocock/skills/blob/main/skills/productivity/grilling/SKILL.md)

During the interview, domain modeling challenges unclear or conflicting terms,
checks them against code, and records each resolved term immediately in a
lazy-created `CONTEXT.md`. In a multi-context repository, a root
`CONTEXT-MAP.md` redirects this to per-context files. [Source](https://github.com/mattpocock/skills/blob/main/skills/engineering/domain-modeling/SKILL.md)

It offers an ADR only when a decision is hard to reverse, surprising without
context, and involves a real trade-off. ADRs are lazy-created under
`docs/adr/` and use sequential names. [Source](https://github.com/mattpocock/skills/blob/main/skills/engineering/domain-modeling/SKILL.md)

The upstream documentation describes the resulting artifacts as: resolved
terms in `CONTEXT.md`, qualifying decisions as ADRs, and all other resolved
decisions retained only in the conversation. [Source](https://github.com/mattpocock/skills/blob/main/docs/engineering/grill-with-docs.md)

## PHXStack comparison

[`phxstack-nail`](../../skills/phxstack-nail/SKILL.md) already supplies the
same core interview mechanics: inspect code first; represent unresolved
decisions as a design tree; ask the whole dependency-ready frontier in rounds;
number questions and provide a recommended answer; recompute after each round;
and obtain confirmation of a final summary. It deliberately does not plan or
act while clarifying. [Source](https://github.com/abpaul/phxstack/blob/master/skills/phxstack-nail/SKILL.md)

PHXStack has no skill that writes a `CONTEXT.md` glossary or makes ADRs while
clarifying. Its `research` skill writes a single cited Markdown findings note,
while `phxstack-document` maintains only `docs/overview.md`,
`docs/architecture.md`, and `docs/reference.md`. [Sources](https://github.com/abpaul/phxstack/blob/master/skills/research/SKILL.md), [phxstack-document](https://github.com/abpaul/phxstack/blob/master/skills/phxstack-document/SKILL.md)

The documented PHXStack path after clarification is `phxstack-plan`, which
writes a local implementation spec; the router lists primary-source research
and documentation refresh as separate workflows. [Sources](https://github.com/abpaul/phxstack/blob/master/README.md), [router](https://github.com/abpaul/phxstack/blob/master/skills/phxstack/SKILL.md)

## Precise gap

PHXStack matches the interview portion of `grill-with-docs` through
`phxstack-nail`. The upstream-only behavior is the domain-modeling paper trail:
inline, term-by-term glossary updates plus selectively-created ADRs during the
clarification session. This is distinct from research, documentation refresh,
and spec writing.
