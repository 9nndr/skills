# Anti-patterns: Library and Framework Level

This file covers **library / framework / tooling** anti-patterns. For visual / motion / content AI-taste issues, see `anti-ai-checklist.md`. For block-level "I copied this from a registry" issues, see `registry-de-ai.md`.

These are decisions made early in a project (which library, which font source, which color tool) that have outsized downstream effects.

## Library mismatches

### ❌ Full shadcn/ui with default theme everywhere

The single biggest AI tell. Default shadcn ships with Stone/Zinc gray, Inter, Lucide @ stroke 2, `rounded-md` everywhere. 1000 indie sites look identical.

→ Use shadcn as base, but ALWAYS:
- Run Discovery and write `.design-system.md`
- Tokenize via tweakcn (OKLCH variables)
- Swap font (Geist / Inter Variable / Söhne / Instrument Serif depending on preset)
- Set radius scale per surface (don't use default 0.5rem everywhere)
- Apply the de-AI 4-step workflow when copying any block

### ❌ antd 5/6 for overseas consumer SaaS

antd's visual language reads strongly as "Chinese enterprise SaaS" to overseas users. Hurts conversion on consumer products.

→ Acceptable for Chinese B2B with majority Chinese user base. For overseas consumer, use the consumer preset (shadcn + Phosphor + warm palette).

### ❌ Material UI (MUI) for new projects

Material Design feels dated for 2026 SaaS. The emotion runtime adds CLS and bundle weight. Tailwind integration is awkward — MUI carries its own styling system.

→ shadcn + Tailwind v4 for new projects.

### ❌ Bootstrap

Bootstrap predates Tailwind's utility-first philosophy and conflicts at the token level. Modern Bootstrap themes still read as 2015.

→ Tailwind + component library.

### ❌ Chakra UI / NextUI (HeroUI) / Mantine as primary

These carry strong default visual identity that's hard to override. Mixing them with shadcn creates visual language clash. Their "default look" is opinionated enough that the AI-template problem just shifts to a different recognizable family.

→ shadcn + Radix when you want copy-paste ownership.
→ If choosing Mantine, fully commit (don't mix). Best for data-heavy admin tools where you don't want to style anything.

### ❌ Tremor as the only chart library

Tremor's defaults are extremely recognizable — every Tremor demo looks the same. Without aggressive token overrides, your dashboard reads as "I used Tremor".

→ Either Recharts with custom styling, or Tremor with all `--color-tremor-*` variables overridden in globals.css. See `charts-anti-ai.md`.

## Font / typography mismatches

### ❌ Keeping the default Inter font

Inter is the single biggest "AI look" signal. Every shadcn template uses it. Default Inter + default shadcn + default Lucide = unmistakable AI template.

→ Choose font per preset:
- Devtool: Geist + Geist Mono
- B2B: Inter Variable (acceptable if other defaults changed)
- Consumer: Geist or Cabinet Grotesk
- Creator/editorial: Instrument Serif (display) + Geist (body)

### ❌ Loading fonts via `<link>` tags or `@import`

Slow, causes CLS, no preload hints.

→ Use `next/font/google` or `next/font/local`. Variable fonts preferred.

### ❌ Stacking 4+ font families in one project

Display + Body + Mono is the maximum. Adding a "fun" font, a "code" font, and a "quotes" font creates visual noise.

→ Max: 2 sans/serif families + 1 mono.

### ❌ Using `font-bold` (700+) on Chinese headings

Bold CJK characters at heading sizes look mushy, especially on Windows ClearType.

→ `font-semibold` (600) maximum for CJK headings. See `cjk-typography.md`.

## Tooling / build setup mismatches

### ❌ Building your own design system day 1

Indie devs without a designer trying to invent tokens from scratch produces inconsistent, ugly results. You'll rework it 3 times.

→ Start from a preset YAML in `presets/`. Customize gradually. Sediment your own design system only after 3-4 shipped projects taught you what tokens you actually reuse.

### ❌ Tailwind v3 in new projects (Jan 2026+)

Tailwind v4 ships CSS-first config via `@theme`, better OKLCH support, faster builds, simpler PostCSS setup. v3 is legacy.

→ Tailwind v4 for new projects. Migrate existing v3 only when other refactors warrant it.

### ❌ CSS-in-JS (styled-components, emotion) as primary

Runtime cost, server-component incompatibility, harder Tailwind integration, debugging friction.

→ Tailwind v4 + CSS variables. Reserve CSS Modules for one-off complex visual components if absolutely necessary.

### ❌ Mixing antd + shadcn in one project

Two component libraries = two theme systems, two CSS resets, two font systems, double the bundle. Worse, visual language clash is immediately visible (antd's tight metrics next to shadcn's airy ones).

→ Pick one for the app surface. daisyUI + shadcn is the historical exception (daisyUI is CSS-only) but the new diagnostic approach favors single-library + de-AI workflow.

### ❌ Skipping `.design-system.md`

If you don't lock the design system early, every UI generation will drift. After 10 components, your project has 4 different button styles and 3 different gray ramps.

→ Always run Discovery and write `.design-system.md` for any non-throwaway project.

## Iconography mismatches

### ❌ Default lucide-react + default shadcn + default Inter

The AI trifecta. Any one of these alone is fine; all three together is unmistakable.

→ Change at least one (font is fastest visible win). Better: change all three with `.design-system.md` discipline.

### ❌ Using `react-icons` as primary icon library

`react-icons` aggregates many icon libraries — every import is a different style. Mixed weights, mixed strokes, mixed metaphors.

→ Pick ONE icon library (Lucide / Phosphor / Tabler / Heroicons). Use `react-icons` only for brand-specific logos (Twitter, GitHub) that don't exist in your primary library.

### ❌ Mixing Lucide outline + Heroicons solid + emoji

Each icon style sends a different message. Mixing them flattens hierarchy and adds noise.

→ Single library. Single weight. Single size scale. Emoji only if your brand voice is explicitly playful (rare in B2B).

## State management / data fetching mismatches

### ❌ `useEffect + fetch` for server data in 2026

Slower, harder error handling, no cache, no revalidation.

→ Server Components for initial data, `@tanstack/react-query` for client state, `useFormStatus` / Server Actions for mutations.

### ❌ Spinner-everywhere loading pattern

Full-page spinners feel slow and unprofessional. Button spinners with "Loading..." copy are uninformative.

→ Skeletons matching final layout. Pending button state with action-specific copy ("Creating workspace…").

## Polish-layer omissions (count as anti-patterns when missing)

These should always exist before shipping; their absence is itself an AI tell.

### ❌ Default Next.js favicon

The Vercel triangle.

→ Custom single-color geometric favicon, recognizable at 16×16.

### ❌ No `app/opengraph-image.tsx`

Pages get default Vercel OG image, looking ungenerated.

→ Dynamic OG via `satori` + `@vercel/og`. Template at `templates/og-template.tsx.tpl`.

### ❌ Default 404 / error pages

Generic Next.js 404 with `Page not found` and nothing else.

→ Custom `not-found.tsx`, `error.tsx`, `global-error.tsx`. Keep app shell, offer next action, add personality.

### ❌ No semantic state tokens (only `primary`)

Defining only `primary` and using `red-500` / `green-500` / `yellow-500` for states inline.

→ Define `--success`, `--warning`, `--danger`, `--info` tokens. Map button variants, badge variants, alert variants to these.

## When the diagnostic approach says "skip the preset"

Some scenarios don't need full preset discovery:

| Scenario | Action |
|---|---|
| Throwaway demo / Hackathon | Use default stack, skip Discovery |
| Internal admin tool with <5 users | Default stack acceptable, but still avoid Inter+Lucide+shadcn default trifecta |
| Migrating existing 50K-LOC project | Run inference (Step 4), do NOT force Discovery — would clash with existing patterns |
| Library / package documentation site | Use docusaurus/nextra defaults; don't over-design |

In all other cases, run Discovery.
