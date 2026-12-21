# Agentic Engineering Toolkit

A personal engineering toolkit for Kotlin, Android, Jetpack Compose and Material 3. One developer,
one agent and sixteen focused skills. The toolkit lives outside your apps. It adds no runtime
dependency to a consuming project.

**Unreleased · Apache 2.0 · Codex first**  
[Decisions](docs/decisions/0001-toolkit.md) · [Engineering baseline](docs/decisions/0002-engineering.md) · [Working agreement](workflows/delivery.md) · [Evaluation strategy](evals/README.md)

## First run

Use Python 3.9+ and a POSIX shell on macOS or Linux. Keep this directory in a stable location, for
example `~/Developer/skills`. If you have an empty Git checkout, copy the contents including
dotfiles into it. The source archive excludes Git metadata.

Run these from the toolkit root. No network or credentials are needed for the checks.

```sh
sh scripts/check.sh
sh install.sh
```

The second command **only previews** the links. For a small trial choose two skills. For the
complete collection omit their names.

```sh
sh install.sh kotlin-concurrency review-changes --apply
sh install.sh --apply
```

Restart the coding client and try this read-only request in a familiar project.

> Use $kotlin-concurrency to review cancellation during screen recreation. Trace the owner and
> failure path. Keep correct code intact and report any missing evidence. Do not edit.

The installer creates individual absolute directory links under `~/.agents/skills/`. Read the full
checkout through the real path behind the link. If a client restricts access to parent directories,
use a standalone export instead. Conflicts at the target paths stop the batch. Check other discovery
scopes for overlapping names separately.

### Optional Codex defaults

Review [the adapter](adapters/codex/AGENTS.md) first. For users without global instructions,
`sh install.sh --instructions` previews all skills plus a link to `$CODEX_HOME/AGENTS.md` (default
`~/.codex/AGENTS.md`). Add `--apply` to install. Existing instructions are never merged or
overwritten. If you already have a file, leave it intact and selectively incorporate compatible
preferences yourself. The repository's own AGENTS.md is for toolkit maintenance.

### Stable checkout for adoption

Keep a separate, clean toolkit checkout at a stable path outside the application. Pin it to the
commit from a reviewed CalVer tag, or to a reviewed commit before the first release. Record the
commit hash. Keep everyday toolkit edits in the development checkout. Links expose uncommitted
edits on reload, so install from the pinned checkout and use one active copy of each skill name.

For an update, record the current pin and review the candidate diff, including scripts and
permission changes. Run the checks in a separate checkout at the candidate commit before moving
the stable checkout to that commit. Preview and apply any needed link changes for the selected
skills, remove retired links and reload the client. To roll back, restore the previous pin in the
same checkout, reconcile the selected links and repeat verification.

Before moving or deleting this checkout, preview and then remove its links. Include `--instructions`
if installed. Omit names for all links to this checkout.

```sh
sh uninstall.sh --instructions
sh uninstall.sh --instructions --apply
```

Only exact absolute symlinks pointing to this checkout are considered managed, including manually
made identical links. Empty parent directories remain. Uninstallation can remove stale links from
renamed skills. Avoid concurrent installation or profile changes.

### Standalone export

Export outside the checkout into a new directory whose final name matches the skill.

```sh
python3 scripts/toolkit.py export kotlin-concurrency ../dist/kotlin-concurrency
```

The result includes focused references, the agreement, license and attribution. Export is local
only. Regenerate after changes. Do not install duplicate names. Direct copying of the source skill
directory alone omits shared references.

## Choose an entry point

For a feature request start with implement-feature. For a failure start with investigate-bug. For a
review start with review-changes. Use specialists only when their decision affects the result. A
typo usually needs none.

For a first product pilot, install `kotlin-concurrency` and `review-changes` from the pinned
checkout. Start with one read-only review. Record the skill name, source path or activation evidence
shown by the client, and which references the agent read. A separate task without a skill name can
check automatic selection. Record activation as unknown when the client provides no evidence.

| Skill                                                                  | Use when                                                                                                                    |
|------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------|
| [kotlin-concurrency](skills/kotlin-concurrency/SKILL.md)               | Reviewing cancellation, stale callbacks, coroutine lifetimes, data races, or Flow and Channel delivery in Kotlin.           |
| [kotlin-api-design](skills/kotlin-api-design/SKILL.md)                 | Designing or reviewing Kotlin signatures, type boundaries, public visibility, extension receivers, or caller compatibility. |
| [compose-state-and-effects](skills/compose-state-and-effects/SKILL.md) | Diagnosing lost actions, duplicate launches, incorrect Compose state ownership, restoration, or effect restarts.            |
| [compose-component-design](skills/compose-component-design/SKILL.md)   | Designing a reusable composable, reviewing modifier placement, public parameters, optional slots or component ownership.    |
| [compose-performance](skills/compose-performance/SKILL.md)             | Diagnosing jank, unnecessary recomposition, expensive layout or drawing, or a suspected stability regression.               |
| [compose-animations](skills/compose-animations/SKILL.md)               | Choosing Compose motion APIs, coordinating transitions or fixing interruptions, gesture handoff and exit behavior.          |
| [compose-focus-navigation](skills/compose-focus-navigation/SKILL.md)   | Fixing keyboard, D-pad, remote or hardware Tab movement, focus restoration or focus traps in Compose.                       |
| [compose-ui-testing](skills/compose-ui-testing/SKILL.md)               | Writing or repairing Compose UI tests, semantics selectors, interaction assertions, screenshots or synchronization.         |
| [material3-design-system](skills/material3-design-system/SKILL.md)     | Creating or auditing Material 3 themes, semantic tokens, typography, component variants and shared visual rules.            |
| [implement-figma-design](skills/implement-figma-design/SKILL.md)       | Translating supplied Figma frames, component variants, variables or approved screenshots into real Compose UI.              |
| [review-ui-accessibility](skills/review-ui-accessibility/SKILL.md)     | Auditing Compose screens for accessibility, touch targets, contrast, text scaling, RTL or screen reader behavior.           |
| [implement-feature](skills/implement-feature/SKILL.md)                 | Delivering an approved feature across application layers, including integration, error paths and verification.              |
| [investigate-bug](skills/investigate-bug/SKILL.md)                     | Reproducing a defect, diagnosing an unexpected result or delivering a scoped regression fix.                                |
| [refactor-code](skills/refactor-code/SKILL.md)                         | Simplifying existing code, moving responsibilities or removing duplication while preserving behavior.                       |
| [review-changes](skills/review-changes/SKILL.md)                       | Reviewing a diff, branch or implementation for correctness, scope, test gaps and standards compliance.                      |
| [verify-implementation](skills/verify-implementation/SKILL.md)         | Checking readiness, verifying a fix, selecting acceptance tests or auditing evidence before completion.                     |

## Verification and boundaries

The local suite checks this repository's restricted metadata format, simple local Markdown file
links, required reference cycles, coverage of evaluation cases, install conflict handling, rollback
and standalone exports. It runs a [Python contract example](examples/request_generation.py) for
stale asynchronous responses. This models event order only. It does not test coroutine scheduling,
Android or a real product. Add compiler-backed Kotlin fixtures when a supported build environment is
available.

With the Codex CLI on PATH, optionally run `python3 -B scripts/discovery.py`. This probes the
experimental app-server skill list in an isolated profile without running a model task. Discovery
does not prove automatic selection or answer quality. Other clients are unverified. No hosted CI
result or device test is implied.

See [contributing](CONTRIBUTING.md), [unreleased changes](CHANGELOG.md), [license](LICENSE)
and [upstream research](THIRD_PARTY_NOTICES.md).
