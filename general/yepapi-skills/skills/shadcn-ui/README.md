# shadcn/ui Skill

> Accessible, copy-paste components built on Radix primitives — no bloated component library installs

## Install

```bash
npx skills add YepAPI/skills --skill shadcn-ui
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to use shadcn/ui the way it was designed — copying components into your project, extending them with Radix primitives, and theming with CSS variables. It prevents the agent from installing full component libraries like Material UI or Chakra when you already have shadcn/ui set up, from using unstyled Radix components directly without the shadcn/ui wrappers, and from creating inconsistent one-off designs that don't match your existing theme.

## Key Features

- **Radix primitives under the hood** — every component is built on accessible Radix UI primitives with proper keyboard navigation, ARIA attributes, and focus management out of the box
- **Copy-paste ownership** — components live in your codebase at `components/ui/`, not hidden in `node_modules`, so the agent modifies them directly instead of fighting library abstractions
- **CSS variable theming** — uses `hsl` CSS variables for colors and a consistent design token system so every component matches your brand without prop overrides scattered everywhere
- **`cn()` extension pattern** — extends components with the `cn()` utility for variant styles, conditional classes, and clean prop forwarding using `React.forwardRef`
- **Composable compound components** — uses patterns like `<Dialog><DialogTrigger /><DialogContent /></Dialog>` instead of monolithic components with twenty configuration props

## Use Cases

- You ask your AI to add a data table and it uses the shadcn/ui `DataTable` pattern with `@tanstack/react-table` instead of installing a separate table library that doesn't match your existing UI
- You prompt for a settings form and it composes shadcn/ui `Form`, `Input`, `Select`, and `Switch` components with `react-hook-form` and Zod validation instead of building form controls from scratch
- You ask for a command palette and it uses the shadcn/ui `Command` component built on `cmdk` instead of hand-rolling a modal with a search input and keyboard handling
- You request a new color scheme and the agent updates CSS variables in `globals.css` instead of adding `className` overrides to every individual component

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right conventions, avoids deprecated patterns, and writes production-ready code.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
