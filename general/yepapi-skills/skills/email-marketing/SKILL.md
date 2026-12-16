---
name: email-marketing
description: "Newsletter systems, drip campaigns, template builders with Resend/SendGrid, and list management."
homepage: https://yepapi.com/skills/email-marketing
metadata:
  tags: [email, newsletter, campaigns, resend]
---

# Email Marketing

## Rules

- Resend or SendGrid for sending — Resend for developer-first DX, SendGrid for high volume
- React Email for templates — JSX components, type-safe props, preview in browser
- Double opt-in: send confirmation email before adding to list — required for GDPR compliance
- Unsubscribe: one-click `List-Unsubscribe` header + visible link in every email — required by CAN-SPAM
- List segmentation: store subscriber attributes (signup source, plan, activity) for targeted campaigns
- Drip campaigns: define as a sequence of steps with delays — store current step per subscriber, process via cron/queue
- Template structure: preheader text, header, body, CTA button, footer with unsubscribe — keep under 100KB
- Track opens/clicks via Resend webhooks or SendGrid Event Webhook — store events for analytics

## Drip Campaign Pattern

```typescript
const drip = [
  { delay: "0d", template: "welcome" },
  { delay: "2d", template: "getting-started" },
  { delay: "5d", template: "feature-highlight" },
  { delay: "14d", template: "upgrade-prompt" },
];
```

Process with a daily cron: find subscribers where `currentStep < drip.length` and `lastSentAt + delay < now`.

## Avoid

- Single opt-in without confirmation — leads to spam complaints and blacklisting
- Sending from a no-reply address — hurts deliverability and trust
- No plain text fallback — some clients block HTML
- Missing SPF/DKIM/DMARC DNS records — emails land in spam
- Sending to unengaged subscribers — prune inactive addresses quarterly
