# Project Rules

These rules apply to all work in this repository, by people and AI coding assistants alike.
Follow them by default; do not wait to be reminded. The skills in `.claude/skills/` hold the
detailed how-to for each topic (index: `.claude/skills/README.md`). Gemini CLI reads this file,
Claude Code reads `CLAUDE.md`, and Cursor reads the same rules from `.cursor/rules/`.

The rules run in the order an app is built and used: what every app must have, how it starts,
signs in, loads data and shows it; then how the code is structured; then how it ships; and last,
how the assistant works with the team.

> **Branch scope**: this file, `GEMINI.md`, `SKILLS.md`, `.claude/`, `.gemini/` and `.cursor/` are
> development-only tooling. Never let them reach release branches (`staging`, `production`,
> `main`) — exclude them from every merge, cherry-pick or pull request that targets those branches.

## Part 1 — What every app gets

### 1. App essentials
Before a new app's first release, and when auditing one, check the must-have behaviours and add
those that apply: maintenance mode, forced and optional updates, an offline gate for online-only
apps (or cached content with an offline banner), localization when more than one language,
back-to-exit, privacy and legal links, account deletion, permission rationale, crash reporting.
Say in the summary which ones were skipped on purpose and why. Details:
`.claude/skills/app-essentials/`.

### 2. Start-up: splash, maintenance and updates
One native launch screen that matches the theme, then a short Flutter splash. Before the app opens,
a launch gate checks remote config: maintenance shows a full-screen message, a version below the
minimum shows a forced update, a newer version offers an optional update once. First launch goes
to onboarding; start-up screens are replaced, never reachable with Back. Details:
`.claude/skills/splash-launch-gate/`, `.claude/skills/onboarding/`.

### 3. Secure sign-in
If the app has accounts: OAuth 2 (PKCE for browser-based sign-in), access and refresh tokens only
in secure storage, a rotated refresh token saved together with the new access token, refresh
shortly before expiry, one refresh at a time from a separate HTTP client, and requests paused,
queued and replayed around a refresh. When the refresh token has expired or is revoked (and on
logout), one sign-out path clears every user-specific cache and stored data, keeps device settings
(theme, language), and replaces the navigation stack with the login screen. In-app account deletion
if users can sign up. Details:
`.claude/skills/auth-login/`.

### 4. Lenient data and API contracts
Every DTO field is nullable and parsing never throws on missing or wrong-typed values; `toEntity()`
applies the defaults. An unknown count stays null and is hidden, never shown as 0. Data sources
return DTOs only. Existing backend data wins: adapt the app to it and ask the backend only for
additions — and prefer extending an existing endpoint (query parameters such as filters,
`page`/`per_page`, `include=…`, or optional fields on an existing upsert) over a new endpoint.
Document every new parameter in the API documentation. Details:
`.claude/skills/api-contract-alignment/`, `.claude/skills/networking-api/`.

### 5. One failing part never breaks the page
Each independently loaded section of a screen (header, list, related items, ads, banners) has its
own state, its own loading placeholder shaped like what it replaces (never one shared app-wide
spinner for independent sections), and fails on its own: a fallback from what the page already
knows, an inline retry for the main content, or hidden if it's optional. A missing value or failed
call must never become a whole-page error, a red screen or a null crash. Never `!` a value that
came from the network. Users see only calm, localized copy for a failure or an empty result;
technical detail (status code, endpoint, server code, timing) goes to crash reporting only, never a
SnackBar, dialog or on-screen text. Details: `.claude/skills/ui-layout-widgets/`,
`.claude/skills/networking-api/`.

### 6. Lists are paginated
Every list that loads from an API sends `page`/`per_page`, loads the next page before the user
reaches the end, de-duplicates by id, and keeps loaded items with a retry when a later page fails.
Details: `.claude/skills/pagination/`.

### 7. Localization, theming and accessibility
Every user-facing string goes through `AppLocalizations` in every supported language. Every screen
works in light and dark mode — no hardcoded colours, only the theme palette / `ColorScheme`.
Tap targets, screen-reader labels, text scaling and reduced motion are part of "done". Details:
`.claude/skills/localization-theming/`, `.claude/skills/accessibility-inclusion/`.

## Part 2 — How the code is built

### 8. Strict MVVM layers
`View → ViewModel (Cubit) → UseCase → Repository → DataSource`. Views only show state and forward
actions; ViewModels never use `BuildContext` or a service locator; use cases do one thing and
return `Either<Failure, T>`; repositories map DTOs to entities and errors to failures; data sources
return DTOs only. Features stay independent: no importing another feature's data layer; favour
shared widgets/utilities over shared logic.

### 9. Modular and loosely coupled
Features are independent modules with a small public surface (pages, use cases, entities).
Dependencies point one way — features → `shared` → `core` — with no cycles; features reach each
other only through routes, use cases, interfaces and app-wide streams, never another feature's data
layer or ViewModels. Adding or removing a feature touches its own folder and the composition root
(routes, DI, menu entries) only. Details: `.claude/skills/modular-architecture/`.

### 10. Single source of truth
Every fact — state, data, constants, config keys and defaults, strings, theme values, business
rules — has one owner; everything else reads or derives it. Where more than one copy is genuinely
needed (cache vs server, offline data, per-platform native config, generated or mirrored files),
name the copy that wins, mark the others, and keep them in sync regularly with a script or the same
change — don't force a single source where it doesn't fit. Generated files are regenerated, never
hand-edited. Details: `.claude/skills/single-source-of-truth/`.

### 11. Segregate by folder, consistently
One public class per file (a sealed state family or a tiny private helper may share a file).
Every feature has the same shape, using only the folders it needs:
```
features/<feature>/
  data/          datasources/  models/  repositories/
  domain/        entities/  repositories/  usecases/
  presentation/
    pages/             routed pages + their main stateful content; other full pages of the feature
    widgets/           every other widget, public, with super.key
    view_models/       Cubits + their states
    shimmers/          loading skeletons
    sheets_n_dialogs/  each dialog/sheet its own widget with a static show(context, …)
```
Code used by one feature lives in that feature. `features/shared/` only for things a **second**
feature actually needs; `core/` for infrastructure (network, storage, DI, theme, routing, utils).

### 12. No unnecessary libraries
Prefer Flutter/Dart's own tools. If a package is genuinely needed, stop and ask, recommending the
single best option. Never add one unasked.

### 13. Comments: sparse and secluded
Comment only the non-obvious: a hidden constraint, a workaround, a "why". Never restate the code;
never let comments outweigh it.

### 14. Use the skills
Before a task, open the skill that matches it in `.claude/skills/` and follow its **Look first**
step to learn the project's own conventions from the code. Update a skill when a convention
changes. These rules follow rule 10 too: `CLAUDE.md` and each `SKILL.md` are the sources;
`GEMINI.md` is a copy of this file and `.cursor/rules/` is generated
(`python3 scripts/sync_cursor_rules.py`) — update them in the same change.

## Part 3 — How it ships

### 15. Keep changes patchable (when the app ships with Shorebird)
A Shorebird patch carries Dart code and, on releases built with Flutter 3.50.2 or newer, changed
Flutter assets (images, JSON, existing fonts, Material icon glyphs). Do every change in Dart (or
remote config) first. Reuse what's bundled — Material `Icons.*`, then `CupertinoIcons.*`, then
existing SVGs/images/fonts — and draw new visuals in code (`CustomPainter`); a new or changed
asset is the next step, and keeps patches small. Native files (`android/`, `ios/`, Gradle,
manifest, plist, launcher icons, native splash), a new font family or weight, a native-code
package, or any asset change on an older release always need a store release — tell the user first.
Details: `.claude/skills/shorebird-release/`.

### 16. Repository security
Activate the git hooks on every clone, never bypass them with `--no-verify`, keep secrets and
editor auto-run config (`.vscode/`) out of git, and treat any unexpected auto-run task or Gradle
command as an attack. Debug tooling — HTTP inspectors such as net_inspector or Alice, network loggers — is wired
only from the development and staging entry points, so production builds don't contain it at all.
Details: `.claude/skills/security/`, `.claude/skills/http-inspector/`.

### 17. Tests come after functionality
Write tests, but only after the feature or fix works. Don't lead with tests or block on them unless
the user asks for TDD. A regression test must fail without the fix. Widgets that can overlap
(floating players, popups, menus) get a test that the covered one stops being hit-testable while
covered and resumes after; widgets with optional fields get a test with every optional field null.
Details: `.claude/skills/testing/`.

## Part 4 — How the assistant works with the team

### 18. Git discipline
Never `git commit` or `git push` unless the user explicitly asks for it in that turn. Making the
changes is not permission to commit or push them — on any branch, even one pushed earlier in the
same session. Ask before force-pushes, history rewrites and branch deletion. No AI co-author
trailers or "generated by" lines in commits.

### 19. No self-verification by running the app
Don't run the app and try to verify a fix by screenshots or inspection. Implement it, say what was
done, and let the user check on a real device and report back.

### 20. Plain-language summary at the end
After any piece of work, explain what changed and why in short, plain language — for someone who
won't read the diff. Say whether the change can ship as an over-the-air patch (rule 15).

### 21. Keep the README current
When files move, get added or removed, or the architecture changes, update the README to match.

### 22. When a rule conflicts with the task
If following a rule or skill would block the task, or two rules point different ways, never make a
silent exception. Stop and ask one short question: name the rule, the conflict and the options,
with the standard way first and recommended — the rule as written, or, where the rules are silent,
the documented Flutter/Dart convention. If no one can be asked (a non-interactive run), do the
standard way and flag the conflict in the summary. An approved exception covers that task only;
if it should become the norm, update the rule or skill (rule 14).

---
Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the MIT License
(see `LICENSE`).
