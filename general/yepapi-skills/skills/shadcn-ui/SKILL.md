---
name: shadcn-ui
description: "shadcn/ui — Radix primitives, copy-paste components, and consistent theming."
homepage: https://yepapi.com/skills/shadcn-ui
metadata:
  tags: [shadcn, radix, ui, components]
---

# shadcn/ui

## Rules

- Install components individually: `npx shadcn@latest add button` — not a full library install
- Components live in `components/ui/` — they're YOUR code, not a node_module
- Use CSS variables for theming in `globals.css` — `--primary`, `--secondary`, `--destructive`, etc.
- Extend components with `cn()` — never modify the installed source directly for one-off changes
- Use `cva` (class-variance-authority) for component variants: `const buttonVariants = cva("base", { variants: { ... } })`
- Form components: pair with React Hook Form — use `<FormField>`, `<FormItem>`, `<FormLabel>`, `<FormMessage>`
- Data tables: use `@tanstack/react-table` with shadcn's `<DataTable>` pattern
- Toast notifications: use `sonner` (shadcn default) — `toast("Message")`, not custom toast implementations
- Dialogs/sheets/drawers: use Radix primitives via shadcn — controlled with state, not imperative APIs

## Avoid

- Installing all components at once — only add what you need
- Ejecting or heavily modifying base component files — compose on top instead
- Using raw Radix primitives when shadcn has a styled wrapper
- Mixing multiple component libraries (MUI + shadcn) — pick one system
- Hardcoding colors instead of using CSS variable tokens
