# Anti-patterns: indie-ops-stack

## Mailgun / SendGrid for new project

Both have outdated developer UX, no first-class React Email support, and dashboards from another era. Inbox deliverability is fine but the day-to-day work hurts.

→ Resend. Same deliverability tier, modern API, React Email native.

## Google Analytics

GDPR/CCPA cookie banner required in EU/CA — kills conversion rate by 5–15%. Event API is more painful than PostHog's. GA4 changed enough that most pre-2024 tutorials are wrong. The vendor (Google) is in your ad-block adjacency.

→ PostHog (privacy-friendly defaults, no banner needed in most jurisdictions).

## Four separate tools (GA + LogRocket + LaunchDarkly + Mixpanel)

Four SDKs to install, four identifiers to keep in sync, four bills, four dashboards to check. Worse: events have to be sent to all four, so every new capture point is 4x the code.

→ PostHog covers all four. One SDK, one identifier, one bill.

## Intercom on day 1

$99+/month before you have users. The support load that justifies it doesn't exist yet. The cost is real, the value is hypothetical.

→ `mailto:` link to a support email until ~1000 DAU. Then evaluate Crisp (has a free tier) or Intercom.

## PostHog session replay at 100% sampling

```ts
replaysSessionSampleRate: 1.0   // ❌ free tier exhausted in a day
```

→ `replaysOnErrorSampleRate: 1.0` (record around errors) + `replaysSessionSampleRate: 0.1` (10% of normal sessions). Adjust the second number based on quota usage.

## Sentry `tracesSampleRate: 1.0`

Performance traces at 100% burn the free tier within a week of any traffic.

→ Start at 0.1 (10%). For error-focused use, you almost never need more; performance insights come from PostHog's Web Vitals.

## PostHog + Sentry both recording sessions

Same browser sessions stored twice, double quota burn. PostHog and Sentry both want to know "what was the user doing when this happened" but their lenses are different.

→ PostHog handles normal sessions (product insight). Sentry handles error sessions (`replaysSessionSampleRate: 0`, `replaysOnErrorSampleRate: 1.0`).

## `import posthog from 'posthog-js'` in a Server Component

posthog-js is browser-only. Importing it at the top of a Server Component (or shared lib used by both) crashes server-render.

→ `'use client'` boundary, or `if (typeof window !== 'undefined')`. For server-side captures (e.g., in a webhook), use `posthog-node` separately.

## Sending from unverified Resend domain

The default `onresend.com` sender hits spam, ruins your sender reputation, makes legitimate emails (password reset!) invisible.

→ Buy domain, verify SPF/DKIM/DMARC in Resend dashboard before any production sends.

## Transactional and marketing email from the same subdomain

Marketing complaint rates pull down transactional deliverability. Users who unsubscribe from marketing accidentally block password reset emails.

→ `hi@yourapp.com` for transactional. `news@mail.yourapp.com` for marketing. Different subdomains = independent sender reputations.

## Capturing every button click

`button_clicked` events fill your event quota with low-signal data you can't meaningfully analyze. Real questions ("did users complete signup?", "did the new pricing tier hurt conversion?") get answered by conversion events, not clicks.

→ Capture conversions (`signup_completed`, `subscription_started`, `aha_moment`) + 1-2 risk events (`paywall_view`, `cancel_clicked`). Use session replay to investigate behavior when needed.

## PostHog feature flags as access control

Feature flags decide UI visibility. They can be bypassed by a determined client (DevTools, modified response). Using them for access checks means a user with the right `localStorage` value can access paid features.

→ Access control on the server (RLS + auth). Feature flags only show/hide UI.

## `person_profiles: 'always'`

Every anonymous visitor becomes a tracked profile. Free quota explodes on any halfway-decent landing page.

→ `'identified_only'`. Anonymous events are still captured but don't create profiles.

## Treating `NEXT_PUBLIC_SENTRY_DSN` as a secret

The DSN is designed to be public (the client SDK needs it). Treating it as secret means complicated workarounds for no security gain. Abuse risk is minimal — DSN can only submit events, not read them.

→ Put it in `NEXT_PUBLIC_SENTRY_DSN`, expose in client config normally.
