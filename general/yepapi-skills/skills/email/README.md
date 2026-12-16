# Email Skill

> Send transactional emails that actually reach the inbox.

## Install

```bash
npx skills add YepAPI/skills --skill email
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to build transactional email systems using Resend and React Email. It covers JSX-based email templates with type-safe props, queued sending so API responses are not blocked by email delivery, SPF/DKIM/DMARC DNS configuration for deliverability, bounce handling, one-click unsubscribe links for legal compliance, and plain text fallbacks for every HTML email.

## Key Features

- **Resend + React Email** — builds email templates as React components with type-safe props, so emails are as easy to maintain as your UI and you can preview them in the browser during development
- **One Component Per Template** — structures each email type (welcome, reset, confirmation) as its own React component with typed props for dynamic content, keeping templates organized and testable
- **Queued Sending** — offloads email delivery to background jobs so API endpoints respond immediately instead of blocking while waiting for the email provider to accept the message
- **Deliverability Configuration** — sets up SPF, DKIM, and DMARC DNS records so your emails authenticate properly and land in inboxes instead of spam folders
- **Compliance Built In** — includes one-click unsubscribe links (required by CAN-SPAM and GDPR), bounce monitoring to remove invalid addresses, and plain text fallbacks for every HTML email

## Use Cases

- Sending welcome emails to new users immediately after signup with their name and getting-started links
- Building password reset flows with secure, time-limited token links delivered via email
- Sending order confirmation emails with dynamic line items, totals, and tracking information
- Setting up team invitation emails that include the inviter's name and a one-click accept link

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
