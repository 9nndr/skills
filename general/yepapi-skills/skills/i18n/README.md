# i18n Skill

> Ship your app in every language — locale routing, ICU pluralization, RTL support, and proper Intl API formatting out of the box

## Install

```bash
npx skills add YepAPI/skills --skill i18n
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to internationalize apps using next-intl or react-i18next with proper locale-aware routing, namespace splitting for performance, ICU message format for pluralization, and the Intl API for dates, numbers, and currencies. It prevents the common i18n disasters: hardcoded strings, concatenated translations that break in other languages, loading every locale upfront, and layouts that shatter in RTL languages like Arabic.

## Key Features

- **Locale-aware routing** — Sets up `/en/`, `/fr/`, `/de/` URL prefixes with middleware that detects the user's language from `Accept-Language` headers and redirects accordingly
- **Namespace splitting** — Organizes translations by feature (`auth.json`, `dashboard.json`) and lazy-loads only what each page needs instead of bundling every translation for every locale
- **ICU pluralization** — Uses `{count, plural, one {# item} other {# items}}` format that handles the wildly different pluralization rules across languages (Arabic has six plural forms)
- **Intl API formatting** — Formats dates, numbers, and currencies with `Intl.DateTimeFormat` and `Intl.NumberFormat` instead of hardcoded formats that break across locales
- **RTL support** — Uses CSS logical properties (`margin-inline-start` instead of `margin-left`) and `dir="rtl"` so layouts work correctly in Arabic, Hebrew, and other RTL languages

## Use Cases

- You ask your AI to add multi-language support and it sets up next-intl with middleware, locale routing, and namespace-split translation files instead of wrapping strings in a DIY translation function
- You prompt for a pricing page and it formats currencies with `Intl.NumberFormat` using the user's locale instead of hardcoding `$` signs and comma-separated thousands
- You ask for a product listing and every user-facing string uses `t('key')` with interpolation instead of template literals that break when word order changes across languages
- You request Arabic language support and it adds `dir="rtl"` and refactors CSS to logical properties instead of leaving the layout broken for right-to-left readers

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
