# Anti-patterns: indie-payments-stripe

## Building your own payment form (card number input)

PCI DSS scope is huge. Storing card data even briefly puts you in compliance territory. Form-jacking attacks specifically target self-hosted card forms. The legal risk dwarfs any UX benefit.

→ Stripe Checkout (hosted page). Never see card data, never store it, never need PCI compliance.

## Writing your own "cancel subscription / change plan / view invoices" UI

Edge cases: proration on plan change, cancel-at-period-end vs immediate, dunning emails, payment method update, tax invoice generation by jurisdiction, currency switching. Each one is correct or your support inbox lights up.

→ Stripe Customer Portal. One API call gets you the whole flow.

## Webhook handler without idempotency

Stripe retries failed deliveries. Network blip = same event arrives twice. Without dedup: 2x credits granted, 2x welcome emails sent, double-counted MRR.

→ Insert `event.id` to a `processed_webhooks` table at the top of the handler. If insert fails (unique constraint), the event was already processed — return 200 and skip.

## Trusting client-sent `priceId`

```ts
// ❌ user can swap priceId for the $1 price
const session = await stripe.checkout.sessions.create({
  line_items: [{ price: req.body.priceId, quantity: 1 }],
})
```

→ Validate priceId is in your `PLANS` const before creating the session. Or look up the price server-side from a plan name.

## Long-running work in the webhook handler

Stripe times out at 30 seconds. If your handler takes longer, Stripe retries — possibly while the original is still running. You get duplicate execution, race conditions, half-processed state.

→ Webhook handler does state updates only (< 1s). For long work (sending welcome email, generating onboarding data, calling third-party APIs), enqueue to a job queue (Trigger.dev, Upstash QStash).

## Multiple Stripe customers for one user

If "Create Customer" runs every checkout, the user accumulates customer records. Now their subscription history, payment methods, and invoices are split across N customers — and merging them in Stripe is a nightmare.

→ On first checkout, save `stripeCustomerId` to your user row. Look it up on subsequent checkouts.

## Listening to only one event type

`checkout.session.completed` fires once at signup. After that, the user can: cancel, upgrade, downgrade, pause, hit `past_due`, recover from `past_due`, get auto-canceled after dunning. Listening only to checkout means your DB state diverges from Stripe within weeks.

→ Listen to at least: `checkout.session.completed`, `customer.subscription.updated`, `customer.subscription.deleted`, `invoice.payment_failed`. Sync the full subscription state on each.

## `STRIPE_SECRET_KEY` in `NEXT_PUBLIC_*` or client code

The secret key can create charges, refund, and access customer data. Leaked = real money loss.

→ Only `NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY` (read-only, designed for client use) goes to the browser. Everything else is server-side.

## Test-mode keys in production

Test priceIds and test secret keys never charge real money. If they slip into prod, you get "subscriptions" that look real but never funded the bank.

→ `process.env.NODE_ENV === 'production'` switch in `PLANS`, env vars set separately per Vercel environment.

## `success_url` carrying activation tokens

```ts
success_url: `/activate?token=${activationToken}`  // ❌ user can craft this URL without paying
```

→ `success_url` is just a UX redirect. Activation happens in the webhook (which Stripe signs).

## Stripe on iPhone in-app purchases

Apple App Store rules require StoreKit for digital goods. Submitting a Stripe-based IAP gets rejected.

→ iPhone: StoreKit 2 + RevenueCat (wraps StoreKit, handles receipt validation, sends webhooks you can sync to Supabase).

## Stripe Connect for a single-product SaaS

Connect is for marketplaces (you pay multiple sellers). A single SaaS doesn't need it; Connect adds complexity (Express vs Standard accounts, KYC flows, transfer schedules) for no benefit.

→ Standard Stripe account.
