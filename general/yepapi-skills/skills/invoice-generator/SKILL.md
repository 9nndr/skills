---
name: invoice-generator
description: "PDF invoice generation, tax calculations, multi-currency, line items, and payment status."
homepage: https://yepapi.com/skills/invoice-generator
metadata:
  tags: [invoices, pdf, billing, tax]
---

# Invoice Generator

## Rules

- PDF generation: use `@react-pdf/renderer` or `puppeteer` — React PDF for simple layouts, Puppeteer for pixel-perfect HTML-to-PDF
- Invoice number: sequential, unique, never reuse — format: `INV-2025-0001` — store a counter in the database
- Line items: array of `{ description, quantity, unitPrice, amount }` — amount = quantity * unitPrice, all in cents
- Tax calculation: calculate per line item or on subtotal depending on jurisdiction — store tax rate and tax amount separately
- Multi-currency: store `currencyCode` (ISO 4217) per invoice — format with `Intl.NumberFormat(locale, { style: 'currency', currency })`
- Payment status: enum `draft | sent | paid | overdue | void` — track `sentAt`, `paidAt`, `dueDate`
- Totals: subtotal (sum of line items), tax, discount, total — always recalculate from line items, never store only the total
- Due date: default net-30 from issue date — mark overdue automatically via cron when `dueDate < now AND status = 'sent'`

## Invoice Schema

```sql
CREATE TABLE invoices (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  invoice_number TEXT UNIQUE NOT NULL,
  customer_id UUID NOT NULL,
  status TEXT DEFAULT 'draft',
  currency_code TEXT DEFAULT 'USD',
  subtotal_cents INTEGER NOT NULL,
  tax_cents INTEGER DEFAULT 0,
  discount_cents INTEGER DEFAULT 0,
  total_cents INTEGER NOT NULL,
  due_date DATE,
  sent_at TIMESTAMP,
  paid_at TIMESTAMP,
  created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE invoice_line_items (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  invoice_id UUID REFERENCES invoices(id),
  description TEXT NOT NULL,
  quantity INTEGER DEFAULT 1,
  unit_price_cents INTEGER NOT NULL,
  amount_cents INTEGER NOT NULL
);
```

## Avoid

- Floating point for currency — use integer cents, convert only for display
- Mutable invoice numbers — once assigned, never change
- Missing tax breakdown — required for compliance in most jurisdictions
- No PDF download — always provide a downloadable PDF alongside the web view
