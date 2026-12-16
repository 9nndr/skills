# Preset Matrix

A 2D matrix: **Product Type × Surface**. Each cell gives concrete recommendations.

Rows = product type (5). Columns = surface (6). Cells = (component / token / motion / density) overrides.

Read this AFTER Discovery to resolve `(type, surface, density)` → preset. If a `presets/<type>-<reference>.yaml` exists, use it as base; this matrix fills in gaps.

## Axes

### Rows: Product Type

| Type | Examples | Density baseline | Default mode |
|---|---|---|---|
| `devtool` | Linear, Vercel, Cursor, Raycast | Tight | Dark |
| `b2b` | Stripe, Mercury, Notion, Pipedrive | Balanced | Light |
| `consumer` | Granola, Things, Spotify-ish | Wide | Light, warm |
| `creator` | Substack, Beehiiv, Ghost, Read.cv | Wide editorial | Light |
| `editorial` | Posthog blog, Mercury feed, Verge-ish | Magazine layout | Light |

### Columns: Surface

| Surface | Purpose | Time-on-page |
|---|---|---|
| `marketing` | Landing, blog, docs marketing | < 30s |
| `app` | Dashboard, main work surface | 5min+ |
| `settings` | Account, billing, integrations | 1-3min |
| `onboarding` | First-run, empty states | 30s-2min |
| `pricing` | Plans, checkout entry | 1-2min |
| `docs` | API docs, guides | Variable |

## Foundation layer (locked once, applies everywhere)

Set at the row level; surface only modulates density/motion, NOT colors or fonts.

### Row: devtool

```yaml
fonts:
  body: Geist
  mono: Geist Mono
  display: none
gray_scale: zinc
accent_options:
  - oklch(0.66 0.18 35)    # scorch orange (Cursor-like)
  - oklch(0.72 0.15 195)   # cyan
  - oklch(0.78 0.18 130)   # lime
default_mode: dark
density_baseline: tight
radius:
  control: 0.375rem
  panel: 0.5rem
  modal: 0.625rem
```

### Row: b2b

```yaml
fonts:
  body: Inter Variable
  mono: JetBrains Mono
  display: Inter Display (optional, for marketing headings only)
gray_scale: neutral
accent_options:
  - oklch(0.55 0.16 250)   # muted blue (NOT antd-blue)
  - oklch(0.58 0.13 165)   # forest green
  - oklch(0.62 0.15 30)    # warm terracotta
default_mode: light
density_baseline: balanced
radius:
  control: 0.5rem
  panel: 0.625rem
  modal: 0.75rem
```

### Row: consumer

```yaml
fonts:
  body: Geist or Inter
  display: optional — Inter Display, Söhne, Cabinet Grotesk
  mono: only if needed
gray_scale: stone   # warm
accent_options:
  - oklch(0.78 0.14 75)    # butter yellow
  - oklch(0.65 0.19 25)    # coral
  - oklch(0.72 0.13 145)   # mint
default_mode: light
density_baseline: wide
radius:
  control: 0.625rem
  panel: 0.875rem
  modal: 1rem
```

### Row: creator

```yaml
fonts:
  body: Geist or Inter Text
  display: Instrument Serif or GT Sectra
  mono: Geist Mono
gray_scale: stone
accent_options:
  - oklch(0.58 0.18 25)    # ink red
  - oklch(0.45 0.12 250)   # midnight blue
  - oklch(0.62 0.14 165)   # sage
default_mode: light
density_baseline: wide_editorial
radius:
  control: 0.5rem
  panel: 0.625rem
  modal: 0.75rem
typography_features:
  use_serif_for_body: optional (only if posture = editorial)
  tabular_nums_for_dates: true
```

### Row: editorial

```yaml
fonts:
  body: Söhne or Inter Text
  display: GT Super Display, Tiempos Headline, or Instrument Serif
  mono: optional
gray_scale: stone or neutral
accent_options:
  - oklch(0.45 0.18 25)    # editorial red
  - oklch(0.32 0.04 95)    # near-black
  - oklch(0.6 0.16 75)     # ochre
default_mode: light
density_baseline: magazine
radius:
  control: 0.25rem    # minimal radius for editorial
  panel: 0.375rem
  modal: 0.5rem
```

## Surface modulation (column-level overrides)

Surface overrides density, motion budget, and pattern — but NOT fonts or colors.

### Column: marketing

```yaml
density: airy
section_padding_y: 6rem   # py-24
content_max_width: 72rem  # max-w-6xl
copy_max_width: 36rem     # max-w-xl
motion_budget:
  hover: 150ms
  scroll_reveal: allowed (sparingly)
  hero: full motion treatment
allow_decoration:
  - rive_or_lottie: optional, only if branded
  - aceternity_effects: optional for hero ONLY
  - large_imagery: yes
forbidden:
  - centered H1 + double CTA + dashboard screenshot template
  - generic gradient hero
  - illustration packs (Saly, Storyset, undraw)
```

### Column: app

```yaml
density: tight (overrides row baseline if conflicting)
row_height: 32-36px
text_size_base: text-sm (14px) for tables, text-base for prose
padding_panel: p-3
sidebar_width: 14rem  # w-56
motion_budget:
  hover: 120ms
  press: 80ms
  modal: 180ms
  page_transition: minimal (segment loading.tsx skeleton, not full fade)
allow_decoration:
  - background_texture: very low opacity (0.025) noise OR none
  - shadows: only on popover/dialog/dropdown
forbidden:
  - rounded-2xl on data panels
  - decorative animations
  - lottie/rive
  - gradient backgrounds
  - aceternity effects
```

### Column: settings

```yaml
density: medium
layout: two_column_label_value or stacked sections
section_gap: space-y-8
field_height: 36-40px
motion_budget:
  same as app
patterns:
  - inline editable fields with explicit save state
  - confirmation for destructive actions
  - clear separation between billing / profile / integrations
forbidden:
  - Card-stacked layout where every setting is its own card
```

### Column: onboarding

```yaml
density: medium
patterns:
  - first_value_first: get user to product object ASAP
  - max_steps: 3 (not 5+ wizard)
  - inline progressive disclosure preferred over multi-step
allow_decoration:
  - empty_state_illustration: small, brand-aligned, NOT generic
  - product_screenshot: yes
motion_budget:
  step_transition: 160-200ms
forbidden:
  - "Tell us about yourself" pointless questions
  - illustration on every step
```

### Column: pricing

```yaml
density: medium
patterns_by_business_model:
  self_serve:
    layout: single_plan_with_usage | two_tier | compact_comparison
    avoid: 3-column equal cards with "Most Popular" pill
  sales_led:
    layout: single CTA + value props (no public prices)
    cta: "Talk to sales" / "Book a demo"
  one_time:
    layout: receipt_style | single price block
  free:
    layout: no pricing page (or stark "$0 forever" page)
forbidden_universal:
  - 3-column equal-width pricing cards
  - "Most Popular" badge floating on middle column
  - 8+ feature checkmarks per tier
  - Year/month toggle that's huge and decorative
  - Fake urgency ("Limited time")
  - Vague "Everything in Pro, plus..."
```

### Column: docs

```yaml
density: wide_for_reading
layout: 3-column (nav | content | TOC) or 2-column (nav | content)
content_max_width: 42rem (max-w-2xl) for reading
code_block_style: distinctive (do not use shadcn default code block)
typography:
  body_size: text-base (16px) or text-[15px] for tighter
  line_height: 1.65
patterns:
  - syntax_highlighting: Shiki preferred over Prism
  - prev/next navigation at bottom
  - "Copy code" button on every block
  - Inline TOC with active section highlight
forbidden:
  - shadcn default code block styling (looks generic)
```

## Component-layer recommendations (cell-level)

Apply within each cell. Format: `<type>/<surface>` → recommendation.

| Cell | Icons | Tables | Forms | Special |
|---|---|---|---|---|
| `devtool/app` | Lucide @ stroke 1.75, size 16 default | TanStack + virtualization | RHF + Zod, dense | cmdk command palette REQUIRED |
| `devtool/marketing` | Same icon set as app | n/a | Newsletter input only | Code blocks in hero, terminal aesthetic |
| `b2b/app` | Lucide or Tabler @ stroke 1.75 | TanStack with filters + bulk actions | RHF + Zod, generous spacing | Activity timeline component |
| `b2b/marketing` | Same icon set | n/a | Demo request form | Customer logo cloud (REAL logos only) |
| `consumer/app` | Phosphor @ regular weight | List > Table on mobile | RHF + Zod, warm copy | Empty states with product-specific illustration |
| `consumer/marketing` | Same icons | n/a | Email + name capture | Product video loop in hero |
| `creator/app` | Lucide @ stroke 1.5 | List view, sortable | Minimal RHF | Editor as the primary surface |
| `creator/marketing` | Same | n/a | Newsletter capture | Reader testimonials + sample content |
| `editorial/app` | Lucide minimal | Datatable optional | Comment form | Article reading view |
| `editorial/marketing` | Phosphor or custom | n/a | Subscribe form | Featured article + archive grid |

## Density numeric reference

| Density level | Row height | Text base | Section py | Card padding | Use when |
|---|---|---|---|---|---|
| `tight` | 28-32px | 13-14px | 16 | p-2 to p-3 | High-freq devtool app |
| `balanced` | 36-40px | 14-15px | 20 | p-3 to p-4 | B2B app, settings |
| `wide` | 44-52px | 15-16px | 24 | p-4 to p-5 | Consumer app |
| `wide_editorial` | 48-60px | 16-17px | 28 | p-5 to p-6 | Creator, editorial |
| `airy` | 56-72px | 16-18px | 32+ | p-6 to p-8 | Marketing landing |
| `magazine` | n/a (article flow) | 17-19px | varies | n/a | Editorial article |

## How to apply this matrix

Given Discovery answers `(type, frequency, language, business_model)`:

1. **Read row** for `type` → locks fonts, gray scale, accent options, default mode
2. **Density override**: if `frequency = high`, force density to `tight` even if type defaults to `wide`
3. **Per surface**: read column for the current surface (app/marketing/etc.) → apply motion + density + forbidden patterns
4. **Per cell**: read the cell at `(type, surface)` → apply component-level recommendations
5. **Language override**: if `language ≠ en`, also Read `cjk-typography.md` and apply CJK fallback stack
6. **Business model override**: pricing column varies by model — see column: pricing

## Anti-cell-mixing rule

You CANNOT mix surfaces with different fonts. Marketing and App must share `body` font (Geist if devtool, Inter if B2B). You CAN add a Display font ONLY on Marketing surface (e.g., Instrument Serif for marketing hero, no display font on app dashboard).

You CAN have different accent saturations:
- Marketing: full accent (e.g., `oklch(0.66 0.18 35)`)
- App: muted accent (e.g., `oklch(0.66 0.10 35)` — same hue, lower chroma)

This keeps brand DNA consistent while respecting that app should be quieter than marketing.
