# Invoice Generator Skill

> Teach your AI agent to generate professional PDF invoices with line items, tax calculations, multi-currency support, and payment tracking

## Install

```bash
npx skills add YepAPI/skills --skill invoice-generator
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

This skill teaches your AI coding agent how to build a complete invoicing system — PDF generation with React PDF or Puppeteer, sequential invoice numbering, line item calculations, tax handling per jurisdiction, multi-currency formatting with ISO 4217 codes, and a payment status lifecycle from draft through paid to overdue. Your agent stores all amounts in integer cents, includes proper database schemas for invoices and line items, and sets up automatic overdue detection via cron.

## Key Features

- **PDF Invoice Generation** — React PDF for simple layouts or Puppeteer for pixel-perfect HTML-to-PDF rendering, with downloadable PDFs always available alongside the web view for every invoice
- **Line Items and Tax Calculations** — Structured line items with description, quantity, unit price, and computed amount, plus tax calculations per line item or on subtotal depending on jurisdiction, with tax rate and tax amount stored separately for compliance
- **Multi-Currency Support** — ISO 4217 currency codes stored per invoice, formatted for display with `Intl.NumberFormat` and locale-aware symbols, so a single system handles USD, EUR, GBP, or any currency your customers use
- **Payment Status Lifecycle** — Full status tracking through draft, sent, paid, overdue, and void states with timestamps for `sentAt` and `paidAt`, automatic overdue detection via cron when `dueDate < now`, and default net-30 payment terms
- **Safe Money Handling** — All amounts stored as integer cents in the database, totals always recalculated from line items (never stored independently), and sequential invoice numbers that are unique and immutable once assigned

## Use Cases

- Building a freelancer billing tool where users create invoices, track payment status, and download PDFs for their records
- Adding automated invoicing to a SaaS platform that generates and emails invoices to customers after each billing cycle
- Creating a marketplace seller payout system with per-transaction invoices showing line items, fees, and net amounts
- Generating automated receipt emails after payment with attached PDF invoices formatted for the customer's locale and currency

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
