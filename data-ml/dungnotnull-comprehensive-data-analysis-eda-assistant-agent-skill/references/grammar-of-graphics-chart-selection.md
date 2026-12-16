# Grammar of Graphics - Chart Selection Rules

**Source:** L. Wilkinson (2005), *The Grammar of Graphics* (2nd ed.), Springer;
plus Cleveland (1985) and Tufte (2001) for perceptual/data-ink principles.

## Selection rules (implemented in `tools/visualization_selector`)
- **Univariate**
  - numeric continuous -> histogram (shape).
  - numeric discrete, low cardinality -> bar of counts.
  - boolean -> bar of counts.
  - categorical, <=30 levels -> bar of counts (sorted by frequency).
  - categorical, >30 levels / text -> top-20 value counts.
  - datetime -> sorted line (count over time).
  - identifier -> none (excluded).
- **Bivariate**
  - numeric x numeric -> scatter (+ trend line; beware Anscombe).
  - categorical x categorical -> grouped/stacked bar.
  - categorical (<=8 levels) x numeric -> boxplot; many levels -> violin.
  - datetime x anything -> line.
- **Multivariate**
  - >=2 numeric -> correlation heatmap (Pearson).
  - 3-10 numeric -> pair plot (SPLOM).
  - focus scatter on the single strongest measured relationship.

## Perceptual principles (cite when justifying a chart)
- Maximize data-ink ratio; minimize chartjunk (Tufte).
- Order categorical bars by frequency, not alphabetically (Cleveland).
- Prefer position/scale encodings over length/angle/color for accuracy.
- Use color redundantly with another encoding; never color-only for precise
  comparison (colorblind safety).

## Rule
Every chart the skill recommends MUST carry a `rationale` citing these rules.
