# Fonts and type systems

Choose one T01–T10 pairing for the surface. Paste its CSS at the top of the adopting project's stylesheet. These requests are optional delivery examples. Use the given fallback stacks or equivalent licensed local WOFF2 files offline. Use accent tokens for emphasis and check their role before setting text on them.

## T01 Swiss

```css
@import url("https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@200..800&family=IBM+Plex+Mono:wght@400;600&display=swap");
:root {
  --font-display: "Plus Jakarta Sans", system-ui, sans-serif;
  --font-body: "IBM Plex Mono", ui-monospace, monospace;
  --display-weight: 700; --body-weight: 400;
  --canvas: #FAF9F6; --ink: #111111; --accent: #E11D48;
}
```

[Plus Jakarta Sans](https://fonts.google.com/specimen/Plus+Jakarta+Sans) · [IBM Plex Mono](https://fonts.google.com/specimen/IBM+Plex+Mono)

## T02 Industrial

```css
@import url("https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300..700&family=JetBrains+Mono:wght@100..800&display=swap");
:root {
  --font-display: "Space Grotesk", system-ui, sans-serif;
  --font-body: "JetBrains Mono", ui-monospace, monospace;
  --display-weight: 650; --body-weight: 400;
  --canvas: #E6E7E2; --ink: #18181B; --accent: #FF4D00;
}
```

[Space Grotesk](https://fonts.google.com/specimen/Space+Grotesk) · [JetBrains Mono](https://fonts.google.com/specimen/JetBrains+Mono)

## T03 Archival Print

```css
@import url("https://fonts.googleapis.com/css2?family=Instrument+Serif&family=Source+Serif+4:opsz,wght@8..60,200..900&display=swap");
:root {
  --font-display: "Instrument Serif", Georgia, serif;
  --font-body: "Source Serif 4", Georgia, serif;
  --display-weight: 400; --body-weight: 400;
  --canvas: #F5F0E6; --ink: #231F20; --accent: #B45309;
}
```

[Instrument Serif](https://fonts.google.com/specimen/Instrument+Serif) · [Source Serif 4](https://fonts.google.com/specimen/Source+Serif+4)

## T04 Neo-Brutalist

```css
@import url("https://fonts.googleapis.com/css2?family=Syne:wght@400..800&family=Space+Mono:wght@400;700&display=swap");
:root {
  --font-display: "Syne", system-ui, sans-serif;
  --font-body: "Space Mono", ui-monospace, monospace;
  --display-weight: 800; --body-weight: 400;
  --canvas: #FFFFFF; --ink: #000000; --accent: #CCFF00;
}
```

[Syne](https://fonts.google.com/specimen/Syne) · [Space Mono](https://fonts.google.com/specimen/Space+Mono)

## T05 Dark Telemetry

```css
@import url("https://fonts.googleapis.com/css2?family=Geist:wght@100..900&family=Geist+Mono:wght@100..900&display=swap");
:root {
  --font-display: "Geist", system-ui, sans-serif;
  --font-body: "Geist Mono", ui-monospace, monospace;
  --display-weight: 650; --body-weight: 400;
  --canvas: #09090B; --ink: #F4F4F5; --accent: #22D3EE;
}
```

[Geist](https://fonts.google.com/specimen/Geist) · [Geist Mono](https://fonts.google.com/specimen/Geist+Mono)

## T06 Editorial Luxury

```css
@import url("https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@300..700&family=Manrope:wght@200..800&display=swap");
@import url("https://api.fontshare.com/v2/css?f%5B%5D=satoshi@1&display=swap");
:root {
  --font-display: "Cormorant Garamond", Georgia, serif;
  --font-body: "Satoshi", Manrope, system-ui, sans-serif;
  --display-weight: 500; --body-weight: 400;
  --canvas: #0E0D0C; --ink: #F2ECE1; --accent: #C9A96E;
}
```

[Cormorant Garamond](https://fonts.google.com/specimen/Cormorant+Garamond) · [Satoshi](https://www.fontshare.com/fonts/satoshi) · [Manrope](https://fonts.google.com/specimen/Manrope)

Satoshi is the pinned face under the [ITF Free Font License](https://www.fontshare.com/licenses/itf-ffl). The first import supplies the OFL pairing of Cormorant Garamond and Manrope. For that pairing, keep the first import and set `--font-body: Manrope, system-ui, sans-serif`.

## T07 Botanical

```css
@import url("https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght,SOFT@9..144,100..900,0..100&family=DM+Sans:opsz,wght@9..40,100..1000&display=swap");
:root {
  --font-display: "Fraunces", Georgia, serif;
  --font-body: "DM Sans", system-ui, sans-serif;
  --display-weight: 620; --body-weight: 430;
  --canvas: #F4F1EA; --ink: #2C352D; --accent: #5C7C62;
}
h1 { font-variation-settings: "SOFT" 65; }
```

[Fraunces](https://fonts.google.com/specimen/Fraunces) · [DM Sans](https://fonts.google.com/specimen/DM+Sans)

## T08 Retro Terminal

```css
@import url("https://fonts.googleapis.com/css2?family=Silkscreen:wght@400;700&family=VT323&display=swap");
:root {
  --font-display: "Silkscreen", ui-monospace, monospace;
  --font-body: "VT323", ui-monospace, monospace;
  --display-weight: 400; --body-weight: 400;
  --canvas: #0B0F0C; --ink: #33FF66; --accent: #FFB000;
}
body { font-size: 1.25rem; }
```

[Silkscreen](https://fonts.google.com/specimen/Silkscreen) · [VT323](https://fonts.google.com/specimen/VT323)

## T09 Spatial Glass

```css
@import url("https://fonts.googleapis.com/css2?family=Outfit:wght@100..900&family=Inter:opsz,wght@14..32,100..900&display=swap");
:root {
  --font-display: "Outfit", system-ui, sans-serif;
  --font-body: "Inter", "Inter Fallback", system-ui, sans-serif;
  --display-weight: 650; --body-weight: 450;
  --canvas: #151D29; --ink: #F2F8FC; --accent: #90D9FF;
  --glass: oklch(0.18 0.02 250 / 0.55);
}
.glass { background: var(--canvas); color: var(--ink); }
@supports (backdrop-filter: blur(20px) saturate(180%)) {
  .glass { background: var(--glass); backdrop-filter: blur(20px) saturate(180%); }
  .glass .copy { padding: .75rem; background: var(--canvas); }
}
```

[Outfit](https://fonts.google.com/specimen/Outfit) · [Inter](https://fonts.google.com/specimen/Inter)

## T10 Kinetic Campaign

```css
@import url("https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,200..800&family=Plus+Jakarta+Sans:wght@200..800&display=swap");
:root {
  --font-display: "Bricolage Grotesque", system-ui, sans-serif;
  --font-body: "Plus Jakarta Sans", system-ui, sans-serif;
  --display-weight: 750; --body-weight: 450;
  --canvas: #FFFDF5; --ink: #1A1A2E; --accent: #FF3E8A;
  --signal: #FFD60A;
}
```

[Bricolage Grotesque](https://fonts.google.com/specimen/Bricolage+Grotesque) · [Plus Jakarta Sans](https://fonts.google.com/specimen/Plus+Jakarta+Sans)

## Apply roles and variable axes

Place this role CSS after the chosen pair. Use font-weight for wght during normal layout. Use explicit opsz for fixed specimens and automatic optical sizing for responsive text. Check actual fallback wraps before reusing the Inter/Arial metrics.

```css
@font-face {
  font-family: "Inter Fallback";
  src: local("Arial");
  size-adjust: 107.4%;
  ascent-override: 90.2%;
  descent-override: 22.48%;
  line-gap-override: 0%;
}
body { font-family: var(--font-body); font-weight: var(--body-weight); line-height: 1.55;
  color: var(--ink); background: var(--canvas); }
h1 { font: var(--display-weight) clamp(2.25rem, 1.4rem + 4vi, 5rem)/1.04 var(--font-display); }
.reading { max-inline-size: 65ch; }
.readout { font-variant-numeric: tabular-nums; }
.fraunces-specimen { font-family: Fraunces, Georgia, serif; font-optical-sizing: none;
  font-variation-settings: "opsz" 72, "wght" 620, "SOFT" 65; }
```

Apply a larger body size for VT323 after the shared role CSS when that face is selected. Give the T09 glass copy an opaque scrim over uncontrolled media. Keep reading, display and data roles distinct when a language needs a fallback script.

[Google Fonts](https://fonts.google.com/) · [CSS2 API](https://developers.google.com/fonts/docs/css2) · [Fraunces source](https://github.com/googlefonts/fraunces) · [Fontshare](https://www.fontshare.com/) · [Fontsource](https://fontsource.org/) · [UNCUT](https://uncut.wtf/) · [Velvetyne](https://velvetyne.fr/) · [Practical Typography](https://practicaltypography.com/)
