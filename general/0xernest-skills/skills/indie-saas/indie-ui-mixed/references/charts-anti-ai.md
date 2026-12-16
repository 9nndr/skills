# Charts & Data Visualization Anti-AI

Charts are a separate AI-taste domain. Even on a polished page, a generic Recharts or Tremor default chart immediately marks the dashboard as "AI-generated SaaS template".

This file: how to render data visualizations that look like Linear / Vercel / Stripe Dashboard charts, not v0-default.

## AI-default chart signals

If your chart has 3 of these, it's an AI tell:

- ❌ Rainbow categorical palette (`#FF6384 / #36A2EB / #FFCE56 / #4BC0C0`)
- ❌ Rounded-corner bars on a bar chart
- ❌ Legend taking 30% of chart height at the bottom
- ❌ Y-axis showing every tick value
- ❌ Every data point with a dot/circle marker
- ❌ Grid lines on both axes at full opacity
- ❌ Tooltip with default white box + black border
- ❌ Axis labels in 12px bold
- ❌ Numbers without `tabular-nums`
- ❌ Default Tremor color (`tremor-brand-emphasis` which everyone uses)

## Reference aesthetic — what to aim for

Look at:

- **Linear analytics** — monochrome with one accent, minimal axes, inline values
- **Stripe Dashboard** — clean lines, tabular numerics, sparse grid
- **Vercel Analytics** — single accent color, no gradients, generous whitespace
- **PostHog dashboards** — readable density, sane colors
- **Mercury banking** — currency-first, no decoration

All of these share:
- Single accent color for current/selected/highlighted series
- Other series in gray scale (zinc-300 → zinc-500 progression)
- Sparse axis ticks (3-4 max on Y)
- No marker dots on continuous lines
- Inline labels instead of bottom legends when possible

## Library choice

### ✅ Recharts (recommended for most cases)

```bash
npm install recharts
```

**Pros**: Headless-ish, you control all styles, composable, works with any design system.
**Cons**: Requires hand-styling to look good.

Use Recharts when:
- You want full control over visuals
- You need to match a specific brand
- You only need a handful of chart types
- You're already in a custom-styled environment

### ⚠️ Tremor (recommended with heavy customization)

```bash
npm install @tremor/react
```

**Pros**: Pre-built dashboard components (Cards, Metric, AreaChart, BarChart all in a kit).
**Cons**: **Default styling is highly recognizable** — every Tremor demo looks the same.

Use Tremor when:
- Building a data-heavy app where speed matters
- You're willing to override `tremor-*` color variables to match your brand
- The product genuinely is an analytics product (built for charts first)

**Critical**: Override Tremor's color tokens in `globals.css`, don't ship defaults.

### ❌ Chart.js / D3.js (skip for SaaS dashboards)

- Chart.js: legacy, hard to style consistently with Tailwind
- D3.js: too low-level for product dashboards; use only for one-off visualizations

### ❌ ApexCharts / Highcharts

- Their default styling carries strong identity that's hard to override
- Highcharts costs money for commercial use

### ✅ Visx (for advanced cases)

- Airbnb's primitive layer over D3
- Use only if you outgrow Recharts

## Color rules

### Categorical data (e.g., comparing 3 segments)

```yaml
palette:
  primary:   oklch(0.66 0.18 35)    # YOUR accent
  secondary: oklch(0.65 0.04 95)    # gray-400
  tertiary:  oklch(0.78 0.03 95)    # gray-300
  more:      oklch(0.85 0.02 95)    # gray-200
```

NEVER use the categorical default `["#FF6384", "#36A2EB", "#FFCE56"]`.

Rule: only the CURRENT or SELECTED series gets the accent color. Others get a gray ramp.

### Time series (single metric over time)

```yaml
line_color: oklch(0.66 0.18 35)   # accent
fill_color: oklch(0.66 0.18 35 / 0.08)  # accent at 8% opacity for area
axis_color: oklch(0.65 0.04 95)   # gray-400, muted
grid_color: oklch(0.92 0.01 95 / 0.5)  # very subtle
```

### Comparison time series (e.g., this period vs previous)

```yaml
current_period:  oklch(0.66 0.18 35)   # accent, solid
previous_period: oklch(0.7 0.04 95)    # gray, dashed
```

NEVER two saturated colors for comparison. Always: 1 accent + 1 gray.

## Recharts implementation pattern

```tsx
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer, Area, AreaChart
} from 'recharts'

const COLORS = {
  accent: 'var(--accent)',
  axis: 'var(--muted-foreground)',
  grid: 'var(--border)',
}

<ResponsiveContainer width="100%" height={240}>
  <AreaChart data={data}>
    <CartesianGrid
      strokeDasharray="0"
      stroke={COLORS.grid}
      vertical={false}      // ← horizontal grid only
      opacity={0.5}
    />
    <XAxis
      dataKey="date"
      stroke={COLORS.axis}
      tick={{ fontSize: 11, fill: COLORS.axis }}
      axisLine={false}
      tickLine={false}
      tickFormatter={(v) => formatDate(v)}
    />
    <YAxis
      stroke={COLORS.axis}
      tick={{ fontSize: 11, fill: COLORS.axis }}
      axisLine={false}
      tickLine={false}
      tickCount={4}         // ← max 4 ticks
      tickFormatter={(v) => `$${v / 1000}k`}
    />
    <Tooltip
      content={<CustomTooltip />}
      cursor={{ stroke: COLORS.grid }}
    />
    <Area
      type="monotone"
      dataKey="revenue"
      stroke={COLORS.accent}
      strokeWidth={1.5}     // ← thin lines read as design, thick as default
      fill={COLORS.accent}
      fillOpacity={0.08}    // ← very low opacity
      dot={false}           // ← no markers
      activeDot={{ r: 3 }}  // ← small dot on hover only
    />
  </AreaChart>
</ResponsiveContainer>
```

Key choices:
- `strokeWidth={1.5}` — thin, deliberate
- `dot={false}` — no markers on the line
- `tickCount={4}` — sparse Y-axis
- `vertical={false}` on grid — horizontal only
- `axisLine={false}` + `tickLine={false}` — clean axes
- 11px tick font — readable but quiet

## Custom Tooltip pattern

Default Recharts tooltip is the worst-looking part. Custom it.

```tsx
function CustomTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null

  return (
    <div className="rounded-md border border-border bg-background/95 backdrop-blur-sm px-3 py-2 shadow-sm text-xs">
      <div className="text-muted-foreground font-mono">{label}</div>
      {payload.map((entry, i) => (
        <div key={i} className="flex items-center gap-2 tabular-nums">
          <span
            className="size-2 rounded-sm"
            style={{ backgroundColor: entry.color }}
          />
          <span className="text-foreground">
            {formatValue(entry.value)}
          </span>
        </div>
      ))}
    </div>
  )
}
```

## Bar chart specifics

### ❌ Default Recharts bar
- Rounded top corners on bars
- Default 0.8 padding ratio (bars too thin)

### ✅ Anti-AI bar
```tsx
<Bar
  dataKey="value"
  fill={COLORS.accent}
  radius={[2, 2, 0, 0]}     // ← rounded TOP only, 2px (subtle)
  // or: radius={0}          // ← fully rectangular for tightest devtool look
  maxBarSize={40}
/>
```

For stacked bars in time series, use accent + gray ramp:
```tsx
<Bar dataKey="current"  stackId="a" fill="var(--accent)" />
<Bar dataKey="previous" stackId="a" fill="oklch(0.85 0.02 95)" />
```

## Metric / number display

Charts are often paired with big metric numbers. These have their own anti-AI rules.

### ❌ AI-default metric

```tsx
<div className="rounded-lg p-6">
  <p className="text-sm text-muted-foreground">Revenue</p>
  <p className="text-3xl font-bold">$12,345.67</p>
  <p className="text-xs text-green-500">+12% from last month</p>
</div>
```

### ✅ Anti-AI metric

```tsx
<div className="space-y-1">
  <p className="text-xs uppercase tracking-wider text-muted-foreground">
    Revenue
  </p>
  <p className="text-2xl font-semibold tabular-nums tracking-tight">
    $12,345
    <span className="text-muted-foreground text-base font-normal">.67</span>
  </p>
  <p className="text-xs tabular-nums">
    <span className="text-emerald-600">↑ 12.4%</span>
    <span className="text-muted-foreground"> vs last month</span>
  </p>
</div>
```

Changes:
- Label is `uppercase tracking-wider` — design intent, not AI default
- Cents are de-emphasized — visual hierarchy
- `tabular-nums` everywhere for alignment
- Arrow icon `↑` is text, not Lucide — reads as part of the type
- Comparison phrasing is specific

## Sparklines

Inline mini-charts in tables. Common AI mistake: putting full charts where sparklines belong.

```tsx
import { LineChart, Line, ResponsiveContainer } from 'recharts'

function Sparkline({ data, trend }) {
  const color = trend === 'up' ? 'oklch(0.65 0.15 145)' : 'oklch(0.6 0.15 25)'
  return (
    <ResponsiveContainer width={80} height={20}>
      <LineChart data={data}>
        <Line
          type="monotone"
          dataKey="value"
          stroke={color}
          strokeWidth={1.5}
          dot={false}
        />
      </LineChart>
    </ResponsiveContainer>
  )
}
```

Use in tables for trend at a glance. No axes, no grid, no labels.

## Donut / pie charts

### ❌ AI default
- 5+ slices in different rainbow colors
- Legend taking up 40% of the chart area
- Large center hole filled with nothing
- Percentage labels OUTSIDE the donut

### ✅ Anti-AI donut
- Maximum 3-4 slices (combine smaller as "Other")
- Accent for largest slice, gray ramp for others
- Total value or "% of largest" in the center
- Inline labels with leader lines OR labels on hover only

If you have >4 categories, **use a bar chart instead**. Donuts are bad at >4 segments anyway.

## Heatmap / calendar visualization

GitHub-style activity heatmap is becoming a SaaS trend (Linear's command bar uses it). Don't AI-default it.

### ✅ Anti-AI heatmap

```yaml
empty_cell:   oklch(0.96 0.005 95)   # near-white
levels:
  level_1:    oklch(0.88 0.04 145)
  level_2:    oklch(0.75 0.09 145)
  level_3:    oklch(0.62 0.13 145)
  level_4:    oklch(0.48 0.16 145)   # darkest = accent or themed
gap:          1-2px between cells
border_radius: 2px (square-ish)
```

NEVER use GitHub green if your product isn't GitHub-adjacent. Use your accent's hue family.

## Tabular nums universal rule

All numeric data displays MUST use `tabular-nums`. No exceptions.

```css
.numeric, [data-numeric] {
  font-variant-numeric: tabular-nums;
}
```

Or Tailwind utility:
```tsx
<span className="tabular-nums">$1,234.56</span>
```

Without this, money like:
```
$1,234.56
$10,234.56
$100,234.56
```
will have misaligned digits in a list. Tabular nums fixes it.

## Empty states for charts

Empty chart should not be a blank box.

### ✅ Pattern

```tsx
{data.length === 0 ? (
  <div className="flex flex-col items-center justify-center h-60 text-center space-y-2">
    <BarChart3 className="size-8 text-muted-foreground/50" strokeWidth={1.5} />
    <p className="text-sm text-muted-foreground">
      No revenue data yet
    </p>
    <p className="text-xs text-muted-foreground/70">
      Connect Stripe to see your MRR here
    </p>
  </div>
) : (
  <ResponsiveContainer>...</ResponsiveContainer>
)}
```

State why empty + next action, never just "No data".

## Loading state for charts

### ✅ Pattern

```tsx
{loading ? (
  <div className="h-60 rounded-md bg-muted/30 animate-pulse" />
) : (
  <ResponsiveContainer>...</ResponsiveContainer>
)}
```

Pulse the same shape as the final chart container. Don't put a spinner where a chart will be.

## Tremor-specific overrides

If you must use Tremor, override these tokens in `globals.css`:

```css
@theme inline {
  --color-tremor-brand-emphasis: var(--accent);
  --color-tremor-brand: oklch(0.7 0.13 35);     /* accent at 70% chroma */
  --color-tremor-brand-subtle: oklch(0.85 0.06 35);
  --color-tremor-content: var(--foreground);
  --color-tremor-content-subtle: var(--muted-foreground);
  --color-tremor-background: var(--background);
}
```

Without these, all your Tremor charts look like Tremor demos.

## Audit checklist for any chart

Before shipping a chart, verify:

- [ ] Single accent color used for primary series
- [ ] Other series in gray scale (zinc/stone/neutral)
- [ ] `tabular-nums` on all numeric labels and tooltips
- [ ] Bars are not rounded (or only top-rounded by 2px)
- [ ] No markers on continuous lines
- [ ] Max 4 Y-axis ticks
- [ ] Horizontal grid only, opacity ≤ 0.5
- [ ] Custom tooltip (not default white box)
- [ ] Axis labels in 11-12px, muted color
- [ ] Strokewidth 1.5 on lines
- [ ] Empty state designed
- [ ] Loading state matches container shape
- [ ] Numbers formatted to user locale (not raw integers)
