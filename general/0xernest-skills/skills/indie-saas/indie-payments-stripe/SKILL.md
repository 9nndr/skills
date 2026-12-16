---
name: indie-payments-stripe
description: Stripe Checkout + Customer Portal + webhook integration for indie SaaS subscriptions, syncing state to Supabase. Covers Stripe vs Paddle/Lemon Squeezy choice (tax handling tradeoff — jurisdiction-dependent, not legal advice), Checkout flow with metadata for user linkage, transactional webhook idempotency, Customer Portal for cancel/upgrade/invoice flows, and the subscription state schema. Make sure to use this skill whenever the user mentions adding payments, subscriptions, monthly billing, Stripe / Lemon / Paddle, webhooks, paywalls, or asks how to charge money for their SaaS — even when they don't say "Stripe" explicitly.
---

# Indie Payments with Stripe

Stripe Checkout (hosted page) + Stripe Customer Portal (hosted account) + webhook to sync state to Supabase. The recipe to charge money without writing payment UI.

## Stripe vs Paddle vs Lemon — the tax question

Stripe wins the indie default because it's the most mature, has the lowest fee (2.9% + $0.30), and a deep ecosystem (Stripe Tax, Connect, Issuing, Atlas...). The trade-off is that **Stripe is not a merchant of record** — your business is the seller, and you're on the hook for sales tax / VAT / GST compliance in every jurisdiction you sell into.

Paddle and Lemon Squeezy act as merchant-of-record (MoR). They handle the tax registration and remittance for you, in exchange for ~5% fees instead of ~3%.

**This is not legal advice.** Tax obligations are jurisdiction-specific and the thresholds below are pre-2026 generalities — confirm with an accountant or read the current docs for the regions you sell to:

| Where your customers are | What typically triggers tax obligation | Indie-friendly default |
|---|---|---|
| US only, < ~$100K/state revenue | Below most states' economic nexus thresholds (varies by state — check) | Stripe, defer tax compliance |
| US only, > $100K/state revenue | State sales tax for digital goods varies a lot | Stripe + Stripe Tax, or MoR |
| EU/UK B2C digital services | **Zero threshold** — first sale triggers VAT obligation | MoR (Paddle/Lemon) or Stripe + tax service |
| Global mix | Multiplies the above | MoR usually simpler |

For native apps:
- **macOS** (DMG, direct distribution): Stripe or MoR
- **Mac App Store**: Apple takes 15-30%, you can't use Stripe
- **iPhone**: StoreKit 2 + RevenueCat — Apple rules require IAP for digital subscriptions

## Setup

```bash
npm i stripe @stripe/stripe-js
```

```ts
// lib/stripe.ts
import Stripe from 'stripe'

// No apiVersion → the SDK uses its own current default, which moves forward as
// you `npm update stripe`. Pin only if you need to lock against an SDK upgrade
// (e.g. you read raw event objects and want field stability).
export const stripe = new Stripe(process.env.STRIPE_SECRET_KEY!, {
  typescript: true,
})
```

If you want to pin an API version explicitly, look up the current value at
[docs.stripe.com/api/versioning](https://docs.stripe.com/api/versioning) — copying a version
string from a tutorial guarantees the SDK is one or two releases behind.

## Single source of truth: `config.ts` plan list

This pattern (popularized by ShipFast) means your pricing page, checkout endpoint, and webhook validation all read from one place. Change a price → one file edit → everything follows.

```ts
// config.ts
export const PLANS = [
  {
    name: 'Pro',
    priceId: process.env.NODE_ENV === 'production'
      ? 'price_1ABCXXX'       // live mode
      : 'price_1DEFXXX',      // test mode
    price: 19,
    features: ['10K MAU', 'Email support'],
  },
  {
    name: 'Team',
    priceId: 'price_1GHIXXX',
    price: 49,
    isFeatured: true,
    features: ['100K MAU', 'Priority support', 'API access'],
  },
] as const
```

## Checkout flow

```ts
// app/api/checkout/route.ts
import { stripe } from '@/lib/stripe'
import { getUser } from '@/lib/auth'
import { PLANS } from '@/config'

export async function POST(req: Request) {
  const { priceId } = await req.json()
  const user = await getUser()
  if (!user) return new Response('Unauthorized', { status: 401 })

  // Critical: verify priceId is in OUR plan list, not whatever client sent
  if (!PLANS.some(p => p.priceId === priceId)) {
    return new Response('Invalid price', { status: 400 })
  }

  const customer = await getOrCreateStripeCustomer(user)

  const session = await stripe.checkout.sessions.create({
    customer: customer.id,
    mode: 'subscription',
    line_items: [{ price: priceId, quantity: 1 }],
    success_url: `${process.env.NEXT_PUBLIC_APP_URL}/dashboard?success=1`,
    cancel_url: `${process.env.NEXT_PUBLIC_APP_URL}/pricing`,
    metadata: { userId: user.id },
    subscription_data: { metadata: { userId: user.id } },
  })

  return Response.json({ url: session.url })
}
```

Client:

```tsx
async function subscribe(priceId: string) {
  const { url } = await fetch('/api/checkout', {
    method: 'POST',
    body: JSON.stringify({ priceId }),
  }).then(r => r.json())
  window.location.href = url   // Stripe-hosted page
}
```

## Webhook — idempotency in a transaction

Stripe retries failed webhooks. The same event may arrive twice. Worse: if you mark an event as processed *before* the business logic finishes and that logic fails, the retry will skip the unfinished work and you've silently lost the event.

The fix is to wrap "mark processed" and "do the work" in a single transaction so they both succeed or both roll back:

```ts
// app/api/webhook/stripe/route.ts
import { stripe } from '@/lib/stripe'
import { dbAdmin } from '@/db/admin'   // superuser — webhooks aren't user-scoped
import { processedWebhooks } from '@/db/schema'

export async function POST(req: Request) {
  const body = await req.text()
  const sig = req.headers.get('stripe-signature')!

  let event: Stripe.Event
  try {
    event = stripe.webhooks.constructEvent(
      body, sig, process.env.STRIPE_WEBHOOK_SECRET!
    )
  } catch {
    return new Response('Bad signature', { status: 400 })
  }

  try {
    await dbAdmin.transaction(async (tx) => {
      // 1. Try to claim this event.id. ON CONFLICT throws → already processed.
      await tx.insert(processedWebhooks).values({ id: event.id })

      // 2. Do the business logic IN THE SAME TRANSACTION.
      //    If anything throws, both the claim and the work roll back,
      //    so Stripe's retry will re-process cleanly.
      switch (event.type) {
        case 'checkout.session.completed':
          await activateSubscription(tx, event.data.object)
          break
        case 'customer.subscription.updated':
        case 'customer.subscription.deleted':
          await syncSubscription(tx, event.data.object)
          break
        case 'invoice.payment_failed':
          await markPastDue(tx, event.data.object)
          break
      }
    })
  } catch (err) {
    // Unique violation = duplicate event = already done → 200, no retry needed
    if ((err as any)?.code === '23505') return new Response('Already processed')
    // Any other error → 500 so Stripe retries
    console.error(err)
    return new Response('Internal error', { status: 500 })
  }

  return new Response('ok')
}
```

The shape `(tx) => activateSubscription(tx, ...)` means your business logic functions must accept the transaction as a parameter and use it for their DB calls. Refactoring this once is worth more than every guarded "is this idempotent?" comment you'll ever write.

## Customer Portal (cancel / upgrade / invoices)

```ts
// app/api/portal/route.ts
export async function POST() {
  const user = await getUser()
  const customer = await getStripeCustomer(user)
  const session = await stripe.billingPortal.sessions.create({
    customer: customer.id,
    return_url: `${process.env.NEXT_PUBLIC_APP_URL}/dashboard/billing`,
  })
  return Response.json({ url: session.url })
}
```

```tsx
<button onClick={async () => {
  const { url } = await fetch('/api/portal', { method: 'POST' }).then(r => r.json())
  window.location.href = url
}}>
  Manage subscription
</button>
```

Never write your own "cancel subscription / change plan / view invoices" UI. The edge cases (proration, cancel timing, plan changes mid-cycle, tax invoices, dunning) are a tarpit. Stripe's portal handles them all.

## Database state for subscriptions

```ts
// db/schema.ts
export const subscriptions = pgTable('subscriptions', {
  userId: uuid('user_id').primaryKey(),
  stripeCustomerId: text('stripe_customer_id').notNull(),
  stripeSubscriptionId: text('stripe_subscription_id'),
  stripePriceId: text('stripe_price_id'),
  status: text().$type<'active' | 'canceled' | 'past_due' | 'trialing' | 'incomplete'>(),
  currentPeriodEnd: timestamp('current_period_end'),
})

export const processedWebhooks = pgTable('processed_webhooks', {
  id: text().primaryKey(),                 // stripe event.id
  processedAt: timestamp('processed_at').defaultNow(),
})
```

## Local webhook testing

```bash
brew install stripe/stripe-cli/stripe
stripe login
stripe listen --forward-to localhost:3000/api/webhook/stripe
# copy the whsec_xxx output into .env.local

stripe trigger checkout.session.completed
stripe trigger customer.subscription.updated
```

## Security checklist

- `STRIPE_SECRET_KEY` is server-only (never in `NEXT_PUBLIC_*`)
- Webhook signature verified via `constructEvent` (do not skip)
- Webhook idempotency + business logic share one transaction
- priceId server-validated against `PLANS` whitelist
- `success_url` does not carry sensitive activation tokens — activation is webhook-driven

## What to skip — see `references/anti-patterns.md`

Custom payment forms, hand-rolled cancel UI, missing idempotency, idempotency without transaction wrapping, trusting client-sent priceId, Stripe on iOS in-app purchases (Apple won't allow it), copy-pasted API version strings from old tutorials.
