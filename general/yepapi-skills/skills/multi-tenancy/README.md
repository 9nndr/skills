# Multi-Tenancy Skill

> Teach your AI agent to build tenant-isolated SaaS with subdomain routing, row-level security, and per-tenant configuration

## Install

```bash
npx skills add YepAPI/skills --skill multi-tenancy
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

This skill teaches your AI coding agent how to build multi-tenant applications where each customer's data is completely isolated — row-level security with `tenantId` on every scoped table, Postgres RLS policies, subdomain and custom domain routing, per-tenant theming and feature flags, and Prisma middleware that automatically filters every query by tenant. Your agent ensures no query ever runs without tenant scope and namespaces caches to prevent cross-tenant data leaks.

## Key Features

- **Row-Level Tenant Isolation** — A `tenantId` column on every tenant-scoped table with Postgres Row-Level Security policies (`CREATE POLICY tenant_isolation ON posts USING (tenant_id = current_setting('app.tenant_id'))`), enforced at the database level so even buggy application code cannot leak data
- **Subdomain and Custom Domain Routing** — Tenant resolution from `{tenant}.app.com` subdomains in middleware, plus custom domain support via CNAME lookups against a `domains` table, with tenant ID set on the request context for every downstream handler
- **Automatic Query Scoping** — Prisma middleware that injects `tenantId` into the `where` clause of every query on tenant-scoped models, so developers never have to remember to add tenant filters manually
- **Per-Tenant Configuration** — Tenant settings table storing theme (logo, colors), feature flags, and usage limits, cached in memory with TTL so tenant config is fast to read but stays fresh
- **Data Partitioning** — Guidance on when to use row-level isolation (default, simpler operations) versus schema-per-tenant (strict isolation, custom schemas), plus table partitioning by `tenantId` for large-scale deployments with per-tenant backup and restore

## Use Cases

- Building a white-label SaaS platform where each customer gets their own subdomain, branding, and isolated data
- Creating an agency platform where multiple client accounts exist under one system with strict data separation and custom domains
- Designing a multi-organization app where teams, companies, or schools each see only their own data with role-based access within each tenant
- Adding B2B platform features where enterprise customers need isolated environments with custom configurations, usage limits, and feature flags

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
