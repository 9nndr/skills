# Registry De-AI Workflow

Copy-paste blocks from shadcn, Origin UI, Kokonut UI, Cult UI, Aceternity, Magic UI, Park UI, 21st.dev are convenient — and a **new AI taste source**. Even visually polished blocks become recognizable when 100 indie devs copy them unchanged.

This file: how to use these registries WITHOUT looking like 100 other indie sites.

## The decision: which registries to use

### ✅ Use freely with de-AI workflow

| Registry | What's good | Where to use |
|---|---|---|
| **shadcn/ui** | Component primitives, accessible | All surfaces — base UI library |
| **Origin UI** | shadcn-compatible variants, 10+ per component | When shadcn defaults feel generic |
| **Kokonut UI** | Modern card / animation variants | Marketing or signed-in dashboards |
| **Cult UI** | Distinctive components, animated | Marketing hero only |
| **Park UI** | Token-driven design system | Reference for tokens, don't copy components directly |
| **21st.dev** | Component directory | Browse for inspiration |

### ⚠️ Use only on marketing pages

| Registry | Why limit |
|---|---|
| **Aceternity UI** | Hero animations, background effects — too flashy for app surface |
| **Magic UI** | Same — beautiful but too decorative for daily-use tools |

### ❌ Skip (or treat as inspiration only)

| Registry | Why skip |
|---|---|
| **shadcn-landing / nextjs-saas-template** | Pre-assembled marketing templates that 1000 sites have shipped unchanged |
| **Generic free Figma templates ported to code** | Usually carry visual AI taste from the original Figma |
| **AI-generated UI from v0 without modification** | Skip without modification |

## The 4-step de-AI workflow

Apply to **every** block before it ships. No exceptions.

### Step 1 — Retoken

Replace registry-provided color classes with YOUR design system tokens.

```tsx
// ❌ Block as copied
<div className="bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-700">

// ✅ Retokenized
<div className="bg-background border border-border">
```

Find/replace at scale (after copying a block):

```bash
# In the copied file, replace literal colors with semantic tokens
# bg-white / bg-gray-50 → bg-background
# bg-gray-100 → bg-muted
# border-gray-200 → border-border
# text-gray-900 → text-foreground
# text-gray-500 → text-muted-foreground
```

### Step 2 — Re-radius

99% of blocks use `rounded-2xl` or `rounded-3xl`. Replace with your radius scale.

```tsx
// ❌ Block default
<div className="rounded-2xl shadow-xl">

// ✅ Aligned with design-system.md
<div className="rounded-lg">    // or rounded-md depending on context
```

Radius decisions per surface (from `preset-matrix.md`):

| Element | Devtool | B2B | Consumer | Creator |
|---|---|---|---|---|
| Control (button, input) | `rounded-md` (0.375rem) | `rounded-md` (0.5rem) | `rounded-lg` (0.625rem) | `rounded-md` (0.5rem) |
| Panel (card, section) | `rounded-md` (0.5rem) | `rounded-lg` (0.625rem) | `rounded-xl` (0.875rem) | `rounded-md` (0.625rem) |
| Modal / Dialog | `rounded-lg` (0.625rem) | `rounded-xl` (0.75rem) | `rounded-2xl` (1rem) | `rounded-lg` (0.75rem) |

Never `rounded-2xl` or `rounded-3xl` on dashboard panels in devtool/B2B.

### Step 3 — Remove one element

Every registry block has ONE element you can delete that makes it more distinctive — without losing function.

Common deletion candidates:

| Element | Why delete |
|---|---|
| The "Most Popular" pill on pricing | Forces user to read, signals confidence in your offer |
| The decorative gradient blob behind hero | Removes one of the most recognizable AI signals |
| The third feature row in a 3-column layout | Asymmetry beats symmetry every time |
| The badge above the H1 ("New ✨ AI-powered") | Reduces noise |
| The footer "Backed by" line with no logos | Either show real backers or remove entirely |
| Glow / spotlight effects on cards | Decorative, not functional |
| Animated underline on every link | One link can have it; not all |
| The "Trusted by 10,000+ teams" line with no proof | Remove or replace with a verifiable number |

### Step 4 — Replace content with real data

This is the highest-leverage step. AI-generated blocks ship with placeholder content that's instantly recognizable.

| ❌ Placeholder | ✅ Real |
|---|---|
| "Lorem ipsum dolor sit amet" | Actual product copy |
| "Acme Inc" company logos | Real customer logos OR remove |
| "John Doe — CEO at Acme" | Real Twitter quote with @handle OR remove |
| "$29 / month" pricing without context | Real prices with what's included |
| "Get Started" generic CTA | Specific: "Connect your Stripe", "Try with sample data" |
| Stock dashboard screenshot | Your product's actual UI |
| Random avatar from boring-avatars | Real GitHub avatars OR brand-aligned identicon |
| `user@example.com` in mock data | `chen.h@acme.dev`, real-feeling internal vocabulary |

### Step 5 (optional but recommended) — Audit against `anti-ai-checklist.md`

After applying steps 1-4, scan the block against the meta-rules (Section 0 in anti-ai-checklist). If it still trips a meta-rule (uniform weight, perfect grid, full saturation), you have one more pass to do.

## Block-by-block guidance

Common blocks copied from registries and the specific de-AI moves for each.

### Hero blocks

**Default**: centered H1 + subtitle + double CTA + dashboard screenshot in floating mac window.

**De-AI moves**:
- Remove the floating window chrome (just inline the screenshot)
- Replace double CTA with single specific CTA
- Replace H1 with a specific outcome statement
- Remove badge above H1
- Break alignment: text left, visual right-bleed

### Pricing blocks

**Default**: 3 cards equal width, "Most Popular" pill on middle, 6+ checkmarks per tier.

**De-AI moves**:
- Drop one card (use 2-tier or 1-tier)
- Remove "Most Popular" pill
- Reduce checkmarks to top 3 differentiators
- Add a single comparison line that matters: "Includes X" + "Doesn't include Y"
- If self-serve, show price prominently; if sales-led, hide pricing entirely

### Feature grid (bento)

**Default**: 6 colorful boxes with icon + heading + 2 lines of copy.

**De-AI moves**:
- Replace ≥3 boxes with REAL product UI screenshots
- Make ONE box dominant (2x size); demote others
- Vary box backgrounds: 1 with strong color, others muted
- Remove abstract icons; use product object screenshots

### Testimonial sections

**Default**: 3 cards with stock avatar + quote + name + title.

**De-AI moves**:
- Replace with real screenshots of Twitter / LinkedIn quotes (include the timestamp)
- OR remove entirely until you have real ones
- Single hero testimonial > three weak ones
- Include real handles linkable to source

### CTA / footer sections

**Default**: gradient background + "Ready to get started?" H2 + button.

**De-AI moves**:
- Replace gradient with solid color or noise texture
- Replace generic copy with specific outcome
- Optional: show what happens after CTA ("You'll see real product in 30 seconds — no credit card")

### Logo cloud / "Trusted by"

**Default**: 6 gray fake logos.

**De-AI moves**:
- If you have <3 real logos, REMOVE the section
- If you have 3-5, show them at their real colors, not muted
- If you have 6+, show them muted gray (the section is now scannable)
- Replace with: GitHub stars + real Product Hunt widget + 1-2 real tweets

### Form blocks

**Default**: clean shadcn form with default Inputs, default Buttons, default radio groups.

**De-AI moves**:
- Real labels (not placeholders-as-labels)
- Real helper text explaining constraints
- Real validation messages explaining how to fix
- Pending button state with specific copy ("Creating workspace…")
- Field-level error placement (not toast)

## Visual diff checklist

After copy-paste + de-AI, ask: does this block still look like it came from the registry?

Open the registry preview in a side tab and compare:
- **Different radius?** ✅
- **Different color tokens?** ✅
- **Different element count (you removed one)?** ✅
- **Different content (no lorem, no stock)?** ✅
- **Different layout / alignment?** ✅ (at least one of these)

If 4+ ✅, ship. If less, do one more pass.

## When to NOT use a registry block at all

Some surfaces are dangerous to copy-paste:

| Surface | Why dangerous |
|---|---|
| Hero | Most-seen, most-recognizable. Build custom for any product you're serious about. |
| Pricing | Conversion-critical. Off-the-shelf pricing blocks often hurt conversion. Custom from scratch. |
| Marketing nav | Defines your brand presence on every page. Custom. |
| 404 / empty states | Personality signals. Always custom. |

Use registries for:
- Form components (Input, Select, Checkbox, RadioGroup, Calendar)
- Overlays (Dialog, Popover, Tooltip, Toast, DropdownMenu, Command)
- Layout primitives (Tabs, Accordion, Collapsible)
- Tables (TanStack + your custom styles)

Do not use registries for hero/pricing/footer/404 — those are your brand surfaces.

## Storing your de-AI'd blocks

After de-AI'ing a block, consider saving it in your project's `components/blocks/` directory as your version. Don't re-de-AI the same block every time.

```
components/
├── ui/         # shadcn primitives (Input, Button, Dialog)
└── blocks/     # your de-AI'd, project-specific blocks
    ├── HeroProductDemo.tsx
    ├── PricingTwoTier.tsx
    └── TestimonialReal.tsx
```

This builds up a per-project library that's already on-preset.

## Cross-check with karpathy-guidelines

When de-AI'ing a block, also apply minimal-change principle:
- Don't add new dependencies just to customize the block
- Don't refactor unrelated code
- Each removed/changed line should be motivated by an anti-AI rule

If you find yourself rewriting 80% of the block, the block was wrong — find a different one or build custom.
