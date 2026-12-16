# RFCs

Requests for Comments propose **constitutional** changes (schemas, compiler, eval
harness, quality rubric — see `../adr/governance.yaml`). RFC proposes; ADR records.

## Process

1. Copy `template.md` to `rfc-{NNNN}-{slug}.md` (next free number).
2. Open a PR with `Status: Draft`. Discuss.
3. On consensus, set `Status: Accepted` and add a matching Accepted ADR in `../adr/`.
4. Implement in a follow-up PR that references the ADR (satisfies E026).

Non-constitutional changes (individual atoms, graph fragments, compat data, eval
scenario content) do not need an RFC — normal PR review applies.
