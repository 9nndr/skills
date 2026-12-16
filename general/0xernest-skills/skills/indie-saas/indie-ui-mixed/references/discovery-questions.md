# Discovery Questions

The 5-question Discovery flow run for new projects. After answers, write `<PROJECT_ROOT>/.design-system.md`.

## Principles

- **Ask only what can't be inferred.** Visual layer (font/color/icon/UI lib) is inferable from code; semantic layer (target user / reference / frequency / business model) must be asked.
- **One pass, not five.** Use `AskUserQuestion` with 4 questions in one batch. If you can fit Q5 too, do it; otherwise ask Q5 conditionally as a follow-up.
- **Concrete options beat archetypes.** "Like Linear" beats "Operator Tool". Always offer named-product options.
- **Reverse constraint matters.** Ask what they DON'T want to look like — this is high-information and rules out templates.

## The 5 questions

### Q1 — Target user

```
Question: 这个产品主要给谁用？
Header: 目标用户
Options:
  - Developer / engineer (devtool, infra, API consumers)
  - Business team / SMB owner (B2B SaaS, ops tools)
  - Consumer / general user (utility, content, productivity for masses)
  - Creator / prosumer (writers, designers, indie operators)
  - Mixed — describe yourself
```

This locks **density baseline**, **icon weight**, and **microcopy register** (technical vs warm vs editorial).

### Q2 — Visual reference (致敬对标)

```
Question: 你想致敬哪 1-2 个产品的视觉？
Header: 视觉对标
Options:
  - Linear / Vercel / Cursor (devtool, dark, high-density)
  - Stripe / Mercury / Notion (B2B SaaS, clean light, professional)
  - Granola / Things / Things 3 (calm productivity, warm, soft edges)
  - Substack / Posthog / Read.cv (editorial / content, large type)
  - Marc Lou / Shipfast (founder-led, playful, hand-drawn)
  - Custom — name them
```

**This is the most information-dense question.** A named reference resolves to a pre-filled preset YAML in `presets/`. If user picks `Linear`, load `presets/devtool-linear.yaml` directly.

### Q3 — Usage frequency

```
Question: 用户多久打开一次？这决定密度。
Header: 使用频率
Options:
  - High (daily multiple times — like an inbox or editor) → tight density, minimal decoration
  - Medium (weekly or for specific tasks) → balanced density
  - Low (monthly, billing, settings, one-off setup) → wide density, walk-through friendly
  - Marketing only (one-off visit) → airy, hero-driven
```

This **decouples density from product type** — a B2B tool used daily wants Linear-tight density, not Stripe-Dashboard-wide. Codex got this wrong; this question fixes it.

### Q4 — Language scope

```
Question: 主要语言场景？
Header: 语言
Options:
  - English only
  - Chinese only
  - Bilingual (en + zh)
  - Other (e.g., Japanese, Korean)
```

Determines:
- Font fallback stack (English-only can skip CJK fallback entirely)
- Default font (en-only can pick Geist freely; CJK forces fallback discipline)
- Letter-spacing rules (`tracking-tight` safe for en, dangerous for zh)
- Button padding scale (CJK needs +0.5 unit padding)

If `zh` or `bilingual` → also Read `references/cjk-typography.md` before any UI generation.

### Q5 — Business model (transition signal)

```
Question: 怎么收费？(决定 trust signals 和 pricing 设计)
Header: 商业模式
Options:
  - Self-serve subscription (credit card, instant signup)
  - Sales-led (book a demo, no public pricing)
  - One-time purchase (lifetime license, app store)
  - Free / open source
  - Not decided yet
```

Determines:
- Pricing page pattern (transparent table vs hidden vs single CTA)
- Trust signal style (GitHub stars + tweets vs enterprise logos vs reviews)
- Hero CTA wording ("Start free" vs "Talk to sales" vs "Buy now")
- Footer content (legal vs roadmap vs community)

## Optional Q6 — Reverse constraint

Ask ONLY if the user paused or hesitated on Q2, or if the inferred preset feels too generic:

```
Question: 有没有哪个产品你刻意不想像？
Header: 反向约束
Examples to offer:
  - antd / 国内企业后台
  - v0 / shadcn 默认
  - Aceternity-style flashy gradients
  - Material Design / Google products
  - Bootstrap-era SaaS
```

This rules out specific templates with surgical precision. Each "anti-reference" maps to forbidden patterns in the resulting `.design-system.md`.

## Optional Q7 — Posture (only if Q1+Q2 are ambiguous)

If Q1 says "Developer" but Q2 says "Granola", the user is mixing signals. Ask:

```
Question: 产品气质更偏哪个？
Header: 产品气质
Options:
  - Operator tool (键盘感、高密度、少装饰)
  - Developer infra (黑白几何、终端感、工程师审美)
  - Founder-led / personal (直白、人味、手绘元素)
  - Calm productivity (温和留白、安静、弱边框)
  - Editorial (大字、内容优先、杂志感)
```

## Question batching strategy

In `AskUserQuestion`, batch as:

**Batch 1 (always):** Q1, Q2, Q3, Q4 — 4 questions in one tool call

**Batch 2 (conditional on Batch 1 results):**
- If user didn't pick a known reference in Q2 → Q5 + Q7
- If user picked Linear/Stripe/etc. → just Q5
- If Q1+Q2 are coherent (devtool+Linear) → just Q5
- If Q1+Q2 conflict → Q5 + Q7

**Never** batch Q6 with the first batch — it's a follow-up only.

## After answers: resolution algorithm

```
1. Look for matching preset YAML:
   preset_file = presets/<archetype>-<reference>.yaml
   where archetype ∈ {devtool, b2b, consumer, creator, editorial}
   and reference is the lowercased product name from Q2

2. If preset_file exists → load as base
   Else → derive preset from Type × Frequency matrix in preset-matrix.md

3. Apply Q4 (language) overrides:
   - Add CJK fallback stack if language ≠ en
   - Adjust button padding if zh/bilingual

4. Apply Q5 (business model) overrides:
   - Set pricing.pattern = self_serve | sales_led | one_time | free
   - Set trust.signals accordingly

5. Apply Q6 anti-references to preset.forbidden[] list
   (e.g., "not like v0" → adds "rounded-2xl on dashboard panels" to forbidden)

6. Write to <PROJECT_ROOT>/.design-system.md using templates/design-system.md.tpl
```

## Confirming with the user

Before writing `.design-system.md`, show a 5-line summary and ask for OK:

```
Locking these design choices:
  Posture:    Devtool / Linear-inspired
  Density:    Tight (high-frequency use)
  Font:       Geist + Geist Mono
  Accent:     scorch orange (oklch 0.66 0.18 35)
  Icons:      lucide-react @ size scale {14/16/20/24}

Proceed? (y / change <dim>)
```

User can change any single dimension without re-running discovery.

## What NOT to ask

- ❌ "What color do you want?" — derive from Q1+Q2, don't make the user pick
- ❌ "Do you want dark mode?" — assume both, pick the default based on Q1 (devtool → dark default, consumer → light default)
- ❌ "Which font?" — same, derive from Q1+Q2+Q4
- ❌ "Tailwind v3 or v4?" — assume v4 unless inference shows v3
- ❌ "Should we use shadcn?" — always yes for the default stack; deviate only if user explicitly objects

Asking these makes the skill feel like a designer interrogation, not a 30-second setup.

## Edge cases

| Case | Handling |
|---|---|
| User answers all questions with "I don't know" | Default to `b2b-stripe` preset, note it's a starting point, offer to revisit later |
| User picks 3+ references | Take first 2, note the rest in `.design-system.md` notes section |
| User picks contradictory references (Linear + Marc Lou) | Ask Q7 to break the tie |
| User says "I want something completely custom" | Run all 5 + Q6 + Q7, mark preset as `custom` (no base YAML) |
| User refuses to answer | Skip discovery this session, use default stack inline; don't write `.design-system.md` |

Never write `.design-system.md` from partial answers — it must be a complete commitment or skipped entirely.
