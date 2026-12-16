# Anti-AI Checklist

Post-generation audit. After producing any UI, scan against this list. Each item is either a **❌ red flag** (fix before shipping) or **🟡 yellow flag** (acceptable in context, but reconsider).

Read this file BEFORE running `frontend-design` skill on a new page, and AFTER generating each section, to catch AI-template patterns.

## Section 0 — Meta rules (highest priority)

These describe WHY pages look AI-generated. Fix the cause, not the symptom.

| Meta-rule | Symptom | Fix |
|---|---|---|
| **Visual weight is uniform** | Every section looks equally important | Pick ONE hero section, make it 2x bigger / brighter / weirder. Demote everything else. |
| **Rhythm is uniform** | Every `section` is `py-24`, every card has `gap-6` | Break the rhythm: one super-tight section adjacent to one airy section. Linear and Vercel do this constantly. |
| **Saturation is 100%** | Colors are unmodified Tailwind defaults | Lower chroma 20-40%: `oklch(0.66 0.18 ...)` not `oklch(0.66 0.28 ...)` |
| **Grid is too perfect** | Every element snapped to grid, all aligned | Break grid once: hero visual bleeds to right edge, an inset quote, an off-center logo |
| **Zero imperfection** | Everything is geometric, clean, mechanically aligned | Add one hand-drawn arrow, one tilted element, one off-radius detail. **Story signals presence of a human designer.** |
| **No internal voice** | UI text is corporate-neutral | Add product personality: 404 page, error messages, empty state copy, button microcopy |

If you fix only these 6, the page already escapes the AI bucket.

## Section 1 — Foundation flags

### ❌ Inter on shadcn defaults
Every shadcn template ships with Inter. Default Inter + default shadcn + Lucide = unmistakable AI trifecta.
- **Fix**: Swap font (Geist / IBM Plex / Söhne / Satoshi). At minimum change the body font.

### ❌ Default shadcn palette (Stone / Zinc / Slate untouched)
- **Fix**: Open tweakcn, generate new OKLCH variables, paste into `globals.css`.

### ❌ `rounded-2xl` everywhere
Pricing cards, dashboard panels, feature blocks all `rounded-2xl` reads as v0 default.
- **Fix**: Use a radius scale per surface: control 0.375rem / panel 0.5rem / modal 0.75rem. Reserve large radius for friendly consumer hero only.

### ❌ Backdrop blur + white/80 cards
The "glass card" effect on every section.
- **Fix**: Use opaque surfaces. Only use backdrop-blur on the topbar or floating elements, never decorative cards.

### 🟡 Slate-900 for dark mode
v0 default. Not universally wrong but very common.
- **Fix**: Use `bg-black` (Linear/Vercel) or warm dark via `oklch(0.13 0.004 95)`.

### ❌ Single Tailwind class chain for theme
If theme is `bg-white text-zinc-900 border-zinc-200` without CSS variables, the design system isn't tokenized.
- **Fix**: Define `--background`, `--foreground`, `--border` in `:root` and `.dark`. See `templates/tokens.css.tpl`.

## Section 2 — Typography flags

### ❌ All headings the same family + same axis
H1 = `text-4xl font-bold`, H2 = `text-2xl font-semibold`, H3 = `text-xl font-medium`. Only size varies.
- **Fix**: Vary three axes: size + weight + tracking. Add a display font for marketing hero only.

### ❌ `tracking-tight` on CJK text
Negative letter-spacing on Chinese/Japanese characters merges glyphs.
- **Fix**: Apply tracking-tight only to `:lang(en)` or wrap English-only headings in a class. See `cjk-typography.md`.

### ❌ Numbers without `tabular-nums`
Money, percentages, dates with varying digit widths in lists/tables.
- **Fix**: `font-variant-numeric: tabular-nums` or Tailwind `tabular-nums`.

### 🟡 No mono font for code/numbers
Especially in devtool products.
- **Fix**: Add `Geist Mono` or `JetBrains Mono` for `<code>`, key shortcuts, monetary values in dashboards.

## Section 3 — Color flags

### ❌ Blue-500 as the only accent
The shadcn default. Conflicts with antd shipping the same blue family.
- **Fix**: Pick an unconventional accent per preset: scorch orange, matcha, butter yellow, ink red.

### ❌ Multiple accent colors at high saturation
Pink + purple + teal all at full chroma.
- **Fix**: One accent. Other "colors" come from grayscale steps or muted variants.

### ❌ Accent used as background (large surface area)
The accent should not be > 5% of pixel coverage.
- **Fix**: Use accent only for: focus rings, primary CTA, active nav item, chart highlight, selected row indicator.

### 🟡 Gray ramp not committed
Different sections use `zinc`, then `slate`, then `neutral`.
- **Fix**: Pick ONE gray scale and lock it project-wide.

## Section 4 — Layout flags

### ❌ Centered H1 + subtitle + double CTA + dashboard screenshot hero
The v0 / shadcn / template hero. Most recognizable AI signal.
- **Fix**: One of:
  - Offset hero (left-aligned text, right-bleed visual)
  - Bento editorial (Linear/Raycast style)
  - Pure typography hero (Vercel style — large text, one CTA)
  - Product video loop hero (Cursor style)

### ❌ 3-column equal-width pricing
With "Most Popular" pill on the middle one.
- **Fix**: Single plan + usage / two-tier / receipt-style / calculator / compact comparison table.

### ❌ "Trusted by" logo cloud with 6 fake logos
"Acme Inc", "Globex", "Initech".
- **Fix**: Use REAL logos only. If you have zero, replace with GitHub stars + a real founder tweet + Product Hunt widget.

### ❌ Every section is a card
Card-stacked everything: features in cards, testimonials in cards, FAQ in cards, pricing in cards.
- **Fix**: Use whitespace and typography to delineate sections. Reserve cards for genuine grouping (settings panels, dashboard widgets).

### ❌ Bento grid with no information
3x3 grid of empty colorful boxes "showcasing features".
- **Fix**: Bento should display real product UI screenshots, real numbers, real outputs. Empty colorful blocks = decoration without content.

## Section 5 — Component flags

### ❌ Icons of mixed weights / styles
Page has Lucide (outline) + Heroicons (solid) + custom emoji.
- **Fix**: Single library. Single weight. Single size scale.

### ❌ Icons sized inconsistently
Some `h-4`, some `h-6`, some `h-8`, no system.
- **Fix**: Size scale: inline metadata 14, button 16, sidebar 20, feature 24.

### ❌ Lucide @ default `strokeWidth={2}` everywhere
Reads as v0 default.
- **Fix**: Use `1.5` or `1.75` for UI; `2` only for very small icons.

### ❌ Table with zebra stripes + full borders + centered text
Looks like Excel from 2008.
- **Fix**: No zebra. No inner verticals. Header `text-xs uppercase tracking-wider`. Row hover only.

### ❌ All buttons same height + same radius + same icon size
Even destructive actions look like "Sign up".
- **Fix**: Define button variants: primary / secondary / ghost / destructive / icon-only. Different visual treatment per variant.

### ❌ Spinner for every async state
Full-page spinners, button spinners, table spinners.
- **Fix**: Skeleton matching the actual layout. Button keeps width and changes label ("Creating workspace…").

## Section 6 — Motion flags

### ❌ Every section has scroll-reveal animation
Stagger fade-in on every card on the page.
- **Fix**: Save scroll-reveal for ONE deliberate section (hero or testimonial). The rest should appear immediately.

### ❌ Hover transitions @ 300ms+
Lazy fades that feel slow.
- **Fix**: 120ms hover, 80ms press, 160-220ms modal.

### ❌ Decorative Lottie animation
Generic abstract Lottie loops.
- **Fix**: Real product loop video, or no animation, or branded Rive.

### ❌ Aceternity background effects on app surface
"3D card", "background beams", "spotlight" on a dashboard.
- **Fix**: Reserve those for marketing hero only. App = quiet.

## Section 7 — Content / microcopy flags

### ❌ Generic SaaS verbs
"Boost", "Streamline", "Unlock", "Empower", "Supercharge", "Effortlessly".
- **Fix**: Specific product objects: "Spot failed Stripe webhooks before customers email you" beats "Streamline your workflow".

### ❌ Lorem ipsum or "John Doe" in screenshots
Mock data screenshots with `john.doe@example.com`.
- **Fix**: Real-ish names and real-ish content. `michael.chen@acme.co` and "Updated invoice for Q3" beats generic mock.

### ❌ "Please enter valid text" / "Required field"
Validation that says nothing.
- **Fix**: Tell user how to fix: "Use a slug with letters, numbers, or hyphens — no spaces."

### ❌ All CTAs say "Get Started"
- **Fix**: Specific actions: "Connect your Stripe", "Import your invoices", "Try with sample data".

## Section 8 — Edge state flags

### ❌ Empty state = "No data" + nothing
- **Fix**: Empty state = (1) why it's empty (2) next action (3) optional brand mark.

### ❌ Error = "Something went wrong"
- **Fix**: Error = (1) what failed (2) is it transient or my fault (3) retry / contact link / request id.

### ❌ 404 = generic Next.js default
- **Fix**: 404 keeps app shell, offers nav back, has personality (one well-written line).

### ❌ Spinner with no context
- **Fix**: Skeleton with shape, or action-named pending ("Saving…" not "Loading…").

## Section 9 — Trust signal flags

### ❌ Fake testimonials with stock avatars
- **Fix**: Real Twitter screenshots with handles. If you have none, omit testimonials entirely.

### ❌ "10,000+ customers" with no proof
- **Fix**: Show real customer logos OR specific numbers like "Used by 73 teams at YC W24 companies" OR omit metric entirely.

### ❌ 5-star reviews with no source
- **Fix**: Embed Product Hunt widget, G2 widget, or real Twitter quote. Source is the point.

## Section 10 — Polish flags

### ❌ Default Next.js favicon
The Vercel triangle.
- **Fix**: Custom favicon, single-color geometric, recognizable at 16×16.

### ❌ OG image is just the logo on gradient
Most-shared link = most-seen surface.
- **Fix**: Dynamic OG via `satori` showing the page title and a product detail. Template at `templates/og-template.tsx.tpl`.

### ❌ No dark mode (or dark mode is just `bg-slate-900` everywhere)
- **Fix**: Either commit (full dark mode with semantic tokens) or skip entirely. Half-done dark mode is worse than no dark mode.

### ❌ `<title>` is "App" or "Untitled"
- **Fix**: Title pattern: `Page Name — Product Name` for app routes, `Product Name — Specific outcome` for landing.

## Section 11 — CJK-specific flags (if `language ≠ en`)

See `cjk-typography.md` for full rules. Quick check:

### ❌ No Chinese font fallback declared
Browser picks random CJK font, gets serif on macOS but sans on Windows.
- **Fix**: Explicit fallback stack. See `cjk-typography.md`.

### ❌ Heading weight ≥ 700 on Chinese text
Bold Chinese characters at heading sizes get mushy.
- **Fix**: 500-600 weight max for CJK headings.

### ❌ English `tracking-tight` applied to Chinese
- **Fix**: `:lang(en)` selector to scope tracking-tight to English only.

## How to use this checklist

After generating any UI:

1. **Quickly scan Section 0 (meta-rules).** If any meta-rule fires, the page has structural AI taste — fix first.
2. **Scan sections 1-10** for ❌ red flags relevant to the current surface.
3. **If `language ≠ en`** in `.design-system.md`, scan Section 11.
4. **Output a 1-line audit summary** to the user: `Audit: 2 red flags found — H1 missing tracking variance, accent over-used in CTAs. Fixing.`
5. Apply fixes inline; don't ask the user unless the fix is opinionated (e.g., picking new accent color).

## What this checklist does NOT cover

- Code quality (lint, type errors) — that's standard tooling
- Accessibility (a11y) — use `chrome-devtools-mcp:a11y-debugging` skill
- Performance (LCP) — use `chrome-devtools-mcp:debug-optimize-lcp` skill
- Conversion / A/B optimization — that's PostHog territory

This checklist is purely about visual / textual / motion AI taste.
