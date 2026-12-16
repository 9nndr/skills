# Detection Rules

How to tell **new vs existing project**, and how to **infer 5 design dimensions** from an existing codebase.

## Step A: New project detection

A project is "new" if **any** of these signals fires. Otherwise it's "existing".

| Signal | Check |
|---|---|
| No `package.json` | `test -f package.json` fails |
| Trivial `package.json` | `dependencies` keys < 5, or only `next` + `react` + `react-dom` |
| Empty app dir | `find app -type f -name "*.tsx" -o -name "*.jsx" \| wc -l` ≤ 3 |
| Unchanged boilerplate | `app/page.tsx` still contains the Vercel logo or `Get started by editing` |
| Tiny git history | `git rev-list --count HEAD` < 5 (or `git rev-parse HEAD` fails → no commits at all) |
| No styling foundation | No `tailwind.config.*` AND no CSS variables in `app/globals.css` |

**Run order**: cheapest first. Stop on first hit.

```bash
# Single-command quick check (returns "new" or "existing"):
[ ! -f package.json ] && echo new && exit
[ "$(jq '.dependencies | length' package.json 2>/dev/null || echo 0)" -lt 5 ] && echo new && exit
[ "$(find app -type f \( -name '*.tsx' -o -name '*.jsx' \) 2>/dev/null | wc -l)" -le 3 ] && echo new && exit
grep -q "Get started by editing" app/page.tsx 2>/dev/null && echo new && exit
echo existing
```

## Step B: Inference sources (existing project only)

5 product-design dimensions, mapped to **where to look** and **what's inferable**.

### Dim 1 — Fonts

**Source**: `app/layout.tsx`, `app/layout.jsx`

**What to extract**:
- `import { X } from 'next/font/google'` → font names
- `import localFont from 'next/font/local'` → custom font filenames
- CSS variable names (`--font-X`)

**Confidence**: High. If `next/font` is used at all, this is authoritative.

**Fallback if missing**: Read `app/globals.css` for `font-family` declarations.

### Dim 2 — Color tokens

**Source**: `app/globals.css`, `tailwind.config.*`, `app/(.*?)/theme.css`

**What to extract**:
- CSS variables under `:root`, `.dark`, `@theme` blocks
- Tailwind v3 `theme.extend.colors` keys
- Look for `oklch(...)` (modern), `hsl(...)` (shadcn default), or hex values
- Identify which gray scale: `zinc` / `stone` / `neutral` / `slate` / `gray`

**Confidence**: High when CSS variables are present.

**Heuristic**:
- If `--accent` is single bright color (saturation > 60%) → product wants distinctive accent
- If all colors are neutral grays → product currently has no brand identity (flag this in inference report)
- If `slate` is dominant → likely v0/shadcn default; mention as "looks like unmodified default"

### Dim 3 — Component / UI library

**Source**: `package.json` → `dependencies`

**Library detection map**:

| Package | Implies |
|---|---|
| `@radix-ui/react-*` | shadcn or custom Radix-based UI |
| presence of `components/ui/` directory | shadcn copy-paste installed |
| `daisyui` in `devDependencies` | daisyUI plugin enabled |
| `antd` | Chinese B2B SaaS (high probability) |
| `@mui/material` | legacy / migration candidate |
| `@nextui-org/react` or `@heroui/react` | NextUI/HeroUI app |
| `@mantine/core` | Mantine app |
| `flowbite-react` | Flowbite |
| `@tremor/react` | analytics-heavy data product |
| `recharts` | custom charts |

**Confidence**: High.

### Dim 4 — Icon library

**Source**: `package.json` → `dependencies`

| Package | Library |
|---|---|
| `lucide-react` | Lucide (shadcn default) |
| `@phosphor-icons/react` | Phosphor |
| `@tabler/icons-react` | Tabler |
| `@heroicons/react` | Heroicons |
| `react-icons` | mixed library aggregator — flag as smell ("multi-library imports suggest no icon discipline") |

**Confidence**: High when one is present. If `react-icons` + another → strong AI/template smell, recommend consolidation.

### Dim 5 — Motion / animation library

**Source**: `package.json` → `dependencies`

| Package | Library |
|---|---|
| `motion` | Motion for React (current) |
| `framer-motion` | Framer Motion (legacy name — same library) |
| `gsap` | GSAP (heavy, marketing-only) |
| `@formkit/auto-animate` | Auto-Animate (list transitions) |
| `lottie-react` | Lottie (flag as AI-template-prone) |
| `@rive-app/react-canvas` | Rive (custom branded animation) |

### Dim 6 — Forms

| Package | Stack |
|---|---|
| `react-hook-form` + `zod` + `@hookform/resolvers` | Modern form stack |
| `formik` | Legacy — flag for migration |
| neither | No form discipline yet |

### Dim 7 — Tables / data

| Package | Tool |
|---|---|
| `@tanstack/react-table` | Headless table (recommended) |
| `@tanstack/react-virtual` | Row virtualization |
| `@tanstack/react-query` | Data fetching |

### Dim 8 — Language scope

**Source**: `package.json` + filesystem

| Signal | Implies |
|---|---|
| `next-intl` in deps | i18n configured, ask which locales |
| `i18n/` or `locales/` dir | i18n configured |
| Chinese characters in `app/**/*.tsx` (`grep -P '[\x{4e00}-\x{9fff}]'`) | Chinese product |
| Only ASCII in source | English-only (default assumption) |

**Confidence**: Medium. CJK characters in code are a strong positive signal; absence is weak negative signal.

## Step C: What's NOT inferable

These dimensions must be **asked**, because they cannot be reliably extracted from code:

| Dimension | Why not inferable |
|---|---|
| **Target user** | README often empty or marketing-fluff; can't read user's mind |
| **Visual reference** ("致敬哪个产品") | No code signal whatsoever |
| **Usage frequency** (daily/weekly/monthly) | Pure product-context question |
| **Business model** (self-serve / sales-led / one-time / free) | Pricing page may not exist yet |
| **Product posture** (operator/infra/founder-led/calm/editorial) | Subjective; user picks |

These map directly to the 5 Discovery questions in `discovery-questions.md`.

## Step D: Building the inference report

After running Steps A–C on an existing project, produce a report in this shape (paste into chat before asking remaining questions):

```
Detected from your codebase:
  fonts:         Geist + Geist Mono (next/font/google)
  gray scale:    zinc (CSS variables in globals.css)
  accent:        none set — currently using default shadcn
  ui base:       shadcn/ui (Radix primitives found in components/ui/)
  icons:         lucide-react
  motion:        not installed
  forms:         react-hook-form + zod
  tables:        @tanstack/react-table
  language:      English (no CJK characters found)

Still need 3 things to lock the preset:
  1. Who's the target user? (e.g., "Series-A backend engineers")
  2. Any visual references? (e.g., "Linear", "Stripe Dashboard")
  3. How often will users open it? (daily / weekly / monthly)
```

Do **not** report dimensions that are missing as if they were set — say "none set" or "not installed".

## Step E: When inference is ambiguous

Ambiguity cases:

| Case | Action |
|---|---|
| Two icon libraries imported (`lucide-react` + `react-icons`) | Flag as inconsistency, ask user to pick one |
| Tailwind theme defines colors but no CSS variables | Read both, note the source in report |
| Multiple fonts in `next/font` calls but only one used in `body` | Report all configured fonts, ask which is intended primary |
| `slate-900` is the dominant dark color | Note "looks like unmodified v0/shadcn default" in report; ask if user wants to keep |

Ambiguity must be reported, not silently resolved.

## Step F: Re-running detection

If user says "redo discovery" or "the preset is wrong":

1. Read existing `.design-system.md` to recover prior answers
2. Ask only what the user wants to change
3. Rewrite `.design-system.md`

Do **not** rerun the full 5-question flow if the user only wants to change one dimension.
