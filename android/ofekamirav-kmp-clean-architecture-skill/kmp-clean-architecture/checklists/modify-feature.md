# Modify Feature Checklist

For ANY change to an existing feature — bugfix, new behavior, refactor that alters contracts. Never hand-edit a feature without updating its spec.

## Phase 0 — Read the spec first
- [ ] Open `.claude/docs/<feature>/spec.md` — this is the source of truth for intended behavior
- [ ] No spec exists? STOP: write one first from the current behavior (`templates/feature-spec.md`), commit it, then proceed
- [ ] Confirm the requested change against Goals / Non-goals — if it contradicts a Non-goal or a Design Decision, surface that to the developer before coding

## Phase 1 — Update the spec
- [ ] Add/edit the affected GIVEN/WHEN/THEN requirements
- [ ] New tradeoff taken? Add a row to the Design Decisions table (Decision | Rationale | Rejected alternatives)
- [ ] Bump **Version** (patch = clarification, minor = new requirement, major = changed/removed behavior)
- [ ] Update **Modified** date, add a **Changelog** entry

## Phase 2 — Make the change in code
- [ ] Follow the layer order: domain → data → features → presentation (same as `checklists/new-feature.md`)
- [ ] Schema change? Add a `.sqm` migration (`templates/sqldelight.kt.md`) — never edit the `.sq` table in place without one
- [ ] New operation? Extend the feature's `<Feature>Operation` enum + error mapper messages
- [ ] Contract change on repository/use case? Update every caller — including iOS Swift wrappers

## Phase 3 — Verify
- [ ] Each changed requirement has a passing test that exercises its GIVEN/WHEN/THEN
- [ ] Build Android + iOS — no errors
- [ ] Run the Red Flags list from `checklists/new-feature.md`

## Phase 4 — Commit
- [ ] Spec update and code change land in the SAME commit/PR
- [ ] Commit message references the spec version (e.g. `matches: allow rename (spec 1.2.0)`)

## Red Flags — STOP
- Code change with no spec diff in the same PR → drift; go back to Phase 1
- Spec says "Non-goal" but the change implements it → decision needed by the developer, not the agent
- Version bumped but no changelog entry (or vice versa) → fix before commit
