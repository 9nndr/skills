# CJK Typography

Read whenever `.design-system.md` has `language: zh` or `language: bilingual`. Most English-first font advice **breaks on Chinese**; this file documents the deltas.

## Why CJK needs special handling

- Chinese/Japanese characters are square-shaped with consistent visual weight — they don't behave like Latin glyphs
- Most Latin font properties (negative tracking, italic, weight extremes) either don't work or actively damage CJK rendering
- Mixed CJK+Latin text needs explicit fallback rules — browser defaults give inconsistent results across OS
- Tailwind defaults are Latin-optimized; need overrides for CJK

## Font fallback stack (the one you must get right)

```css
/* app/globals.css */
body {
  font-family:
    var(--font-geist-sans),         /* Latin chars + numerics */
    "PingFang SC",                  /* macOS / iOS Chinese (Simplified) */
    "PingFang TC",                  /* macOS / iOS Chinese (Traditional) */
    "Hiragino Sans GB",             /* macOS fallback for Chinese */
    "HarmonyOS Sans SC",            /* Huawei devices */
    "Source Han Sans SC",           /* Linux / Adobe / Google Noto SC */
    "Noto Sans SC",                 /* Web font fallback */
    "Microsoft YaHei",              /* Windows (default Chinese) */
    -apple-system, system-ui, sans-serif;
}
```

**Order matters**:
- Latin font first: ensures Latin chars and numbers render in Geist (or whatever you picked)
- macOS/iOS native fonts before Windows: better default visuals
- Web-loaded fonts (Noto Sans SC) before generic fallbacks: more consistent across OS
- `system-ui` last: catch-all

## Tailwind v4 setup

```css
@theme inline {
  --font-sans:
    var(--font-geist-sans),
    "PingFang SC",
    "HarmonyOS Sans SC",
    "Source Han Sans SC",
    "Noto Sans SC",
    "Microsoft YaHei",
    -apple-system, system-ui, sans-serif;
}
```

Use `font-sans` class everywhere — no need for separate CJK class.

## Font weight rules

### ❌ Don't use Latin's weight scale 1:1

| Weight | Latin (Inter/Geist) | CJK (PingFang/思源) |
|---|---|---|
| 400 (Regular) | Body text | ✅ Body text |
| 500 (Medium) | Subheading | ✅ Subheading, emphasis |
| 600 (Semibold) | H3 / button | ✅ H3, H2 in some cases |
| 700 (Bold) | H2 / H1 | ⚠️ Can look mushy at heading sizes — see below |
| 800+ (Extra bold) | Display H1 | ❌ Often unreadable — strokes merge |

### ✅ CJK heading weight recommendation

```css
/* Headings — use 500-600, not 700+, for CJK */
h1 { font-weight: 600; }   /* not 700/800 */
h2 { font-weight: 600; }
h3 { font-weight: 500; }
```

Test on actual Chinese OS device (or remote browser stack). Bold CJK on macOS looks fine but on Windows ClearType can become illegible.

## Letter spacing (tracking)

### ❌ `tracking-tight` (-0.025em) breaks Chinese

Negative letter-spacing compresses Chinese characters into each other. `模型` becomes one mushy blob.

### ✅ Apply tracking-tight only to English

```css
/* Tailwind utility approach */
.font-tight-en {
  letter-spacing: -0.02em;
}

/* Or scope via :lang() in CSS */
h1:lang(en) { letter-spacing: -0.025em; }
h1:lang(zh) { letter-spacing: 0; }
```

```tsx
// In JSX, wrap mixed content:
<h1>
  <span lang="en">{englishPart}</span>
  <span lang="zh">{chinesePart}</span>
</h1>
```

### ✅ Slight positive tracking on CJK body works

```css
body:lang(zh) { letter-spacing: 0.02em; }
```

Improves readability at small sizes. Test before applying — depends on font.

## Line height

CJK characters have consistent visual height — they need MORE line-height than Latin, not less.

| Latin (Inter/Geist) | CJK |
|---|---|
| `leading-tight` (1.25) | Avoid — too cramped |
| `leading-snug` (1.375) | Minimum |
| `leading-normal` (1.5) | Good for body |
| `leading-relaxed` (1.625) | Good for prose |
| `leading-loose` (2.0) | Excessive |

### Recommended baseline for CJK

```css
:lang(zh) p { line-height: 1.75; }     /* prose */
:lang(zh) h1,
:lang(zh) h2 { line-height: 1.4; }     /* headings */
:lang(zh) li { line-height: 1.7; }     /* lists */
```

For Tailwind: use `leading-relaxed` for body, `leading-snug` for headings (CJK heading line-height is less critical than body).

## Button padding (CJK takes more horizontal space)

Chinese characters are visually wider per character than Latin. A 4-character button label takes ~80% the width of an 8-character English label.

```tsx
// Latin button
<button className="px-4 py-2">Submit</button>

// CJK or mixed — needs more horizontal padding
<button className="px-5 py-2">提交申请</button>
```

### Rule

Default button paddings:
- English-only: `px-4`
- CJK or bilingual: `px-5` minimum
- Wide-density (consumer/wide preset): `px-6` for CJK

This prevents 2-character Chinese buttons from looking cramped against 6-character English buttons in mixed UI.

## Numerics and money

Use `tabular-nums` ALWAYS for any data display. CJK fonts have variable-width number fallback that ruins table alignment.

```css
.numeric { font-variant-numeric: tabular-nums; }
```

Or Tailwind:

```tsx
<td className="tabular-nums">¥12,345.67</td>
```

For currency mixed with CJK:

```tsx
{/* GOOD — separate Latin and CJK contexts */}
<span>
  <span className="font-mono tabular-nums">¥12,345</span>
  <span className="text-muted-foreground"> · 已结算</span>
</span>
```

## OpenType features

CJK fonts don't use most Latin OpenType features. Disable them to prevent surprises:

```css
body {
  font-feature-settings:
    "kern" 1,     /* keep kerning */
    "liga" 0,     /* disable ligatures — breaks some CJK fonts */
    "halt" 0;     /* don't half-width Chinese punctuation by default */
}
```

For Chinese punctuation that needs to look more compact (half-width):

```css
.punctuation-half { font-feature-settings: "halt" 1; }
```

Use sparingly — only on overflowing buttons or tight tables.

## Mode-specific font choices

### Devtool / B2B (work apps)

```yaml
fonts:
  latin: Geist  # or Inter Variable
  cjk_fallback: "PingFang SC", "HarmonyOS Sans SC", "Source Han Sans SC"
  mono: Geist Mono  # Latin only, no CJK mono needed
```

`Source Han Sans SC` (思源黑体) is the best free CJK fallback — Adobe + Google co-development.

### Consumer / Calm Productivity

```yaml
fonts:
  latin: Geist or Inter
  cjk_fallback: "PingFang SC", "Hiragino Sans GB", "Source Han Sans SC"
```

Hiragino Sans GB on macOS reads softer than PingFang — preferred for consumer warm aesthetic.

### Creator / Editorial

```yaml
fonts:
  latin_display: Instrument Serif or GT Sectra
  latin_body: Geist or Inter Text
  cjk_fallback: "Source Han Serif SC", "Songti SC"  # serif for editorial
```

For long-form Chinese reading, serif (思源宋体 / Songti) reads better than sans. Use serif only on article body, sans on UI chrome.

### Founder-led / Marketing-heavy

```yaml
fonts:
  latin: Geist + Instrument Serif (display)
  cjk_fallback: standard PingFang stack
  optional_brand: "霞鹜文楷" (LXGW WenKai) for hand-feel
```

霞鹜文楷 (LXGW WenKai) is free, has a hand-written feel — great for indie founder products. Bundle as web font.

### Headlines with mixed CJK + English

```tsx
<h1 className="text-4xl font-semibold leading-tight">
  Build SaaS, but make it
  <span className="font-serif italic text-accent">faster</span>
  ——这是面向独立开发者的工具
</h1>
```

Notes:
- `font-semibold` (600) works for both Latin and CJK
- `leading-tight` is okay because the heading is mostly English
- The Chinese clause inherits the same font-weight gracefully
- If 50%+ of the heading is Chinese, change to `leading-snug`

## Punctuation rules

### Spaces around English in Chinese text

Convention: put thin spaces around inline English.

```
推荐使用 Geist 作为主字体。
```

NOT:

```
推荐使用Geist作为主字体。     ❌ cramped
推荐使用  Geist  作为主字体。  ❌ excessive
```

If you can't get the thin-space character, regular space is fine. For automated rendering, consider [pangu.js](https://github.com/vinta/pangu.js):

```bash
npm install pangu
```

```ts
import pangu from 'pangu'
pangu.spacingText('推荐使用Geist作为主字体')
// → "推荐使用 Geist 作为主字体"
```

### Quotation marks

Chinese uses 「」 or 『』 (Traditional) and "" or "" (Simplified).
English uses " " or ' '.

In mixed content:

```
他说"this is fine"，但实际上不对。  ✅ English quotes for English text
他说"这样可以"，但其实不对。        ✅ Chinese quotes for Chinese text
```

Don't mix — pick the language of the quoted content.

## Common AI-generated CJK mistakes

| ❌ Pattern | ✅ Fix |
|---|---|
| `font-bold` (700+) on Chinese H1 | `font-semibold` (600) |
| `tracking-tight` on Chinese heading | `tracking-normal` or scope to `:lang(en)` |
| Single English font, no CJK fallback | Full fallback stack |
| `leading-tight` on Chinese paragraph | `leading-relaxed` (1.625) or `leading-loose` |
| Mixed full-width / half-width punctuation | Pick one based on content language |
| English `px-4` button with CJK label | `px-5` minimum for CJK |
| Pure CJK in `tabular-nums` table cells | Numbers and CJK in separate spans |

## Testing

After applying CJK rules, test:

1. **Cross-OS**: macOS Safari, Windows Chrome, iOS Safari, Android Chrome
2. **Three text lengths**: 4-char button (`确认`), 12-char headline, 60-char paragraph
3. **Mixed content**: paragraph with 30% English embedded in Chinese
4. **Numbers**: table column with mixed positive/negative monetary values

`webapp-testing` skill (Playwright) supports `--locale=zh-CN` for emulating Chinese browsers.
