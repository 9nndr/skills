# Design System Lock File

> Written by `indie-ui-mixed` skill on {DATE}. Do not edit manually unless you know what you're doing — instead, ask the skill to update.

This file locks the design decisions for this project. Any UI work in this codebase must conform to this file. The `indie-ui-mixed` skill reads this on every invocation.

## Product Identity

```yaml
type: {devtool | b2b | consumer | creator | editorial}
target_user: "{free-text description, e.g., 'Series-A backend engineers shipping APIs'}"
reference: ["{primary reference, e.g., Linear}", "{optional secondary, e.g., Vercel}"]
posture: {operator | infra | founder_led | calm | editorial}
frequency: {high | medium | low | marketing_only}
language: {en | zh | bilingual | other}
business_model: {self_serve | sales_led | one_time | free | undecided}
```

## Locked Preset

### Fonts

```yaml
display: "{font name, e.g., Instrument Serif — or 'none' if no display font}"
body: "{font name, e.g., Geist}"
mono: "{font name, e.g., Geist Mono — or 'none'}"
cjk_fallback: "{full font-family fallback string if language ≠ en, else 'n/a'}"
loading_source: "{next/font/google | next/font/local | self-hosted | system}"
```

### Colors (OKLCH)

```yaml
gray_scale: {zinc | stone | neutral | slate}
accent_hue: "{e.g., 'scorch orange' or 'matcha green' — human name}"
accent_oklch: "oklch({L} {C} {H})"
default_mode: {light | dark | both}

tokens:
  light:
    background:        "oklch(0.985 0.003 95)"
    foreground:        "oklch(0.18 0.004 95)"
    surface:           "oklch(0.97 0.003 95)"
    surface_raised:    "oklch(1 0 0)"
    border:            "oklch(0.9 0.004 95)"
    muted:             "oklch(0.94 0.004 95)"
    muted_foreground:  "oklch(0.5 0.004 95)"
    ring:              "{accent_oklch}"
    accent:            "{accent_oklch}"
    success:           "oklch(0.58 0.14 145)"
    warning:           "oklch(0.76 0.14 80)"
    danger:            "oklch(0.58 0.2 28)"
    info:              "oklch(0.62 0.13 250)"
  dark:
    background:        "oklch(0.13 0.004 95)"
    foreground:        "oklch(0.94 0.003 95)"
    surface:           "oklch(0.16 0.004 95)"
    surface_raised:    "oklch(0.19 0.004 95)"
    border:            "oklch(0.25 0.004 95)"
    muted:             "oklch(0.21 0.004 95)"
    muted_foreground:  "oklch(0.6 0.004 95)"
    ring:              "{accent_oklch_dark}"  # accent +10% lightness for dark
    accent:            "{accent_oklch_dark}"
    # ...same semantic colors, adjusted lightness

accent_pixel_budget: 0.05  # max 5% of any page's pixels can be accent color
```

### Components

```yaml
icon_library: lucide-react
icon_sizes:
  inline: 14
  ui: 16
  sidebar: 20
  feature: 24
icon_stroke: 1.75

ui_base: "shadcn + @radix-ui/react-*"
table: "@tanstack/react-table + @tanstack/react-virtual"
forms: "react-hook-form + zod + @hookform/resolvers"
toast: sonner
command: cmdk
charts: recharts  # or 'tremor' or 'none'
data: "@tanstack/react-query"
dates: date-fns
numbers: react-number-format
calendar: react-day-picker
```

### Motion

```yaml
library: motion  # NOT framer-motion (package renamed)

timings:
  hover_ms: 120
  press_ms: 80
  modal_ms: 180
  toast_ms: 160
  popover_ms: 140
  page_transition: minimal  # or 'none' for tight devtool apps

allowed:
  - micro-interactions on buttons (scale 0.97 on press)
  - skeleton on route loading
  - modal/popover entrance via Motion variants
  - optimistic UI updates

forbidden_on_app_surface:
  - scroll-reveal animations
  - decorative parallax
  - Aceternity background effects
  - Lottie animations
  - 500ms+ fades
```

### Density

```yaml
marketing:
  section_py: 24             # rem-equivalent: py-24
  text_base: 18              # text-lg
  heading_max: text-6xl
  content_max_width: 72rem   # max-w-6xl

app:
  row_height_px: 32-36
  text_base: 14              # text-sm
  padding_panel: p-3
  sidebar_width: 14rem       # w-56
  gap_default: gap-3

settings:
  field_height_px: 36-40
  text_base: 15
  section_gap: space-y-8

# Use airy/wide for marketing, tight for app
density_baseline_from_frequency: tight  # or balanced / wide / airy
```

### Radius scale

```yaml
control: 0.375rem   # button, input
panel: 0.5rem      # card, section
modal: 0.625rem    # dialog
pill: 9999px       # badge, chip
```

## Surface Rules

Different page surfaces follow different sub-rules within this preset.

### Marketing

- Density: airy
- Allow display font, gradient (low saturation), product screenshots
- Hero: NOT centered-H1-double-CTA template
- Trust signals: real only or omit

### App / Dashboard

- Density: tight
- No display font, no gradients, no decorative animation
- Tables: TanStack + virtualization for >50 rows
- Command palette REQUIRED for power-user surfaces

### Settings

- Density: medium
- Layout: stacked sections, NOT card-stacked
- Confirmation for destructive actions
- Inline editable fields with explicit save state

### Onboarding

- Max 3 steps
- First value before full data entry
- Empty states: brand-aligned, NOT generic illustration

### Pricing

- Pattern depends on business_model (see below)
- Forbidden: 3-column equal-width with "Most Popular"

### Pricing pattern by business model

```yaml
self_serve:    {single_plan_usage | two_tier | compact_comparison}
sales_led:     {single_cta_no_price}
one_time:      {receipt_style | single_price_block}
free:          {omit_or_zero_dollar_block}
```

## Forbidden Patterns (project-specific)

Beyond the universal anti-AI checklist, this preset specifically forbids:

```yaml
# From discovery answers, especially Q6 (anti-references)
- "{e.g., 'rounded-2xl on dashboard panels' (forbidden because anti-ref = v0)}"
- "{e.g., 'purple gradient hero' (forbidden because anti-ref = generic AI)}"
- "{e.g., 'antd-blue accent' (forbidden because anti-ref = 国内企业后台)}"
- "{add others derived from preset constraints}"
```

## Required brand micro-assets

These must exist before considering the project "done":

```yaml
favicon:
  status: pending  # or 'shipped'
  notes: "Single-color geometric, recognizable at 16x16"

logo_mark:
  status: pending
  notes: "{description, e.g., 'Wordmark + abstract glyph'}"

og_image_template:
  status: pending
  source: "app/opengraph-image.tsx (satori-generated, branded)"

motif:
  status: pending
  description: "{e.g., 'Hand-drawn underline accent, used on hero + 404'}"
  appears_in: []  # list of routes/components where motif is repeated

product_screenshot_style:
  status: pending
  notes: "{e.g., 'No mac chrome, full-bleed, on accent-tinted background'}"
```

## Non-Conforming Element Budget

Each preset reserves a budget for ONE deliberately off-preset element per page or section. This prevents the preset from becoming the next template.

```yaml
allowed_quirks:
  - "One hand-drawn arrow or annotation on marketing landing"
  - "One off-preset accent color in 404 or special-occasion banner"
  - "One unusual font size break in editorial sections"

placement_notes: "{where these have been used so far, to avoid stacking quirks}"
```

## Update log

```
{DATE} — preset created via indie-ui-mixed Discovery
{DATE} — {what changed and why}
```

## Notes for the skill

When this file is detected on subsequent skill invocations:

1. Load the entire preset
2. Apply to the current task
3. If user requests something contradicting the preset, follow the conflict-handling rule (one-off with notice; preset unchanged unless user says "update the design system")
4. Each meaningful change here MUST be logged in `Update log`

For revisions: re-run discovery only for the dimensions the user wants to change. Keep the rest.
