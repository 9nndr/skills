# php-skills

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/license/MIT)

**Expert PHP knowledge for AI coding agents** — Laravel, Symfony, Bitrix, WordPress,
PHPUnit, PHPStan, and more. Install into Cursor (or any agent that supports
[Agent Skills](https://agentskills.io/specification)) and your AI stops guessing
framework conventions.

> 120 skills · 30 recipes · MIT · works with Cursor, Claude Code, Copilot

---

## What is this?

You use Cursor (or another AI agent) to write PHP. The model is smart but
**does not reliably know** your stack — Laravel queue drivers, Bitrix D7 ORM,
Symfony autowiring, WordPress nonces, PHPStan baselines, and so on.

**php-skills** is a library of **Agent Skills**: small instruction packs the agent
reads when your task matches. Each skill says *when* to activate, *what* decisions
to make, and *how* to write idiomatic code for that topic.

Think of it as **cheat-sheets written for machines** — not docs you read, but
context the agent loads automatically.

### Example

You ask: *"Add a background job to send welcome emails in Laravel."*

Without skills, the agent might inline `Mail::send()` in a controller.

With the `laravel/queues` skill installed, the agent knows to dispatch a Job,
pick a queue driver, configure retries/backoff, and run a worker — the Laravel way.

### What you get

| Thing | What it is |
|-------|------------|
| **Skills** | One topic each — e.g. `laravel/routing`, `bitrix/d7-orm-queries`, `phpstan/baseline` |
| **Recipes** | Bundles of skills for a scenario — e.g. `laravel-api`, `bitrix-d7-module`, `static-analysis-setup` |
| **Packs** | Folders by domain — `laravel/`, `symfony/`, `bitrix/`, `wordpress/`, `php/`, `security/`, … |

**Skill packs in this repo:** `laravel`, `symfony`, `bitrix`, `wordpress`, `drupal`,
`yii2`, `cakephp`, `codeigniter`, `slim`, `spiral`, `laminas`, `doctrine`, `php`,
`phpstan`, `composer`, `psr`, `api`, `databases`, `testing`, `security`, `performance`,
`architecture`, `devops`, `audit`, `ai-rules`.

---

## Install

You do **not** need to clone this repo or run `npm install` just to use the skills.

### All skills

```bash
# from your PHP project root
npx -y skills add anyorgname/php-skills --skill='*' --agent cursor --yes
```

### One framework only

```bash
npx -y skills add anyorgname/php-skills --skill='laravel/*' --agent cursor --yes
npx -y skills add anyorgname/php-skills --skill='bitrix/*' --agent cursor --yes
npx -y skills add anyorgname/php-skills --skill='symfony/*' --agent cursor --yes
```

### One skill

```bash
npx -y skills add anyorgname/php-skills --skill='laravel/queues' --agent cursor --yes
```

### Recipe

```bash
npx -y skills add anyorgname/php-skills --recipe='laravel-api' --agent cursor --yes
```

Recipes available include: `laravel-api`, `laravel-queue-worker`, `symfony-api`,
`bitrix-d7-module`, `bitrix-audit`, `wordpress-plugin-starter`, `static-analysis-setup`,
`php-modernization`, `jwt-microservice`, `secure-api`, and more — see `recipes/`.

### Install from a local clone

```bash
npx -y skills add /path/to/php-skills --skill='*' --agent cursor --yes
```

After install, skills land in `.agents/skills/` and are linked for Cursor.
List what is installed:

```bash
npx skills list
```

> **Note:** `anyorgname/php-skills` is the GitHub repo slug (`owner/repo`, lowercase).
> Use a local path while developing; npm packages (`@php-skills/*`) are separate and
> not published yet.

---

## How to work with it

1. **Install** the pack(s) that match your project (`laravel/*`, `bitrix/*`, etc.).
2. **Open your PHP project** in Cursor — skills are per-project, not global.
3. **Ask normally** — "add API pagination", "fix N+1 in Eloquent", "migrate this
   Bitrix module to D7". The agent picks relevant skills from the description.
4. **Optional:** install `ai-rules/*` skills — coding strategies like
   `strategy-minimal-diff`, `strategy-security-first`, `strategy-legacy-safe-edits`.

You never `@`-mention skill files unless you want to force one. Descriptions and
keywords in each `SKILL.md` frontmatter drive automatic activation.

### When to use a recipe vs individual skills

| Situation | Use |
|-----------|-----|
| Greenfield Laravel API | `--recipe='laravel-api'` |
| Setting up PHPStan from scratch | `--recipe='static-analysis-setup'` |
| You only need queues | `--skill='laravel/queues'` |
| Mixed legacy PHP + Bitrix | `--skill='bitrix/*'` + `--skill='ai-rules/*'` |

---

## How it works

Skills are **compiled** from smaller knowledge pieces called **atoms** (YAML files
in `knowledge/atoms/`). Maintainers edit atoms; the toolchain generates `skills/**/SKILL.md`.

```text
knowledge/atoms/     ← source of truth (human-edited YAML)
        │
        ▼  compile
skills/**/SKILL.md   ← what gets installed (do not hand-edit)
```

A **graph** links related skills (`laravel/queues` → `databases/redis`). **Eval
scenarios** test that the right skill activates for a given prompt. **Quality
scores** rate completeness (0–100).

If you only **use** skills, you can ignore atoms, graphs, and the factory entirely.

---

## For contributors & maintainers

Clone the repo when you want to **add or fix** skills, run CI locally, or hack on
the toolchain.

### Setup

```bash
git clone https://github.com/anyorgname/php-skills.git
cd php-skills
npm install
npm run build          # validate → compile → score → test skills
```

Requires **Node.js ≥ 20**. No PHP runtime needed for the toolchain.

### Golden rule

**Edit `knowledge/atoms/`, not `skills/**/SKILL.md`.** Compiled skills are
overwritten on every build; CI rejects hand-edits.

### Commands explained

| Command | What it does |
|---------|--------------|
| `npm run build` | Full pipeline: validate atoms → merge graph → compile all skills → score → validate → eval |
| `php-skills compile --all` | Regenerate all `SKILL.md` and `references/` from atoms |
| `php-skills compile --skill=laravel/queues` | Recompile one skill |
| `php-skills atoms validate --all` | Check atom YAML against schema |
| `php-skills graph merge` | Merge per-skill graph fragments into one graph |
| `php-skills graph validate` | Ensure graph edges are consistent (no dangling refs) |
| `php-skills score --all` | Compute quality score (0–100) per skill |
| `php-skills validate --all` | Run structural checks on compiled skills |
| `php-skills eval --all` | Test skill activation against prompt scenarios |
| `php-skills golden status` | Phase-1 quality gate: 10 golden skills must score ≥ 95 |
| `php-skills init <pack>/<name>` | Scaffold a new skill (atom + graph fragment + eval) |
| `php-skills recipes compile` | Build `RECIPE.md` from `recipes/*/recipe.yaml` |
| `php-skills recipes validate` | Validate recipe manifests |
| `php-skills resolve --profile=…` | Filter skills/atoms for a PHP version + framework profile |
| `php-skills factory gaps --list` | Show catalog gaps the factory would fill next |

Advanced (factory, telemetry, execution engine) — see `PHP_Agent_Skills_Master_Task.md`
and `docs/CONTRIBUTING.md`.

### Add a new skill

```bash
php-skills init mypack/my-skill
# edit knowledge/atoms/mypack/my-skill/
php-skills compile --skill=mypack/my-skill
php-skills eval    --skill=mypack/my-skill
php-skills validate --skill=mypack/my-skill
```

See [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) and [docs/AUTHORING.md](docs/AUTHORING.md).

---

## Repository layout

| Path | You care if… |
|------|----------------|
| `skills/` | **Using** skills — this is what gets installed |
| `recipes/` | **Using** a skill bundle for a whole scenario |
| `knowledge/atoms/` | **Contributing** — editing source knowledge |
| `graph/` | **Contributing** — skill relationships |
| `eval/scenarios/` | **Contributing** — activation test prompts |
| `packages/` | **Maintaining** the compiler, CLI, validator |
| `factory/` | **Maintaining** auto-update pipeline when frameworks release |
| `docs/` | Contributing guides, ADRs, publishing notes |

---

## Project status

The platform is **feature-complete** across four development phases: knowledge
core, recipes & contracts, resolver & plugins, and the autonomous skill factory.
The catalog (120 skills today) grows via the factory and community contributions,
not bulk manual authoring.

For publishing to npm and consumer install URLs, see [docs/PUBLISHING.md](docs/PUBLISHING.md).

---

## License

[MIT](LICENSE) — skills, atoms, recipes, and all tooling.
