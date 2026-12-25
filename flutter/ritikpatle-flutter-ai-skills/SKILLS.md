# Project Rules — Checklist

Quick-reference version of [CLAUDE.md](CLAUDE.md), [GEMINI.md](GEMINI.md) and the Cursor rules in
[`.cursor/rules/`](.cursor/rules/) (same rules, same order; keep them all in sync).

> **Branch scope**: `CLAUDE.md`, `GEMINI.md`, `SKILLS.md`, `.claude/`, `.gemini/` and `.cursor/` stay
> on development branches — never on `staging`, `production` or `main`.

**What every app gets**

- [ ] **1. App essentials**: maintenance, updates, offline gate or offline cache, localization,
      back-to-exit, legal links, account deletion, permissions, crash reporting — where they apply.
- [ ] **2. Start-up**: one launch screen, short splash, launch gate (maintenance / forced / optional
      update) before the app opens; onboarding on first launch; Back never returns to start-up.
- [ ] **3. Secure sign-in**: OAuth 2, tokens in secure storage, rotated refresh token saved with the
      access token, refresh before expiry, single refresh via a separate client, requests queued;
      expired refresh token → clear all user data and caches, keep device settings, back to login.
- [ ] **4. Lenient data**: nullable DTOs, defaults in `toEntity()`, unknown counts hidden (not 0),
      existing backend data wins; extend an existing endpoint with query params before adding one.
- [ ] **5. Resilient screens**: each section loads and fails on its own; no whole-page error, red
      screen or null crash from one missing value.
- [ ] **6. Pagination**: every API list pages, loads ahead, de-duplicates, keeps items on a failed page.
- [ ] **7. Localization, theming, accessibility**: no hardcoded text or colours; light and dark;
      labels, tap targets, text scaling, reduced motion.

**How the code is built**

- [ ] **8. Strict MVVM**: View → ViewModel → UseCase → Repository → DataSource; no IO in widgets.
- [ ] **9. Modular, low coupling**: features → shared → core, no cycles; features talk via routes,
      use cases, interfaces and app-wide streams; adding/removing a feature touches only its folder
      and the composition root.
- [ ] **10. Single source of truth**: one owner per fact; derive, don't copy; where copies must
      exist, name the winner, mark the copies, sync them regularly; never hand-edit generated files.
- [ ] **11. Folder shape**: `data/ domain/ presentation/{pages,widgets,view_models,shimmers,
      sheets_n_dialogs}`; one public class per file; `shared/` only for 2+ features.
- [ ] **12. No unnecessary libraries**: ask first, recommend one.
- [ ] **13. Comments**: only the non-obvious "why".
- [ ] **14. Skills**: open the matching skill and do its "Look first" step.

**How it ships**

- [ ] **15. Patchable**: Dart and (Flutter 3.50.2+ releases) assets in a patch; flag native files, new
      font families and old releases as store releases.
- [ ] **16. Security**: hooks active, no `--no-verify`, no secrets or `.vscode/` in git.
      Debug tooling (net_inspector, Alice, loggers) only from dev/staging entry points; absent from production.
- [ ] **17. Tests**: after the feature/fix works; regression tests fail without the fix.

**How the assistant works with the team**

- [ ] **18. Git**: never commit or push unless asked in that turn; no AI co-author trailers.
- [ ] **19. No self-verify by running the app**: report what was done; the user checks on a device.
- [ ] **20. Plain-language summary** at the end, including whether it's patchable.
- [ ] **21. README stays current** when files move or the architecture changes.
- [ ] **22. Rule conflicts**: never a silent exception — ask, recommending the standard way;
      if no one can be asked, do the standard way and flag it.

---
Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the MIT License
(see `LICENSE`).
