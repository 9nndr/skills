---
name: indie-ui-mixed
description: Diagnostic-first UI/UX system for indie Next.js SaaS that avoids the "AI-generated look" (v0 / shadcn-default / generic gradient hero). Asks 5 questions about product type, target user, visual reference, usage frequency, language scope, and business model — then locks a design preset (fonts/colors/icons/components/motion/density). Make sure to use this skill whenever the user starts a new Next.js project, picks a UI library, builds a landing or dashboard, complains their site "looks like every shadcn site / AI-generated", asks "shadcn vs daisyUI vs antd / which icon library / which font", wants to make their app visually distinctive, or needs a design system without a designer — even when they don't say "AI look" explicitly.
---

# Indie UI Mixed — Diagnostic Design System

This skill is a **diagnostic router**, not a fixed recipe. Indie SaaS UI fails in two ways:

1. **AI-template look** — full-shadcn + Inter + Lucide + `rounded-2xl` + centered hero
2. **Collage look** — random mix of Aceternity / Magic UI / shadcn / daisyUI without coherent product DNA

Both are solved the same way: **lock a design preset early based on product semantics, then execute everything against that preset**. This skill drives that decision and writes it to `.design-system.md` in the project root.

## Entry routing

When this skill is invoked, run these steps **in order**:

### Step 1 — Check for locked preset

```
Read <PROJECT_ROOT>/.design-system.md
```

- **Exists** → load the preset block, apply to current task, end routing
- **Does not exist** → continue to Step 2

### Step 2 — Detect new vs existing project

Apply rules in `references/detection-rules.md`. Quick decision:

- **New project** (any signal): no `package.json` / minimal deps / `app/` < 3 files / git history < 5 commits / unchanged create-next-app boilerplate → **Step 3: Discovery**
- **Existing project**: substantial code, established tokens → **Step 4: Inference**

### Step 3 — Discovery (new project)

Run the 5-question flow in `references/discovery-questions.md`. After the user answers:

1. Resolve answers to a preset using `references/preset-matrix.md`
2. If the user named a visual reference (e.g., "Linear") and a preset YAML exists in `presets/<archetype>-<reference>.yaml`, use it as the base
3. Write `<PROJECT_ROOT>/.design-system.md` from `templates/design-system.md.tpl`
4. Apply preset to the current task

### Step 4 — Inference (existing project)

Apply rules in `references/detection-rules.md` to read:

- `package.json` → icon lib, UI lib, motion lib, charts lib, forms lib
- `app/layout.tsx` or `app/layout.jsx` → fonts loaded via `next/font`
- `app/globals.css` + `tailwind.config.*` → color tokens, radius, spacing
- `components/ui/` → shadcn presence
- `README.md` → product description (extract target user + product type)

**Inference outcome**:

| Coverage | Action |
|---|---|
| All 5 product-semantic dims inferable (rare) | Silently generate `.design-system.md`, proceed |
| **Visual layer inferred, semantic layer missing** (typical) | Tell user what was detected, ask only the 3 missing semantic questions |
| Most dims missing | Fall back to full Step 3 Discovery |

## Preset conflict handling

If the user's current request **contradicts** the locked preset (e.g., preset says "no Aceternity" but user asks "add an Aceternity background effect"):

- **Action**: do it for this task, with a one-line note: `Note: this conflicts with the locked Devtool preset (no decorative animations on App surface). Applied as a one-off; preset unchanged.`
- **Do not** silently violate preset
- **Do not** refuse the user

To permanently update the preset, user must say something like "update the design system to allow X".

## What the skill loads from references

| When | Read this |
|---|---|
| Routing (every invocation) | This SKILL.md only |
| New project, running Discovery | `references/discovery-questions.md` + `references/preset-matrix.md` |
| Existing project, inference | `references/detection-rules.md` |
| Anti-AI audit after generating UI | `references/anti-ai-checklist.md` |
| Chinese/bilingual product | `references/cjk-typography.md` (always also read for `language: zh` or `bilingual`) |
| Using a shadcn/Origin/Aceternity block | `references/registry-de-ai.md` |
| Building a chart / data viz | `references/charts-anti-ai.md` |
| Generic anti-patterns (font/library traps) | `references/anti-patterns.md` |

## Templates

Used during Discovery write or when scaffolding:

- `templates/design-system.md.tpl` — the locked preset file
- `templates/tokens.css.tpl` — Tailwind v4 `@theme` token starter (marketing + app dual layer)
- `templates/motion-presets.ts.tpl` — Motion for React variants (panel/dialog/list)
- `templates/og-template.tsx.tpl` — satori dynamic OG image

## Presets (pre-filled bases)

Use as starting point during Discovery if user names a matching reference:

- `presets/devtool-linear.yaml` — devtool + Linear archetype
- `presets/b2b-stripe.yaml` — B2B SaaS + Stripe Dashboard
- `presets/consumer-granola.yaml` — consumer/prosumer + Granola
- `presets/creator-substack.yaml` — editorial + Substack

## Core principles (apply to every preset)

1. **One product = one preset.** Cross-product variation comes from the preset, not from chaotic per-page choices.
2. **Marketing vs App vs Settings have different density and motion budgets**, but all share the same color/font/icon system.
3. **Specificity beats polish.** A specific product object (`MRR / webhook / commit`) beats a generic "Powerful analytics" headline every time.
4. **Default Removal Budget**: every shadcn / Origin / Aceternity component copied in must have **at least one default changed** (radius, padding, border, focus ring, motion, or icon size) before it ships.
5. **Preset is gravity, not law.** Each preset reserves a non-conforming element budget (1 hand-drawn arrow, 1 off-preset accent, 1 surprising microcopy) to prevent the preset itself from becoming the next template.

## Layer model (what each layer owns)

| Layer | Owns | Lock during Discovery? |
|---|---|---|
| **0. Philosophy** | Product posture, target user, references | Yes |
| **1. Foundation** | Fonts, color tokens, spacing, radius | Yes |
| **2. Components** | Icon library, UI base (shadcn+Radix), table, forms, command | Yes |
| **3. Interaction** | Motion library, timings, route transitions | Yes |
| **4. Content patterns** | Hero / Pricing / Tables / Forms / Edge states | Decided per surface using locked tokens |
| **5. Polish** | Favicon, OG, 404, brand motif | Lock motif during Discovery; rest follows |

Surfaces (Marketing / App / Settings / Onboarding / Pricing / Docs) cross-cut these layers — same tokens, different density. See `references/preset-matrix.md`.

## Default stack (when no preset reason to deviate)

```
Framework      next 15 + react + react-dom
Styling        tailwindcss v4 + tw-animate-css + clsx + tailwind-merge + cva
Tokens         tweakcn (OKLCH, shadcn CSS variables)
UI base        shadcn/ui copy-paste + @radix-ui/react-*
Icons          lucide-react (size scale: inline 14 / ui 16 / sidebar 20 / feature 24, stroke 1.75)
Fonts          next/font/google → Geist + Geist Mono
Motion         motion (NOT framer-motion — package renamed)
Forms          react-hook-form + zod + @hookform/resolvers
Toast          sonner
Command        cmdk
Tables         @tanstack/react-table + @tanstack/react-virtual
Data           @tanstack/react-query
Dates/numbers  date-fns + react-day-picker + react-number-format
OG/SEO         satori + @vercel/og + next/image
```

Presets override individual lines. Never override all of them at once — that defeats the diagnostic purpose.

## What the skill does NOT do

- Generate finished components — that's `frontend-design` skill's job
- Run a Chrome browser to verify visuals — use `webapp-testing` skill or `/verify` after generation
- Replace `karpathy-guidelines` for code minimality during implementation

This skill defines **what should be built**. Other skills handle **how to build it**.
