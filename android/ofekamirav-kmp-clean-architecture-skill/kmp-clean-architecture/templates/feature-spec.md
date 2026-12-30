# Feature Spec Template

**Location:** `.claude/docs/<feature>/spec.md` — OUTSIDE the feature's source tree, versioned in git.

The spec is the contract for a feature. It is written BEFORE the code (see `checklists/new-feature.md`) and updated with EVERY change to the feature (see `checklists/modify-feature.md`). Code and spec must never drift: if the code changes behavior, the spec gets a version bump + changelog entry in the same commit.

## Template

```markdown
# <Feature> Spec

| | |
|---|---|
| **Version** | 1.0.0 |
| **Status** | Draft \| Approved \| Implemented \| Deprecated |
| **Created** | <YYYY-MM-DD> |
| **Modified** | <YYYY-MM-DD> |

## Goals

- <What this feature must do, one bullet per user-visible outcome>

## Non-goals

- <Explicitly out of scope — prevents scope creep and "while I'm here" edits>

## Design Decisions

| Decision | Rationale | Rejected alternatives |
|---|---|---|
| Offline-first with `sync_state` columns | Usable without network; optimistic writes | Online-first (blocks UX on network); hybrid TTL cache (stale reads unacceptable here) |
| <Entity> owns `updatedAt` for conflict resolution | Last-write-wins needs a comparable stamp | Vector clocks (overkill for single-user data) |

## Requirements

### R1 — <short name>

- **GIVEN** <precondition / state>
- **WHEN** <action / event>
- **THEN** <observable outcome>

### R2 — <short name>

- **GIVEN** a signed-in user with no network
- **WHEN** they create a <Entity>
- **THEN** the item appears immediately with `PENDING_CREATE`, and syncs when network returns

## Changelog

| Version | Date | Change |
|---|---|---|
| 1.0.0 | <YYYY-MM-DD> | Initial spec |
```

## Rules

1. **One spec per feature**, at `.claude/docs/<feature>/spec.md`. Never inside `shared/src/`.
2. **Semver-ish versioning:** patch = clarification, minor = new requirement, major = changed/removed behavior.
3. **Requirements are GIVEN/WHEN/THEN** — testable, each maps to at least one unit/UI test.
4. **Design Decisions table records the "why"** — including what was rejected, so the next agent doesn't re-litigate.
5. **Every code change to the feature = version bump + changelog entry** in the same commit (`checklists/modify-feature.md`).
