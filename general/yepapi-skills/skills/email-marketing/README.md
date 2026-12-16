# Email Marketing Skill

> Build newsletter systems and drip campaigns with Resend or SendGrid — React Email templates, double opt-in, and deliverability best practices

## Install

```bash
npx skills add YepAPI/skills --skill email-marketing
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to build email marketing systems that actually reach the inbox. It covers Resend for developer-first DX or SendGrid for high volume, React Email for type-safe JSX templates you can preview in the browser, double opt-in flows for GDPR compliance, one-click unsubscribe headers for CAN-SPAM, drip campaign sequences processed via cron, list segmentation by subscriber attributes, open/click tracking via webhooks, and deliverability essentials like SPF/DKIM/DMARC DNS records.

## Key Features

- **Resend and SendGrid Integration** — Resend for modern developer DX with simple APIs, or SendGrid for high-volume sending with advanced analytics
- **React Email Templates** — Build email templates as JSX components with type-safe props, browser preview, and consistent rendering across email clients
- **Double Opt-In** — Send confirmation emails before adding subscribers to your list, required for GDPR compliance and protecting your sender reputation
- **Drip Campaign Engine** — Define sequences of timed emails (welcome, getting started, feature highlight, upgrade prompt) processed by a daily cron that tracks each subscriber's position
- **Deliverability Best Practices** — SPF/DKIM/DMARC DNS record setup, `List-Unsubscribe` headers, plain text fallbacks, and quarterly list pruning of unengaged subscribers

## Use Cases

- Building a SaaS onboarding drip campaign that guides new users from signup to their first success
- Setting up a product launch email sequence with teaser, announcement, and follow-up messages
- Creating a weekly digest newsletter that curates content and drives traffic back to your site
- Shipping re-engagement campaigns that win back inactive users with targeted offers

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
