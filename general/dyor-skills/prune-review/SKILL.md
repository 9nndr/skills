---
name: prune-review
description: Conducts a structured post-release codebase prune review ("build, build, build, release, prune") after a heavy development push. Bucketizes where non-test LOC lives, measures recent growth by subsystem, audits bundled ML/media assets and disabled feature flags, runs top-level + member-method reachability and duplication scans, and executes a verified 3-PR prune plan (zero-risk dead code, small shared helpers, architectural consolidations) with full multi-platform compile and test gates. Use when the codebase has grown rapidly, after shipping a big feature push, or when looking for both big wins and accumulated little wins to shrink and simplify shared code.
version: 1.0.0
---

# Skill: Prune Review (`build -> build -> build -> release -> prune`)

## Purpose

In fast agentic development, the classic *red -> green -> refactor* cadence often becomes **build -> build -> build -> release -> prune**. Rapid iteration leaves behind superseded heuristic fallbacks, disabled feature flags, retired-but-compiled modules, copy-pasted service/UI glue, and inverted cross-feature imports.

This skill runs a disciplined, measurement-backed pruning pass that finds both **big architectural wins** and **accumulated small wins** without breaking persisted user data or live behavior.

---

## Phase 1: Measure & Bucketize (Read-Only)

Before proposing a single deletion, establish hard numbers with a read-only script (never guess LOC or percentages):

1. **Total non-test LOC & source-set breakdown** (e.g., `commonMain`, `androidMain`, `iosMain` for KMP, or `src/` by language/target).
2. **Top 20 semantic buckets** (% of non-test LOC per feature/module, platform bridges, ML/math layer, shared UI, networking/backend).
   - Highlight the top ~8 buckets that account for 70%+ of the codebase so the user immediately sees where weight actually lives.
3. **Growth delta since the last release or prune** (`git diff --stat <baseline-tag-or-commit>..HEAD` grouped by bucket, plus the top 15 largest/fastest-growing files).
4. **Asset & ML model inventory:**
   - Find bundled weights and large assets (`.tflite`, `.mlmodel`, `.mlpackage`, `.mlmodelc`, `.onnx`, `.task`, `.bin`, large media).
   - Also scan source code for **inline/Base64-embedded weights** (e.g., `WEIGHTS_B64`, `decodeFp16Base64`, static byte arrays) and OS-native ML APIs (`PoseDetection`, `VNDetectHumanBodyPoseRequest`, etc.) — file-extension scans alone miss embedded tiny models.
   - Verify whether each model/asset still plays an active runtime role.

---

## Phase 2: Automated Dead-Code, Hidden-Flag & Redundancy Audit

Run targeted read-only scans across the codebase:

1. **Retired / unregistered modules:** Compare registered routes/features/screens against all compiled packages on disk. Retired features that are no longer reachable from navigation are often the single biggest zero-risk win.
2. **Disabled feature flags & `@Deprecated` code:**
   - Search for `const val .*= false`, `if (false)`, `@Deprecated`, and `ComingSoon` / placeholder stubs.
   - Trace every state variable and helper that only exists to serve a disabled flag.
3. **Two-level reachability analysis (top-level AND member methods):**
   - **Top-level BFS** from entry points outside each large file (>1,000 LOC) to catch unreachable helpers and dead helper chains.
   - **Member-method audit** inside large classes/data classes/objects — top-level scans miss dead methods on live classes, especially **mutually-referencing dead pairs** (e.g., method A only called by method B, both with zero external callers).
   - Always check **all platform source sets** (`androidMain`, `iosMain`, `jvmMain`, etc.) before marking a symbol dead, not just `commonMain`.
4. **Duplication & inverted-ownership scan:**
   - Copy-pasted HTTP/API error decoders, date/time formatters, state-persistence wrappers (`persist(...)`), and background worker queues.
   - Forked UI components (e.g., two timers or two video players sharing progress rings, alert dialogs, pinch-zoom math, or photo-library export).
   - **Inverted cross-feature imports** (e.g., Feature B and Feature C importing a dialog or viewport from Feature A) — strong signal that the component belongs in a shared package.

---

## Phase 3: Present Report & Get Approval

Present a concise report (or Markdown artifact for large audits) containing:
- **Baseline LOC & Top-20 Bucket Table** (with % of codebase and active-model summary).
- **Prioritized 3-PR Prune Plan** with estimated LOC savings:
  - **PR 1 — Zero-Risk Dead & Retired Code:** Retired modules, disabled feature flags, unreachable functions/classes, unused assets.
  - **PR 2 — Shared Small Helpers & Service/UI Deduplication:** Unified error decoders, date/state helpers, small duplicated composables/components.
  - **PR 3 — Architectural Consolidations:** Merging forked engines (timers, queues, video viewports), breaking inverted cross-feature imports, extracting reusable components.
- **Explicit confirmation items:** Call out any *hidden or partially built* feature (e.g., an unlinked screen or future feature) and ask the user to confirm deletion before touching it.

---

## Phase 4: Execute, Verify & Report

Execute approved PRs one at a time, keeping every commit atomic and easy to review or revert:

### Safety Rules (Learned the Hard Way)
- **Preserve persisted data & wipe lists:** Never delete persisted storage keys (`spark-data-*`, preferences keys) or retired-ID lists used by "Clear All Data" / migrations.
- **Check sibling annotations & comments when deleting:** Removing a class or function can leave a stray `@Serializable` or unclosed `/**` comment attached to the next declaration.
- **Keep test coverage honest:** When deleting a dead production wrapper, migrate valuable test assertions to the active replacement API rather than blindly deleting the test.
- **Multi-platform verification gate after EVERY PR:**
  - Run full unit tests AND compile every target platform (for KMP: e.g., `:shared:testAndroidHostTest` AND `:shared:compileKotlinIosSimulatorArm64`).
  - Never commit or push a PR until all targets compile and tests pass.

### Final Summary
After all approved PRs are verified and pushed, report:
- **Before / After non-test LOC** and exact **net LOC & % reduction**.
- **Commit list** (one line per PR with key deletions and new shared components).
- **Updated bucket highlights** and any remaining large files that are genuinely active (so the user knows what *isn't* fat).
