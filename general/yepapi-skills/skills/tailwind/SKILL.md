---
name: tailwind
description: "Utility-first Tailwind CSS with cn() helper, responsive, dark mode."
homepage: https://yepapi.com/skills/tailwind
metadata:
  tags: [tailwind, css, styling, responsive]
---

# Tailwind CSS

## Rules

- Utility-first — compose from utilities, extract components only when patterns repeat 3+ times
- Use `cn()` helper (clsx + tailwind-merge) for conditional classes: `cn("base", condition && "active")`
- Responsive: mobile-first with `sm:`, `md:`, `lg:` breakpoints
- Dark mode: `dark:` variant with system preference or class toggle
- Custom design tokens in `tailwind.config.ts` — don't use arbitrary values repeatedly
- Semantic color names in config: `primary`, `secondary`, `destructive` — not raw hex
- No inline styles — if Tailwind can't do it, extend the config
- Group related utilities: layout → spacing → typography → colors → effects
- Use `@apply` sparingly — only in CSS files for base styles, never in components

## Avoid

- Inline `style={{ }}` alongside Tailwind classes
- `!important` via `!` prefix — fix specificity instead
- Arbitrary values `[47px]` repeatedly — add to config
- String concatenation for classes — use `cn()` helper
- `@apply` in component files — defeats the purpose of utility-first
