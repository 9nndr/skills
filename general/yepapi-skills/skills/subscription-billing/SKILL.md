---
name: subscription-billing
description: "Stripe subscription lifecycle, plan upgrades/downgrades, usage metering, and billing portal."
homepage: https://yepapi.com/skills/subscription-billing
metadata:
  tags: [stripe, subscriptions, billing, saas]
---

# Subscription Billing

## Rules

- Stripe Subscriptions API for recurring billing — never build custom recurring charge logic
- Webhook-driven: listen to `customer.subscription.created`, `updated`, `deleted`, `invoice.paid`, `invoice.payment_failed`
- Plan changes: use `stripe.subscriptions.update()` with `proration_behavior: 'create_prorations'` for upgrades/downgrades
- Customer Portal: use Stripe Billing Portal for self-service plan management — `stripe.billingPortal.sessions.create()`
- Usage metering: report usage with `stripe.subscriptionItems.createUsageRecord()` — aggregate locally, report to Stripe hourly or daily
- Trial periods: set `trial_period_days` on the subscription — send reminder email 3 days before trial ends
- Payment failures: handle `invoice.payment_failed` — retry logic is Stripe-managed, update user status after final failure
- Sync plan status: store `subscriptionId`, `planId`, `status`, `currentPeriodEnd` in your database — update on every webhook

## Subscription Sync Pattern

```typescript
// Webhook handler
case "customer.subscription.updated": {
  const subscription = event.data.object;
  await db.user.update({
    where: { stripeCustomerId: subscription.customer },
    data: {
      plan: subscription.items.data[0].price.lookup_key,
      subscriptionStatus: subscription.status,
      currentPeriodEnd: new Date(subscription.current_period_end * 1000),
    },
  });
  break;
}
```

## Plan Change Flow

1. User selects new plan in UI
2. Call API route that runs `stripe.subscriptions.update({ items: [{ id, price: newPriceId }] })`
3. Stripe fires `customer.subscription.updated` webhook
4. Webhook handler syncs new plan to database
5. UI reflects new plan on next load

## Avoid

- Trusting client-side plan status — always check database (synced from webhooks)
- Building custom retry logic for failed payments — Stripe handles retries
- Skipping proration on plan changes — users get confused by billing amounts
- Missing `invoice.payment_failed` handler — users stay on paid plan without paying
