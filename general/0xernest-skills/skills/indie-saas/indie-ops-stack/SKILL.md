---
name: indie-ops-stack
description: Unified observability and transactional email for indie SaaS — Resend + React Email + PostHog (covers analytics, session replay, feature flags, A/B tests) + Sentry. One PostHog account replaces GA + LogRocket + LaunchDarkly + Mixpanel separately. Includes choosing Resend over Mailgun/SendGrid, choosing PostHog over GA, sampling settings to stay in free tiers, and unified multi-product setup. Make sure to use this skill whenever the user mentions setting up transactional email, analytics, error tracking, feature flags, A/B testing, session replay, Resend / Mailgun / SendGrid choice, GA vs PostHog, monitoring, or "I need to track signups / track marketing campaigns" — even when they don't ask about a specific tool.
---

# Indie Ops Stack

The minimum infrastructure to run a SaaS as one person: send transactional email, see what users do, know when things break.

## Why this specific stack

The big indie insight: **PostHog alone covers product analytics + session replay + feature flags + A/B tests + experiments**. Four separate tools (Google Analytics + LogRocket + LaunchDarkly + Mixpanel) collapse into one bill, one dashboard, one SDK, one set of identifiers.

Resend wins email because the React Email templating + clean API saves hours vs Mailgun/SendGrid. Sentry wins error tracking because nothing else has the same depth at $0–$26.

| Need | Tool | Free tier good for |
|---|---|---|
| Transactional email | **Resend** + React Email | 3000 emails/month |
| Product analytics | **PostHog** | 1M events/month |
| Session replay | **PostHog** (same account) | (shared bucket) |
| Feature flags + A/B | **PostHog** (same account) | unlimited |
| Error tracking | **Sentry** | 5K errors / 10K replays |
| Crash report (desktop/mobile) | **Sentry** | same |

## Resend setup

```bash
npm i resend react-email @react-email/components
```

```ts
// lib/email.ts
import { Resend } from 'resend'
import WelcomeEmail from '@/emails/welcome'

export const resend = new Resend(process.env.RESEND_API_KEY)

export async function sendWelcome(to: string, name: string) {
  await resend.emails.send({
    from: 'Hi <hi@yourapp.com>',
    to,
    subject: 'Welcome 👋',
    react: WelcomeEmail({ name }),
  })
}
```

```tsx
// emails/welcome.tsx
import { Html, Head, Body, Container, Text, Button } from '@react-email/components'

export default function WelcomeEmail({ name }: { name: string }) {
  return (
    <Html>
      <Head />
      <Body style={{ fontFamily: 'sans-serif' }}>
        <Container>
          <Text>Hi {name},</Text>
          <Text>Welcome to YourApp.</Text>
          <Button href="https://yourapp.com/dashboard">Get started</Button>
        </Container>
      </Body>
    </Html>
  )
}
```

Preview locally: `npx react-email dev` opens a browser preview.

### Domain verification (do this before sending anything real)

Resend's default `onresend.com` sender hits spam reliably. To send from `hi@yourapp.com`:

1. Buy a domain (Cloudflare Registrar is cheapest)
2. Add the domain in Resend dashboard → get 3 DNS records (SPF, DKIM, DMARC)
3. Add the TXT records to your DNS
4. Wait ~24h for verification
5. Send from `hi@yourapp.com` and inboxing rate jumps

## PostHog setup

```bash
npm i posthog-js posthog-node
```

```tsx
// app/providers.tsx
'use client'
import posthog from 'posthog-js'
import { PostHogProvider } from 'posthog-js/react'

if (typeof window !== 'undefined') {
  posthog.init(process.env.NEXT_PUBLIC_POSTHOG_KEY!, {
    api_host: '/ingest',           // reverse proxy to avoid ad blockers
    person_profiles: 'identified_only',
    capture_pageview: false,        // manual control
  })
}

export function PHProvider({ children }: { children: React.ReactNode }) {
  return <PostHogProvider client={posthog}>{children}</PostHogProvider>
}
```

### Reverse proxy (recover ~20% of analytics)

Ad blockers (uBlock, Brave) block `*.posthog.com` directly. Proxying through your own domain recovers the data:

```ts
// next.config.ts
export default {
  async rewrites() {
    return [
      { source: '/ingest/static/:path*', destination: 'https://us-assets.i.posthog.com/static/:path*' },
      { source: '/ingest/:path*', destination: 'https://us.i.posthog.com/:path*' },
    ]
  },
  skipTrailingSlashRedirect: true,
}
```

### Identify, then capture conversions

```ts
// after login
posthog.identify(user.id, {
  email: user.email,
  plan: user.subscription?.plan,
  signup_date: user.createdAt,
})

// after logout
posthog.reset()

// the events that actually matter
posthog.capture('signup_completed', { source: 'pricing_page' })
posthog.capture('subscription_started', { plan: 'pro', mrr: 19 })
posthog.capture('aha_moment', { feature: 'export_csv' })
```

Capture conversions and aha-moments. Don't capture every button click — that's noise that fills your event quota without informing decisions.

### Feature flag

```tsx
import { useFeatureFlagEnabled } from 'posthog-js/react'

function NewFeature() {
  const enabled = useFeatureFlagEnabled('new-onboarding-flow')
  return enabled ? <NewFlow /> : <OldFlow />
}
```

### Session replay sampling

```ts
posthog.init(key, {
  session_recording: {
    maskAllInputs: true,                  // safe by default
    maskTextSelector: '[data-private]',   // mark sensitive elements
  },
})
```

## Sentry setup

```bash
npx @sentry/wizard@latest -i nextjs
```

Wizard generates `sentry.client.config.ts`, `sentry.server.config.ts`, `sentry.edge.config.ts`. Then tune for indie scale:

```ts
Sentry.init({
  dsn: process.env.NEXT_PUBLIC_SENTRY_DSN,
  tracesSampleRate: 0.1,            // sample performance traces; full-rate burns quota
  replaysOnErrorSampleRate: 1.0,    // record replays around errors
  replaysSessionSampleRate: 0,      // PostHog handles healthy-path replays
  environment: process.env.NODE_ENV,
})
```

The split with PostHog is important: PostHog records normal sessions for product insight, Sentry records sessions around errors. Recording both burns budget on the same data twice.

## Multi-product unified ops

If you eventually have SaaS + macOS + iOS, run all of them under one account each:

```
Resend       1 account
  ├─ saas.com   (verified)
  ├─ macos.com  (verified)
  └─ ios.com    (verified)
  → one API key, different from: addresses

PostHog      1 organization
  ├─ project: saas-web
  ├─ project: macos-app
  └─ project: ios-app
  → user_id can be shared across projects for cross-product analytics

Sentry       1 organization
  ├─ project: saas-web
  ├─ project: macos-app
  └─ project: ios-app
```

One dashboard to check each morning, instead of three.

## What to skip — see `references/anti-patterns.md`

Google Analytics, Mailgun/SendGrid, Intercom on day 1, 100% replay sampling, posthog-js in Server Components, mixing transactional and marketing email on one subdomain.
