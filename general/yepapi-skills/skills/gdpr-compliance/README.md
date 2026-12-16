# GDPR Compliance Skill

> Your AI just built a SaaS with no data deletion endpoint — EU users ask you to delete their data and you legally cannot say no

## Install

```bash
npx skills add YepAPI/skills --skill gdpr-compliance
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to build privacy-compliant features by default: data deletion endpoints, consent tracking, PII anonymization, and data export. Without this, your AI builds apps that have no way to delete user data (violating the right to erasure), load tracking scripts without consent (instant GDPR violation), and log raw email addresses in analytics — resulting in fines up to 4% of annual revenue and loss of user trust.

## Key Features

- **Right to Erasure** — Data deletion endpoint that anonymizes or removes all user PII across every table in a single transaction, with audit logging
- **Consent Tracking** — Records exactly what the user consented to, when, which policy version, and from which IP — the proof you need if a regulator asks
- **PII Anonymization** — Analytics and logs use opaque IDs instead of raw emails or names, so a log breach does not become a personal data breach
- **Data Portability** — Export endpoint that returns all user data as JSON or CSV, fulfilling the right to data portability without manual engineering work
- **Cookie Consent** — No tracking scripts loaded until explicit opt-in, with consent state persisted and respected across sessions

## Use Cases

- AI builds user profiles and account deletion just sets `active: false` — the user's real name, email, and address remain in the database, violating the right to erasure
- AI integrates Google Analytics on every page with no consent banner — every EU visitor's data is collected illegally from their first page load
- AI logs `User john@email.com performed action X` in application logs — a log aggregation breach now exposes every user's email and activity history
- AI builds a SaaS with no data export feature — a user requests their data under GDPR Article 20 and the team has to manually query the database, missing the 30-day response deadline

## How It Works

Once installed, your AI coding agent automatically writes secure code by default. No configuration needed — just describe what you want to build and the agent applies security best practices behind the scenes.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
