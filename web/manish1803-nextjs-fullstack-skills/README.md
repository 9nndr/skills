# nextjs-fullstack-skills

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
![Skills](https://img.shields.io/badge/skills-23-blue)
![Format](https://img.shields.io/badge/format-SKILL.md-informational)
[![npx skills compatible](https://img.shields.io/badge/npx-skills--add-orange)](https://github.com/vercel-labs/skills)

**23 professional Agent Skills (SKILL.md) for Next.js, React, React Three Fiber, GSAP/Framer Motion/Lottie, MERN architecture, Stripe/Razorpay payments, and UX/UI design systems — works with Google Antigravity, Claude Code, Cursor, and other agentic dev tools.**

Built in Anthropic's `SKILL.md` format, so this repository is usable across every agentic dev tool without modification.

📖 **[Browse the full skill index → SKILLS.md](SKILLS.md)**

## Quick start (recommended): `npx skills`

This repo is structured to work with [`npx skills`](https://github.com/vercel-labs/skills), the open-source CLI (Vercel Labs) for the shared Agent Skills ecosystem — no clone or manual setup required, and it targets 70+ agents (Antigravity, Claude Code, Cursor, Codex, and more) automatically.

```bash
# Install everything
npx skills add manish1803/nextjs-fullstack-skills

# See what's in the repo first
npx skills add manish1803/nextjs-fullstack-skills --list

# Install only specific skills (repeat --skill per skill, or use '*' for all)
npx skills add manish1803/nextjs-fullstack-skills --skill nextjs-architecture --skill react-three-fiber-3d

# Install globally (all projects) instead of just this project
npx skills add manish1803/nextjs-fullstack-skills -g

# Target a specific agent explicitly (auto-detected by default)
npx skills add manish1803/nextjs-fullstack-skills -a antigravity -a claude-code
```
Replace `manish1803` with the actual GitHub owner once pushed. Skills live under `skills/<category>/<skill-name>/SKILL.md` — the "catalog layout" the CLI expects, so discovery, `--list`, and `--skill <name>` all work without extra config.

## Quick start (manual / offline)

```bash
git clone https://github.com/manish1803/nextjs-fullstack-skills.git
cd nextjs-fullstack-skills
chmod +x install.sh
./install.sh --all   # installs globally for Antigravity + symlinks Claude Code, Cursor, ~/.agents/skills
```

## Why 23 skills, not 40+

The original brief listed 40+ skill ideas, many of which describe the same underlying expertise (e.g. "SaaS Dashboard" and "Admin Panel" are one skill; GSAP/Framer Motion/Lottie are one motion-design domain with three reference files, not three competing skills). Anthropic's own skill-authoring guidance is explicit that **quality beats quantity** — community reports on Antigravity confirm that installing hundreds of overlapping skills slows agent startup and *hurts* trigger accuracy, while 20-30 sharply-scoped skills perform best. This repo consolidates your list into that sweet spot.

## Repository structure

```
nextjs-fullstack-skills/
└── skills/                                  # top-level "skills/" required for npx skills catalog discovery
    ├── 01-frontend-engineering/
    │   ├── nextjs-architecture/
    │   ├── react-component-engineering/
    │   ├── react-three-fiber-3d/            (+ references/)
    │   ├── motion-design-toolkit/           (+ references/ gsap · framer-motion · lottie)
    │   ├── design-system-tailwind/
    │   ├── responsive-mobile-first/
    │   └── accessibility-a11y/
    ├── 02-fullstack-backend/
    │   ├── mern-stack-architecture/
    │   ├── rest-api-integration/
    │   ├── auth-authorization/
    │   ├── database-schema-design/
    │   ├── state-management/
    │   └── form-validation-error-handling/
    ├── 03-product-saas/
    │   ├── payment-gateway-integration/     (+ references/ stripe · razorpay)
    │   ├── saas-dashboard-admin/
    │   ├── landing-page-conversion/
    │   └── startup-mvp-development/
    ├── 04-ux-ui-design/
    │   ├── ux-research-flow-design/
    │   └── visual-design-language/          (glassmorphism, typography, micro-interactions, compact enterprise UI)
    ├── 05-ai-agent-workflow/
    │   └── ai-assisted-frontend-workflow/   (design-to-code, refactoring, codebase optimization, UX audit)
    └── 06-dev-workflow/
        ├── deployment-vercel-production/
        ├── performance-seo-optimization/
        └── project-architecture-clean-code/
```

Each skill folder contains a `SKILL.md` with:
- YAML frontmatter (`name`, `description`) — the only part always loaded into the agent's context, so triggering is accurate
- Decision frameworks, checklists, code patterns, and anti-patterns (not just theory)
- `references/` subfolders for the skills with enough depth to need progressive disclosure (R3F, motion design, payment gateways) — the agent only reads these when the specific sub-topic is relevant

## Installing globally in Google Antigravity

Antigravity discovers skills from two scopes:

| Scope | Path | Use for |
|---|---|---|
| **Global** (all projects) | `~/.gemini/antigravity/skills/<skill-name>/SKILL.md` | Everything in this repo — your personal cross-project expertise |
| **Workspace** (one project) | `<project-root>/.agents/skills/<skill-name>/SKILL.md` | Project-specific overrides (workspace skills win over global on name collision) |

```bash
# from this repo's root
mkdir -p ~/.gemini/antigravity/skills
find skills -mindepth 2 -maxdepth 2 -type d -exec cp -r {} ~/.gemini/antigravity/skills/ \;
```
(A ready-to-run copy of this command is in `install.sh` — see below.)

Older Antigravity builds have also used `~/.gemini/config/skills/`; if global skills don't show up after installing, check both paths for your version, or run `ls ~/.gemini/antigravity/skills | wc -l` to confirm the copy landed.

## Making the same skills available across platforms (Claude Code, VS Code, Cursor, etc.)

Because the `SKILL.md` format is shared, you don't need separate copies per tool — symlink instead, so there's exactly one source of truth to maintain:

```bash
# Claude Code (global)
ln -s ~/.gemini/antigravity/skills ~/.claude/skills

# Cursor (global)
ln -s ~/.gemini/antigravity/skills ~/.cursor/skills

# Emerging cross-tool convention some agents also check
ln -s ~/.gemini/antigravity/skills ~/.agents/skills
```
If a target directory already exists and isn't empty, merge folders manually instead of symlinking over it, or make `~/.agents/skills` your canonical source and symlink *from* there into each tool instead.

For a single **project**, drop the relevant skill folders into `<project-root>/.agents/skills/` directly — useful when a project needs a customized/overridden version of a skill (e.g. a project-specific payment provider) without touching your global set.

## Using a skill

You don't invoke skills manually — the agent reads each skill's `description` at the start of a conversation and decides when to consult the full `SKILL.md` based on your request. You can also reference a skill by name to force it: *"Use the payment-gateway-integration skill to add Stripe subscriptions."*

## Continuous integration

Every push/PR runs `.github/workflows/validate-skills.yml`, which checks:
- Every `SKILL.md` has valid frontmatter with a `name` matching its folder
- Every `description` is present and trigger-focused
- No broken `references/` links
- `SKILLS.md` is regenerated and committed (not stale)

Run the same checks locally before pushing:
```bash
node scripts/validate-skills.mjs
node scripts/generate-index.mjs   # regenerate SKILLS.md if you added/edited a skill
```

## Installing via the Claude Code plugin marketplace

This repo also ships a `.claude-plugin/marketplace.json`, so Claude Code users can install it as a plugin instead of (or alongside) `npx skills`:
```
/plugin marketplace add manish1803/nextjs-fullstack-skills
/plugin install nextjs-fullstack-skills@nextjs-fullstack-skills
```

## Extending this repo / submitting as reusable Agent Skills

Each skill folder is already structured to be split into its own standalone repository if you want to publish individually (e.g. to share `motion-design-toolkit` on its own):

1. Copy the skill folder out on its own.
2. Add a short repo-level README (name, description, install path for each platform — copy the pattern from this file).
3. Keep `SKILL.md` under ~500 lines; if a skill grows past that, move detail into `references/` and leave a pointer in `SKILL.md` (already done for the three flagship skills above — use them as the template).
4. Reference structure: [anthropics/skills](https://github.com/anthropics/skills) is the canonical example of this format if you want to cross-check conventions before publishing.

## Maintaining this set

- **Update, don't duplicate.** If you find yourself wanting "Framer Motion Skill" as a separate thing from `motion-design-toolkit`, add a `references/` file instead — keeps triggering accurate and avoids two skills competing for the same request.
- **Re-run description tuning periodically.** As you use these in Antigravity/Claude Code, note any case where a skill *should* have triggered but didn't (or triggered when it shouldn't have) — tightening the `description` field is the highest-leverage edit you can make.
- **Prune before you expand.** If a skill hasn't triggered in months, it's either mis-described or genuinely unneeded — fix the description or remove it before adding new skills, per the "20-30 sharp skills beat 1000 generic ones" principle above.
