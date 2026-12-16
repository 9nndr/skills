<div align="center" markdown="1">

[🇮🇩 Bahasa Indonesia](./README.md) · 🇬🇧 **English**

# App Quality Standard Skill

**Stop shipping AI-coded apps that only work on `localhost`.**

[![MIT License](https://img.shields.io/badge/License-MIT-22c55e.svg?style=flat-square)](./LICENSE)
[![Agent Skills](https://img.shields.io/badge/Skills-Web%20%26%20Game-0ea5e9.svg?style=flat-square)](#2-skills-included)
[![GitHub Stars](https://img.shields.io/github/stars/hudagraph/app-quality?style=flat-square&color=eab308)](https://github.com/hudagraph/app-quality/stargazers)
[![Compatible](https://img.shields.io/badge/Works%20With-Antigravity%20%7C%20Claude%20Code%20%7C%20Gemini%20%7C%20ChatGPT%20%7C%20Claude%20Web-6366f1.svg?style=flat-square)](./docs/INSTALL.md)

Production-grade **Agent Skills (`SKILL.md`)** for **vibe coders**, **indie hackers**, and **AI-assisted developers** — covering **Web & Mobile Apps** (`app-quality-standard`) and **Mobile & Desktop Games** (`game-quality-standard`).

[**▶ Live Web/App Demo**](https://hudagraph.github.io/app-quality/demo/) · [**🎮 Live Game Demo**](https://hudagraph.github.io/app-quality/demo/game.html) · [Install Guide](./docs/INSTALL.md) · [Try in 30 Seconds](#try-in-30-seconds)

</div>

> **Language note:** The `SKILL.md` rules and live demos are currently authored in Indonesian. Modern frontier LLMs (Claude, Gemini, GPT) read them natively and enforce every rule cleanly on **English or Indonesian** codebases.

---

## Why This Exists

Most AI-generated apps look done on `localhost`, then break on real users: double-submit orders on slow clicks, missing loading/error/empty states, N+1 queries without indexes, client-only validation, hardcoded API keys, or 60Hz-locked game loops that run at 2.4x speed on 144Hz monitors.

With **`app-quality-standard`** and **`game-quality-standard`**, you install the guardrails once and your AI agent enforces production standards automatically—plus flags risky patterns proactively before they ship.

---

## 2 Skills Included

| Skill | Core Focus | Live Demo | Files & Checklists |
|---|---|---|---|
| **`app-quality-standard`** | **Web & Mobile Apps** (UI/UX, 4 Feedback States, 3NF Architecture, Performance, Security & QA) | [**▶ Web/App Demo**](https://hudagraph.github.io/app-quality/demo/) | [`SKILL.md`](./skills/app-quality-standard/SKILL.md) · [Checklist](./skills/app-quality-standard/references/go-live-checklist.md) · [Prompts](./skills/app-quality-standard/examples/prompt-examples.md) |
| **`game-quality-standard`** | **Mobile & Desktop Games** (`deltaTime` 60–144Hz, 48px Touch + WASD, Object Pooling, Auto-Pause, Safe Saves) | [**🎮 Game Demo**](https://hudagraph.github.io/app-quality/demo/game.html) | [`SKILL.md`](./skills/game-quality-standard/SKILL.md) · [Checklist](./skills/game-quality-standard/references/game-go-live-checklist.md) · [Prompts](./skills/game-quality-standard/examples/prompt-examples.md) |

---

## Try in 30 Seconds

### 1A. Browser / Mobile (No Terminal — Gemini Web, ChatGPT, Claude Web)

No laptop or CLI needed—works on **free tiers** of Gemini Web, ChatGPT, and Claude Web:

1. Open the raw [`app-quality-standard/SKILL.md`](https://raw.githubusercontent.com/hudagraph/app-quality/main/skills/app-quality-standard/SKILL.md) (or [`game-quality-standard/SKILL.md`](https://raw.githubusercontent.com/hudagraph/app-quality/main/skills/game-quality-standard/SKILL.md) for games) → **Select All & Copy** *(or use the 1-click copy button in the [Live Demo](https://hudagraph.github.io/app-quality/demo/#cta-title))*.
2. Paste into a **Gemini Gem**, **ChatGPT Project**, **Claude Project**, or the first message of a new chat with:
   > *"Before we start coding, treat the following rules as mandatory standards for this entire chat. Reply 'Ready' once understood, then wait for my prompt:"*
3. Build or audit your app straight from your browser or phone!

### 1B. AI IDE / Terminal (Antigravity, Claude Code, Cursor)

- **Zero-CLI (Antigravity / Claude Code):** Paste this into your AI chat:
  > *"Install the skills from `https://github.com/hudagraph/app-quality` into this project."*
- **Terminal (1 command):**
  ```bash
  npx skills add hudagraph/app-quality
  ```
- **Native plugin (installs both skills):**
  - Claude Code: `/plugin marketplace add https://github.com/hudagraph/app-quality` then `/plugin install app-quality@app-quality`
  - Antigravity: `agy plugin install https://github.com/hudagraph/app-quality`
  - Codex: `codex plugin marketplace add hudagraph/app-quality` then `codex plugin add app-quality@app-quality`
  - Cursor: `agent plugin marketplace add https://github.com/hudagraph/app-quality`, then **Customize** → **app-quality** → **Install**
  - Pick one route only (plugin, `npx skills add`, or manual copy) so the skills are not loaded twice.
- Full step-by-step guide for all 5 platforms in [docs/INSTALL.md](./docs/INSTALL.md).

<details>
<summary><strong>Other IDEs (Cursor, Windsurf, GitHub Copilot)</strong></summary>

After `git clone https://github.com/hudagraph/app-quality.git`:

- **Cursor IDE:**
  ```bash
  mkdir -p .cursor/rules
  cp app-quality/skills/app-quality-standard/SKILL.md .cursor/rules/app-quality-standard.mdc
  ```
- **Windsurf IDE:**
  ```bash
  cp app-quality/skills/app-quality-standard/SKILL.md .windsurfrules
  ```
- **GitHub Copilot:**
  ```bash
  mkdir -p .github
  cp app-quality/skills/app-quality-standard/SKILL.md .github/copilot-instructions.md
  ```

</details>

### 2. Run an Instant Audit on Your Current Project

Once installed, run this prompt on an existing repo:

> *"Use `app-quality-standard` to audit this project. Check for missing UI feedback states (loading/success/error/empty), security gaps or hardcoded secrets, N+1 queries / missing indexes, and summarize the concrete fixes."*

---

## Delivery Gate & Automated Audit

The agent may not just claim "it's secure". Before handing over work, each skill requires a **`PASS` / `FAIL` / `N/A` report backed by evidence** (file path + line, or a command that was actually run). Any `FAIL` on a Hard Gate item blocks delivery:

- **`app-quality-standard`:** H1 Secrets · H2 Injection · H3 Session tokens · H4 Backend authorization · H5 Loading/Error + no double-submit · H6 Pagination · H7 Actually run/tested
- **`game-quality-standard`:** G1 `deltaTime` · G2 Auto-pause · G3 Touch/keyboard controls · G4 Pooling · G5 Safe saves · G6 Server-authoritative · G7 Actually played/tested

Small edits may use a **scoped report** covering only the items they touch, never to skip an item the change could break.

**Optional heuristic audit script** (Node.js 18+, read-only, zero dependencies, no network):

```bash
node .agents/skills/app-quality-standard/scripts/audit.mjs .
node .agents/skills/game-quality-standard/scripts/audit.mjs . --profile game
```

It flags hardcoded secrets, tokens in `localStorage`, string-built SQL, committed `.env` files, `console.log`, `setInterval` game loops, and unclamped DPR, and exits `1` on any `FAIL` so it can run in CI. Findings are heuristic: confirm each one by reading the code.

---

## Before vs After

| Area | Default AI Output (Without Skill) | With `app-quality-standard` |
|---|---|---|
| **UI & UX** | Happy-path only; silent clicks during loading, blank screens on empty data. | Enforces 4 Feedback States (**Loading, Success, Error, Empty**), 4/8px spacing, mobile-first layout, & **WCAG 2.1 AA** contrast. |
| **Architecture & DB** | DB queries mixed inside UI/routes, missing Foreign Key indexes. | Strict separation (**UI → Service → Repository**), **3NF**, `snake_case` naming, & required indexes. |
| **Performance** | Unbounded `SELECT *`, N+1 loops, heavy uncompressed PNGs. | Mandatory pagination for lists `> 20` items, anti-N+1 queries, WebP/AVIF + lazy loading, **Core Web Vitals** targets. |
| **Security** | Client-only validation, XSS/SQLi risk, tokens in `localStorage`. | Client + server validation, RBAC/RLS, `HttpOnly`/`Secure`/`SameSite` cookies, & proactive security warnings. |
| **Release Readiness** | Shipped straight to prod without systematic checks. | Backed by a **15-point [Go-Live Readiness Checklist](./skills/app-quality-standard/references/go-live-checklist.md)**. |

---

## 5 Core Quality Pillars

1. **UI/UX & Accessibility:** `<= 3` step navigation, 4 Feedback States, 4/8px scale, mobile/tablet/desktop responsiveness, and WCAG 2.1 AA contrast.
2. **Architecture & Clean Code:** Separation of concerns, 3NF + indexing, descriptive naming, zero dead code or `console.log`, and `.env.example`.
3. **System Performance:** WebP/AVIF + lazy loading, API pagination `> 20` items, anti-N+1 queries, caching, and Web Vitals (`LCP < 2.5s`, `CLS < 0.1`, `INP < 200ms`).
4. **Security & Resilience:** Layered validation/sanitization (XSS/SQLi), RBAC/RLS, safe session management, no hardcoded secrets, plus offline/timeout/retry handling.
5. **QA & Operations:** Happy Path + Negative Testing, cross-device checks, database backups, and production error monitoring.

---

## Roadmap

- [x] **v1.0** — `app-quality-standard`: Core Web/App production rules + 15-point Go-Live Checklist.
- [x] **v1.1** — Interactive Before vs After demos (`demo/`) & 4-platform install guide (`docs/INSTALL.md`).
- [x] **v1.2** — `game-quality-standard`: Mobile & Desktop game rules + Live Canvas Demo (`demo/game.html`).
- [x] **v1.2.1** — Evidence-backed `PASS/FAIL` Delivery Gate (H1–H7, G1–G7), read-only `audit.mjs`, native plugins for Claude Code / Antigravity / Codex / Cursor, and repo guardrail CI.
- [ ] **v1.3** — **Security Deep Audit** skill (OWASP & RLS checklist for Supabase & Firebase) → [**Roadmap & Vote on Issue #1**](https://github.com/hudagraph/app-quality/issues/1).

---

## Standards Referenced

WCAG 2.1 AA · Nielsen Norman Group (10 Usability Heuristics) · OWASP Top 10 & ASVS · The Twelve-Factor App · Google Web Vitals · ISO/IEC 25010 · ISTQB Foundation Level · Agent Skills Open Format.

---

## Support This Project

Bookmark this repo with a **⭐ Star** for your next launch — hitting **100 Stars** unlocks [**v1.3 Security Deep Audit (Supabase & Firebase)**](https://github.com/hudagraph/app-quality/issues/1)!

Contributions and standard suggestions are welcome via [Issues](https://github.com/hudagraph/app-quality/issues) or [CONTRIBUTING.md](./CONTRIBUTING.md).

Released under the [MIT License](./LICENSE) by [hudagraph](https://github.com/hudagraph).
