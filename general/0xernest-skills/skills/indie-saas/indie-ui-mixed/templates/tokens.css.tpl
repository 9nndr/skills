/*
 * tokens.css — Tailwind v4 design tokens
 * Generated from .design-system.md by indie-ui-mixed skill on {DATE}
 *
 * Replace {PLACEHOLDERS} with values from .design-system.md preset.
 * Marketing and App surfaces share most tokens but vary radius and density.
 * Add to app/globals.css after `@import "tailwindcss"`.
 */

@import "tailwindcss";
@import "tw-animate-css";

/* ============================================================
 * Foundation tokens
 * ============================================================ */

@theme inline {
  /* ---- Fonts ---- */
  --font-sans:
    var(--font-{BODY_FONT_VAR}),
    {CJK_FALLBACK_STACK},
    -apple-system, system-ui, sans-serif;

  --font-mono:
    var(--font-{MONO_FONT_VAR}),
    "SF Mono", "Menlo", "Monaco", monospace;

  --font-display:
    var(--font-{DISPLAY_FONT_VAR}, var(--font-sans));

  /* ---- Radius (shared by marketing + app) ---- */
  --radius-sm:  {RADIUS_SM};   /* e.g., 0.25rem — chips, badges */
  --radius-md:  {RADIUS_MD};   /* e.g., 0.375rem — buttons, inputs */
  --radius-lg:  {RADIUS_LG};   /* e.g., 0.5rem  — panels, cards */
  --radius-xl:  {RADIUS_XL};   /* e.g., 0.625rem — modals */
  --radius-2xl: {RADIUS_2XL};  /* e.g., 0.875rem — marketing hero (optional) */

  /* ---- Color tokens (mapped from CSS variables below) ---- */
  --color-background:        var(--background);
  --color-foreground:        var(--foreground);
  --color-surface:           var(--surface);
  --color-surface-raised:    var(--surface-raised);
  --color-border:            var(--border);
  --color-muted:             var(--muted);
  --color-muted-foreground:  var(--muted-foreground);
  --color-ring:              var(--ring);
  --color-accent:            var(--accent);
  --color-accent-foreground: var(--accent-foreground);
  --color-success:           var(--success);
  --color-warning:           var(--warning);
  --color-danger:            var(--danger);
  --color-info:              var(--info);
}

/* ============================================================
 * Light mode (root)
 * Replace OKLCH values from .design-system.md → tokens.light
 * ============================================================ */

:root {
  --background:        {LIGHT_BG};        /* e.g., oklch(0.985 0.003 95) */
  --foreground:        {LIGHT_FG};        /* e.g., oklch(0.18 0.004 95) */
  --surface:           {LIGHT_SURFACE};
  --surface-raised:    {LIGHT_SURFACE_RAISED};
  --border:            {LIGHT_BORDER};
  --muted:             {LIGHT_MUTED};
  --muted-foreground:  {LIGHT_MUTED_FG};

  --ring:              {ACCENT_OKLCH};
  --accent:            {ACCENT_OKLCH};
  --accent-foreground: {ACCENT_FG};       /* usually oklch(0.99 0 0) for dark accents */

  --success:           oklch(0.58 0.14 145);
  --warning:           oklch(0.76 0.14 80);
  --danger:            oklch(0.58 0.2 28);
  --info:              oklch(0.62 0.13 250);
}

/* ============================================================
 * Dark mode
 * Accent +10-15% lightness for visibility on dark backgrounds
 * ============================================================ */

.dark {
  --background:        {DARK_BG};         /* e.g., oklch(0.13 0.004 95) */
  --foreground:        {DARK_FG};         /* e.g., oklch(0.94 0.003 95) */
  --surface:           {DARK_SURFACE};
  --surface-raised:    {DARK_SURFACE_RAISED};
  --border:            {DARK_BORDER};
  --muted:             {DARK_MUTED};
  --muted-foreground:  {DARK_MUTED_FG};

  --ring:              {ACCENT_DARK_OKLCH};   /* accent at higher lightness */
  --accent:            {ACCENT_DARK_OKLCH};
  --accent-foreground: oklch(0.13 0.004 95);  /* dark text on bright accent */

  --success:           oklch(0.65 0.14 145);
  --warning:           oklch(0.78 0.14 80);
  --danger:            oklch(0.65 0.18 28);
  --info:              oklch(0.7 0.13 250);
}

/* ============================================================
 * Surface-specific overrides
 *
 * Marketing pages can use a slightly more saturated accent and
 * larger radius. Wrap marketing routes in <body class="marketing">
 * or use route group .marketing/* layout.
 * ============================================================ */

:where(.marketing) {
  /* Marketing-only token overrides */
  --accent: {ACCENT_MARKETING_OKLCH};      /* full saturation */
  --radius-lg: {RADIUS_MARKETING_LG};      /* e.g., 0.875rem */
  --radius-xl: {RADIUS_MARKETING_XL};      /* e.g., 1.25rem */
}

:where(.app) {
  /* App surface: quieter accent (lower chroma), tighter radius */
  --accent: {ACCENT_APP_OKLCH};            /* same hue, chroma -40% */
  --radius-lg: {RADIUS_APP_LG};            /* e.g., 0.5rem */
}

/* ============================================================
 * Global base styles
 * ============================================================ */

body {
  font-family: var(--font-sans);
  background-color: var(--background);
  color: var(--foreground);

  /* Numeric alignment for any data display by default */
  font-feature-settings:
    "kern" 1,
    "liga" 0;      /* Disable ligatures — they break CJK fonts */
}

/* Numeric utility — use on any column with numbers */
.numeric,
[data-numeric] {
  font-variant-numeric: tabular-nums;
  font-feature-settings: "tnum" 1;
}

/* Apply tracking-tight only to English text */
:lang(en).tracking-tight,
:lang(en) .tracking-tight {
  letter-spacing: -0.025em;
}

/* CJK text: explicit positive tracking for body, no tracking for headings */
:lang(zh) p,
:lang(ja) p,
:lang(ko) p {
  letter-spacing: 0.01em;
  line-height: 1.75;
}

:lang(zh) h1, :lang(zh) h2, :lang(zh) h3,
:lang(ja) h1, :lang(ja) h2, :lang(ja) h3,
:lang(ko) h1, :lang(ko) h2, :lang(ko) h3 {
  letter-spacing: 0;
  font-weight: 600;          /* not 700+ for CJK */
  line-height: 1.4;
}

/* ============================================================
 * Subtle noise overlay for background texture
 *
 * Uncomment if preset allows. Keep opacity ≤ 0.03 — should be
 * imperceptible unless you stare at it.
 * ============================================================ */

/*
body::before {
  content: "";
  position: fixed;
  inset: 0;
  z-index: -1;
  pointer-events: none;
  opacity: 0.025;
  mix-blend-mode: overlay;
  background-image: url('/noise.png');
  background-repeat: repeat;
  background-size: 128px 128px;
}
*/

/* ============================================================
 * Focus visible — replace default browser ring
 * ============================================================ */

*:focus-visible {
  outline: 2px solid var(--ring);
  outline-offset: 2px;
  border-radius: var(--radius-sm);
}

/* Remove focus ring on mouse, keep on keyboard */
button:focus:not(:focus-visible),
a:focus:not(:focus-visible) {
  outline: none;
}

/* ============================================================
 * Scrollbar styling (subtle, brand-aligned)
 * ============================================================ */

@supports (scrollbar-color: auto) {
  * {
    scrollbar-color: var(--muted-foreground) transparent;
    scrollbar-width: thin;
  }
}

/* WebKit scrollbar */
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}
::-webkit-scrollbar-track {
  background: transparent;
}
::-webkit-scrollbar-thumb {
  background: var(--muted-foreground);
  border-radius: 9999px;
  opacity: 0.3;
}
::-webkit-scrollbar-thumb:hover {
  background: var(--foreground);
}

/* ============================================================
 * Selection
 * ============================================================ */

::selection {
  background: var(--accent);
  color: var(--accent-foreground);
}
