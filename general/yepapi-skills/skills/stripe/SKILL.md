---
name: stripe
description: "Stripe Checkout, webhooks, subscriptions, and idempotency patterns."
homepage: https://yepapi.com/skills/stripe
metadata:
  tags: [stripe, payments, webhooks, subscriptions]
---

# Stripe

## Rules

- Webhook-first architecture — never trust client-side payment confirmation
- Verify webhook signatures: `stripe.webhooks.constructEvent(body, sig, secret)`
- Idempotency keys on all create/update operations: `{ idempotencyKey: uuid }`
- Checkout Sessions for payments — not direct charges
- Customer Portal for subscription management — don't build custom billing UI
- Test mode for development — use `sk_test_` keys, `4242424242424242` test card
- Price IDs from dashboard — don't hardcode amounts in code
- Metadata on objects for internal reference: `{ metadata: { userId, planId } }`

## Avoid

- Trusting client-side success redirects without webhook confirmation
- Hardcoding prices in code — use Stripe Price objects
- Creating customers without linking to your user model
- Missing webhook signature verification — this is a security issue
