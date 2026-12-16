# Next.js 15 Skill

> Stop your AI from hallucinating Pages Router code — enforce App Router, Server Components, and Next.js 15 patterns

## Install

```bash
npx skills add YepAPI/skills --skill nextjs
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to write Next.js 15 code the way it's actually meant to be written — App Router with Server Components by default, Server Actions for mutations, and `generateMetadata` for SEO. It prevents the most common AI hallucination: generating legacy Pages Router patterns like `getServerSideProps`, `getStaticProps`, `useRouter` from `next/router`, and `next/head` that simply don't work in modern Next.js projects.

## Key Features

- **App Router only** — forces `app/` directory conventions, route groups, layouts, and loading/error boundaries instead of the deprecated `pages/` directory
- **Server Components by default** — components are server-rendered unless explicitly marked with `"use client"`, keeping bundle sizes small and data fetching simple
- **Server Actions for mutations** — uses `"use server"` functions for form submissions and data mutations instead of manual API routes, with proper revalidation
- **generateMetadata for SEO** — replaces `next/head` and `Head` components with the metadata API and `generateMetadata` for dynamic, type-safe SEO
- **Modern navigation** — uses `useRouter` from `next/navigation` (not `next/router`), `Link` with proper prefetching, and `redirect()` for server-side redirects

## Use Cases

- You ask your AI to build a SaaS dashboard and it uses App Router layouts with nested routes instead of hallucinating `_app.tsx` and Pages Router boilerplate
- You prompt for a marketing landing page and it generates `generateMetadata` with proper Open Graph tags instead of a `<Head>` component that won't work
- You ask for a form that creates a new user and it writes a Server Action with `revalidatePath` instead of a separate API route with `fetch` on the client
- You request an e-commerce product page and it uses dynamic route segments with `generateStaticParams` instead of `getStaticPaths` and `getStaticProps`

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right conventions, avoids deprecated patterns, and writes production-ready code.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
