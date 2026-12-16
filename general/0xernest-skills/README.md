# Skills For Indie SaaS Builders

Agent skills for building indie SaaS products with Next.js — distilled from real shipping experience, not tutorials.

Each skill encodes the decisions a solo developer actually faces: which database, which payment provider, how to avoid the "AI-generated look", what NOT to add early. They work with Claude Code, Codex, and any agent that supports the SKILL.md convention.

## Quickstart

### Option 1: skills.sh installer

```bash
npx skills@latest add huaruic/skills
```

Pick the skills you want and which coding agents to install them on.

### Option 2: manual (symlink, stays in sync with this repo)

```bash
git clone https://github.com/huaruic/skills.git
cd skills

# Claude Code
./scripts/link-skills.sh

# Codex
./scripts/link-skills.sh ~/.codex/skills
```

## Why These Skills Exist

Solo developers drown in decisions that don't matter yet — tRPC or not, monorepo or not, which of five analytics tools. Each skill here locks in one opinionated, shippable answer and explains the tradeoff, so the agent stops offering you a menu and starts building.

They follow three rules:

1. **One decision per skill.** Database choice is one skill, payments is another. Install only what you need.
2. **Opinionated defaults, documented tradeoffs.** Supabase over MongoDB, Stripe over Paddle, PostHog over GA — with the reasoning, so you can disagree.
3. **What NOT to do is half the content.** No Edge runtime by default, no premature abstractions, no five-tool observability stacks.

## Reference

### Indie SaaS

The full-stack decision set for a Next.js SaaS, from scaffold to payment.

- **[indie-nextjs-saas](./skills/indie-saas/indie-nextjs-saas/SKILL.md)** — Next.js 15+ App Router architecture for solo developers: route groups, Server Components vs Server Actions vs Route Handlers, env validation, and what NOT to add early.
- **[indie-postgres-rls](./skills/indie-saas/indie-postgres-rls/SKILL.md)** — Supabase Postgres + Row Level Security + Drizzle ORM: per-user data isolation, the RLS-enforced vs RLS-bypassed query distinction, JSONB for schemaless fields.
- **[indie-payments-stripe](./skills/indie-saas/indie-payments-stripe/SKILL.md)** — Stripe Checkout + Customer Portal + webhooks synced to Supabase: idempotent webhook handling, subscription state schema, Stripe vs Paddle/Lemon Squeezy tradeoffs.
- **[indie-ui-mixed](./skills/indie-saas/indie-ui-mixed/SKILL.md)** — Diagnostic-first UI/UX system that avoids the "AI-generated look": 5 questions about your product, then a locked design preset (fonts/colors/icons/components/motion/density).
- **[indie-i18n-next-intl](./skills/indie-saas/indie-i18n-next-intl/SKILL.md)** — Bilingual (English + Chinese) i18n with next-intl: /en /zh subpath routing, CJK font fallback stack, AI-assisted zh→en translation workflow.
- **[indie-ops-stack](./skills/indie-saas/indie-ops-stack/SKILL.md)** — Unified observability and transactional email: Resend + React Email + PostHog + Sentry, with free-tier sampling settings.

## License

[MIT](./LICENSE)
