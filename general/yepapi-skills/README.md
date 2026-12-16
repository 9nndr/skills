<p align="center">
  <img src="banner.png" alt="YepAPI Skills" width="100%" />
</p>

<h1 align="center">YepAPI Skills</h1>

<p align="center">
  <strong>The ultimate skill suite for vibe coders.</strong><br/>
  110 agent skills that make your AI write production-ready, secure, best-practice code — right out of the box.
</p>

<p align="center">
  <a href="https://yepapi.com/skills">Website</a> &bull;
  <a href="https://www.yepapi.com/vibe-coding">What is Vibe Coding?</a> &bull;
  <a href="https://docs.yepapi.com">API Docs</a> &bull;
  <a href="https://yepapi.com/dashboard/api-keys">Get API Key</a> &bull;
  <a href="https://x.com/yep_api">Twitter/X</a>
</p>

---

## What is Vibe Coding?

[Vibe coding](https://www.yepapi.com/vibe-coding) is a new way to build software — you describe what you want in plain English and an AI coding agent writes the code for you. Tools like Claude Code, Cursor, and GitHub Copilot have made it possible for anyone to ship real products without writing every line by hand.

But there's a catch: your AI agent doesn't know your stack's best practices. It hallucinates deprecated patterns, skips security, exposes secrets, and writes code that works in a demo but breaks in production. **That's where skills come in.**

## Why YepAPI Skills?

**YepAPI Skills is the skill suite built for vibe coders.** One install gives your AI agent 110 curated skills covering everything from Next.js and React to Stripe payments, security hardening, SEO workflows, and production infrastructure. Your agent stops guessing and starts writing code the way senior engineers would.

**What makes this different:**

- **Not docs, not prompts — skills.** These are structured rules your AI agent loads automatically and follows in every response
- **Works everywhere.** Claude Code, Cursor, Gemini CLI, Copilot, Codex, Cline, Kiro, and [45+ more agents](https://github.com/vercel-labs/skills)
- **Built for vibe coders.** You describe what you want, and the agent already knows the right patterns, security rules, and API endpoints
- **15 dedicated security skills.** Your AI writes secure code by default — input validation, encryption, CSRF protection, and more
- **YepAPI data superpowers.** 14 skills that give your agent access to 30 SEO, SERP, scraping, YouTube, and AI endpoints

Learn more about vibe coding and how to get started at [yepapi.com/vibe-coding](https://www.yepapi.com/vibe-coding).

## Install

```bash
npx skills add YepAPI/skills
```

That's it. Your agent now has 110 skills loaded.

### More Options

```bash
# Install all 110 skills
npx skills add YepAPI/skills --all

# Pick specific skills
npx skills add YepAPI/skills --skill seo-audit --skill nextjs --skill input-validation

# Install to a specific agent
npx skills add YepAPI/skills -a claude-code -a cursor

# Install globally (all projects)
npx skills add YepAPI/skills -g --all
```

---

## All 110 Skills

### YepAPI-Powered Workflows

Give your AI agent access to real-world data — SEO metrics, keyword research, backlink analysis, web scraping, YouTube data, and AI visibility tracking. Requires a [YepAPI API key](https://yepapi.com/dashboard/api-keys) ($5 free credit, no card required).

| Skill <img width="300" height="1"> | What It Does |
|:------|:-------------|
| [SEO Audit](skills/seo-audit/) | Crawl, audit, analyze backlinks, generate SEO report |
| [SEO Analysis](skills/seo-analysis/) | Full-site SEO scoring, crawl health, Core Web Vitals |
| [Competitor Research](skills/competitor-research/) | Find competitors, compare keywords, identify gaps |
| [Web Scraping](skills/web-scraping/) | Smart scraping with JS rendering + stealth fallback |
| [YouTube Research](skills/youtube-research/) | Search, transcripts, channel data, comment analysis |
| [Backlink Research](skills/backlink-research/) | Backlink audit, referring domains, link intersections |
| [Content Research](skills/content-research/) | Trends, sentiment, competitor content analysis |
| [Keyword Research](skills/keyword-research/) | Keyword discovery, metrics, ideas, and gap analysis |
| [Local SEO](skills/local-seo/) | Google Maps data, local business research |
| [AI Visibility](skills/ai-visibility/) | What ChatGPT & Gemini say about your brand |
| [Link Building](skills/link-building/) | Outreach tracking, backlink monitoring, DR/DA scoring |
| [Content Marketing](skills/content-marketing/) | Blog engines, CMS integration, SEO-optimized content |
| [Copywriting](skills/copywriting/) | AI-assisted copy generation, A/B headline testing |
| [Social Media](skills/social-media/) | Open Graph tags, share cards, social embed widgets |

### Security — Ship Secure Code by Default

Vibe coding is fast, but speed without security is a liability. These 15 skills make your AI agent write production-secure code automatically — **no security expertise required.** Every form gets validated, every password gets hashed, every query gets parameterized, and every secret stays out of your repo.

| Skill <img width="300" height="1"> | What It Prevents |
|:------|:-----------------|
| [Input Validation](skills/input-validation/) | Injection attacks, malformed data, unexpected fields |
| [Auth Security](skills/auth-security/) | Plaintext passwords, brute force, weak reset flows |
| [Session Security](skills/session-security/) | Session hijacking, fixation, cookie theft |
| [API Security](skills/api-security/) | Open CORS, missing rate limits, payload bombs |
| [CSRF Protection](skills/csrf-protection/) | Cross-site request forgery on forms and mutations |
| [XSS Prevention](skills/xss-prevention/) | Script injection, unsafe innerHTML, missing CSP |
| [SQL Injection](skills/sql-injection/) | String-concatenated queries, unparameterized SQL |
| [Secrets Management](skills/secrets-management/) | Committed .env files, leaked API keys, hardcoded secrets |
| [Dependency Security](skills/dependency-security/) | Supply chain attacks, vulnerable packages, unpinned deps |
| [Data Encryption](skills/data-encryption/) | Unencrypted PII, plain HTTP, weak hashing |
| [Security Headers](skills/security-headers/) | Clickjacking, MIME sniffing, missing HSTS |
| [Error Security](skills/error-security/) | Leaked stack traces, DB errors exposed to clients |
| [RBAC Authorization](skills/rbac-authorization/) | Missing permission checks, privilege escalation |
| [Upload Security](skills/upload-security/) | Malicious file uploads, extension spoofing, path traversal |
| [GDPR Compliance](skills/gdpr-compliance/) | Missing data deletion, no consent tracking, PII leaks |

### Framework & Stack

Your AI stops hallucinating deprecated APIs. No more `getServerSideProps` in Next.js 15, no class components in React, no `any` in TypeScript.

| Skill <img width="300" height="1"> | What It Does |
|:------|:-------------|
| [Next.js 15](skills/nextjs/) | App Router, Server Components, no Pages Router hallucinations |
| [React](skills/react/) | Modern hooks, composition, Suspense — no class components |
| [TypeScript](skills/typescript/) | Strict mode, discriminated unions, no `any` |
| [Tailwind CSS](skills/tailwind/) | Utility-first, responsive, `cn()` merge helper |
| [shadcn/ui](skills/shadcn-ui/) | Radix primitives, copy-paste components, theming |
| [Supabase](skills/supabase/) | RLS enforcement, auth, edge functions, type generation |
| [Prisma](skills/prisma/) | Schema design, migrations, query optimization |
| [Drizzle ORM](skills/drizzle-orm/) | Type-safe queries, push/migrate workflow, relations |
| [Stripe](skills/stripe/) | Checkout, webhooks, subscriptions, idempotency |
| [Authentication](skills/auth/) | Better Auth / Auth.js / Clerk patterns |
| [API Design](skills/api-design/) | REST conventions, Zod validation, error formats |
| [Express & Fastify](skills/express-fastify/) | Middleware, routing, validation, plugin patterns |
| [Monorepo](skills/monorepo/) | Turborepo, shared packages, build caching |

### Data & Analytics

| Skill <img width="300" height="1"> | What It Does |
|:------|:-------------|
| [A/B Testing](skills/ab-testing/) | Experiment setup, variant splitting, significance |
| [Funnel Analytics](skills/funnel-analytics/) | Conversion funnels, drop-off analysis, event tracking |
| [Data Visualization](skills/data-visualization/) | D3/Recharts/Nivo patterns for complex datasets |
| [Spreadsheet Export](skills/spreadsheet-export/) | CSV/Excel/PDF generation from app data |
| [Real-Time Data](skills/real-time-data/) | WebSockets, SSE, polling, reconnection patterns |
| [Search Engine](skills/search-engine/) | Full-text search with Meilisearch/Typesense/Algolia |
| [Data Pipelines](skills/data-pipelines/) | ETL patterns, cron jobs, queue-based processing |

### Business & SaaS

Everything you need to build and monetize a SaaS product — billing, admin panels, metrics, multi-tenancy, e-commerce, and team management.

| Skill <img width="300" height="1"> | What It Does |
|:------|:-------------|
| [Financial Planning](skills/financial-planning/) | Revenue dashboards, MRR/ARR, burn rate calculators |
| [Pricing Pages](skills/pricing-pages/) | Tier comparisons, feature gates, billing UI |
| [Invoice Generator](skills/invoice-generator/) | PDF invoices, tax calculations, multi-currency |
| [Subscription Billing](skills/subscription-billing/) | Stripe subscriptions, plan management, usage metering |
| [Admin Panel](skills/admin-panel/) | CRUD generators, user management, role-based access |
| [Onboarding Flow](skills/onboarding-flow/) | Multi-step wizards, progress tracking, activation |
| [SaaS Metrics](skills/saas-metrics/) | Churn, LTV, CAC, cohort analysis dashboards |
| [Multi-Tenancy](skills/multi-tenancy/) | Tenant isolation, subdomain routing, data partitioning |
| [E-Commerce](skills/e-commerce/) | Cart, checkout, inventory, order lifecycle |
| [Marketplace](skills/marketplace/) | Multi-vendor, Stripe Connect, escrow, commissions |
| [Team Management](skills/team-management/) | Invitations, roles, seat billing, org switcher |
| [User Profiles](skills/user-profiles/) | Settings pages, avatars, activity history, account deletion |

### AI & Integrations

| Skill <img width="300" height="1"> | What It Does |
|:------|:-------------|
| [AI Chatbot](skills/ai-chatbot/) | Chat UI, streaming responses, RAG patterns |
| [AI Agents](skills/ai-agents/) | Tool-use, multi-step reasoning, orchestration |
| [OpenAI Integration](skills/openai-integration/) | GPT API, function calling, structured outputs |
| [Webhook Handler](skills/webhook-handler/) | Receive, verify, retry webhooks from any service |
| [OAuth Providers](skills/oauth-providers/) | Google/GitHub/Discord OAuth flows, token refresh |
| [Cron Jobs](skills/cron-jobs/) | Scheduled tasks with Vercel Cron, Inngest, node-cron |

### UI/UX & Design

Production-grade UI patterns — not just components, but the right way to build dashboards, handle drag-and-drop, manage modals, and optimize images.

| Skill <img width="300" height="1"> | What It Does |
|:------|:-------------|
| [Landing Pages](skills/landing-pages/) | High-converting layouts, hero sections, CTAs |
| [Dashboard Design](skills/dashboard-design/) | KPI cards, data tables, sidebar nav, responsive grids |
| [Charts](skills/charts/) | Recharts/Chart.js data visualization patterns |
| [Animations](skills/animations/) | Framer Motion, transitions, scroll animations |
| [Dark Mode](skills/dark-mode/) | Theme switching, CSS variables, system preference |
| [Drag and Drop](skills/drag-and-drop/) | Sortable lists, kanban boards, file drop zones |
| [Maps & Geolocation](skills/maps-geolocation/) | Mapbox/Leaflet, geocoding, store locators |
| [Image Optimization](skills/image-optimization/) | Upload, resize, compress, CDN, blur placeholders |
| [Rich Text Editor](skills/rich-text-editor/) | Tiptap/Plate, slash commands, collaborative editing |
| [Command Palette](skills/command-palette/) | Cmd+K search, fuzzy matching, keyboard navigation |
| [Infinite Scroll](skills/infinite-scroll/) | Cursor pagination, virtual lists, scroll restoration |
| [Toast Notifications](skills/toast-notifications/) | Sonner toasts, auto-dismiss, promise toasts, stacking |
| [Modals & Dialogs](skills/modals-dialogs/) | Accessible dialogs, confirmation patterns, drawers |
| [Advanced Tables](skills/tables-advanced/) | Column resize, row select, inline edit, virtualization |
| [Comments & Discussions](skills/comments-discussions/) | Threaded comments, mentions, reactions, moderation |

### Marketing & Growth

| Skill <img width="300" height="1"> | What It Does |
|:------|:-------------|
| [Technical SEO](skills/seo-technical/) | Sitemaps, robots.txt, structured data, meta tags |
| [Analytics](skills/analytics/) | Web analytics, event tracking, dashboards |
| [Content Strategy](skills/content-strategy/) | Content calendar, keyword-driven planning, briefs |
| [Email Marketing](skills/email-marketing/) | Newsletter systems, drip campaigns, templates |
| [Blog Engine](skills/blog-engine/) | MDX blogs, RSS feeds, sitemaps, structured data |
| [Notification System](skills/notification-system/) | Push notifications, in-app alerts, digest emails |

### Infrastructure & Scale

| Skill <img width="300" height="1"> | What It Does |
|:------|:-------------|
| [Rate Limiting](skills/rate-limiting/) | Token bucket, sliding window, Redis-backed limits |
| [Caching Strategy](skills/caching-strategy/) | Redis, CDN, stale-while-revalidate, invalidation |
| [Logging & Monitoring](skills/logging-monitoring/) | Structured logs, Sentry, Axiom/Datadog setup |
| [Background Jobs](skills/background-jobs/) | Queue workers with BullMQ, Inngest, Trigger.dev |
| [Feature Flags](skills/feature-flags/) | LaunchDarkly/Flagsmith, gradual rollouts, A/B toggles |

### Developer Experience

| Skill <img width="300" height="1"> | What It Does |
|:------|:-------------|
| [i18n](skills/i18n/) | next-intl, locale routing, pluralization, RTL support |
| [E2E Testing](skills/e2e-testing/) | Playwright, page objects, CI integration, visual regression |
| [API Documentation](skills/api-documentation/) | OpenAPI/Swagger from Zod schemas, interactive docs |
| [CLI Tools](skills/cli-tools/) | Commander.js, interactive prompts, spinners, npm publish |

### Practice & Workflow

| Skill <img width="300" height="1"> | What It Does |
|:------|:-------------|
| [TDD](skills/tdd/) | Test-first, red-green-refactor, integration over unit |
| [Error Handling](skills/error-handling/) | Structured errors, boundaries, graceful degradation |
| [Git Workflow](skills/git-workflow/) | Conventional commits, branch naming, PR templates |
| [Code Review](skills/code-review/) | PR checklist, diff analysis, security review |
| [Performance](skills/performance/) | Core Web Vitals, lazy loading, bundle analysis |
| [Accessibility](skills/accessibility/) | WCAG 2.1 AA, semantic HTML, keyboard navigation |
| [Database](skills/database/) | Schema normalization, indexing, migrations |
| [Deployment](skills/deployment/) | Vercel/Railway/Fly.io, env vars, health checks |
| [State Management](skills/state-management/) | Zustand/Jotai, React Query, URL state |
| [Forms](skills/forms/) | React Hook Form, Zod validation, multi-step flows |
| [Email](skills/email/) | Resend/React Email, transactional templates |
| [Mobile-First](skills/mobile-first/) | Responsive, touch targets, PWA patterns |
| [File Uploads](skills/file-uploads/) | Presigned URLs, multipart, S3/R2/Supabase Storage |

---

## Get a YepAPI API Key

The 14 YepAPI-powered skills give your AI agent access to 30 real-world data endpoints — SEO metrics, keyword research, backlink analysis, web scraping, YouTube data, and AI visibility tracking.

Sign up at [yepapi.com/dashboard/api-keys](https://yepapi.com/dashboard/api-keys) — **$5 free credit, no card required.**

## How Skills Work

Skills are markdown files (`.md`) that AI coding agents load as context. When you install YepAPI Skills, each agent gets the rules and patterns it needs — automatically, in the format it understands.

- **Claude Code** reads `SKILL.md` files from your project
- **Cursor** loads them as project rules
- **Gemini CLI** picks them up as context
- **All 40+ supported agents** follow the [open skills standard](https://github.com/vercel-labs/skills)

No plugins. No extensions. Just markdown files that make your AI smarter.

## Links

- [YepAPI Homepage](https://yepapi.com)
- [What is Vibe Coding?](https://www.yepapi.com/vibe-coding)
- [All Skills (web)](https://yepapi.com/skills)
- [API Docs](https://docs.yepapi.com)
- [MCP Server](https://www.npmjs.com/package/@yepapi/mcp)
- [Twitter/X](https://x.com/yep_api)
- [Skills CLI](https://github.com/vercel-labs/skills)

## License

MIT
