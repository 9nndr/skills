# Google Play Billing

Verified 2026-09-24 against [release notes](https://developer.android.com/google/play/billing/release-notes).

## Version requirements — read this first

| Fact | Value |
|---|---|
| Latest | 9.1.0 (2026-06-18) |
| Minimum for new apps and updates | **8.0.0**, enforced since 31 Aug 2026 (extensions were available on request to 1 Nov 2026) |
| minSdkVersion since 8.1.0 | 23 |
| targetSdkVersion since 9.0.0 | 35 |

If an existing integration still calls `querySkuDetailsAsync`, it predates v5 and will not build
against v8. Budget real time for the migration; it is not a version bump.

## Removed in v8 — migration map

| Removed | Replacement |
|---|---|
| `querySkuDetailsAsync()` | `queryProductDetailsAsync()` |
| `queryPurchaseHistory()` | `queryPurchasesAsync(QueryPurchasesParams, …)` for owned+pending; voided-purchases endpoint of the Developer API for cancellations; your own server for consumed ones |
| `enablePendingPurchases()` (no args) | `enablePendingPurchases(PendingPurchasesParams)` |
| `queryPurchasesAsync(String skuType, …)` | `queryPurchasesAsync(QueryPurchasesParams, …)` |
| `ProrationMode` | `SubscriptionUpdateParams.ReplacementMode` |
| `enableAlternativeBilling()` | `enableUserChoiceBilling()` |

Terminology also changed: **"in-app items" are now "one-time products"**, and one-time products
gained purchase options and offers (the same shape subscriptions have had). Play Console reflects
this: creating a one-time product is now two steps, product details then a *purchase option*.

## Behaviour change that bites

`queryProductDetailsAsync` in v8 **returns unfetched products with a status code** instead of
silently omitting them. Code written against v7 that did `if (list.isEmpty()) showError()` now
shows prices for products that are actually inactive. Check the per-product status.

Common reasons a product comes back unfetched:

- product is *Inactive* in Play Console (creating it is not enough — you must Activate it)
- no build containing that product ID has ever been published to a track (internal testing counts)
- the package name or signing key does not match the Console entry
- the tester account is not on the testers list

## Purchase flow, minimal and correct

```
startConnection (or enableAutoServiceReconnection, v8+)
  └─ onBillingSetupFinished
       ├─ queryProductDetailsAsync   → prices for the paywall
       └─ queryPurchasesAsync        → sync entitlements (do this EVERY launch)

launchBillingFlow(activity, params)
  └─ PurchasesUpdatedListener
       ├─ OK          → for each purchase:
       │                  purchaseState == PURCHASED ?
       │                    → (validate server-side if you have a server)
       │                    → grant
       │                    → consumeAsync(...)      if consumable
       │                    → acknowledgePurchase(...) if non-consumable/sub
       │                  purchaseState == PENDING ? → show pending, grant nothing
       ├─ USER_CANCELED → not an error. No dialog.
       └─ other         → map to a user-readable message
```

**Acknowledge within 3 days or the purchase is automatically refunded.** This is the single most
expensive Play Billing mistake. `consumeAsync` implies acknowledgement; non-consumables and
subscriptions need an explicit `acknowledgePurchase`.

## Response codes worth handling by name

| Code | Meaning | UI |
|---|---|---|
| `USER_CANCELED` | backed out | nothing |
| `ITEM_ALREADY_OWNED` | entitlement desync | run a sync, then grant silently |
| `ITEM_UNAVAILABLE` | product not active / wrong track | "temporarily unavailable" |
| `SERVICE_DISCONNECTED` / `SERVICE_UNAVAILABLE` | transient | retry with backoff |
| `BILLING_UNAVAILABLE` | Play Store blocked or account cannot pay (v9 changed this from `ERROR`) | hide the store, do not loop |
| `DEVELOPER_ERROR` | your params are wrong | never show to users; assert in debug |

v8 added sub-response codes on `launchBillingFlow`, including
`PAYMENT_DECLINED_DUE_TO_INSUFFICIENT_FUNDS` and `USER_INELIGIBLE` — useful for messaging, not
for control flow.

## Play Console setup

1. **Monetize ▸ Products ▸ One-time products ▸ Create product.**
2. Product ID is **permanent and non-reusable**. Match it to the catalog file exactly; one
   wrong character means the product silently does not appear in game.
3. Step 2 is the purchase option. Its code is separate from the product ID and is not shown to
   users; `buy` works, and if the Console rejects it as duplicate use `<product-id>-buy`
   (hyphens only, no underscores in that field).
4. Set the base price in one currency, use **Update exchange rates** to fill the rest, then fix
   the markets you care about by hand.
5. **Activate.** An inactive product returns no price.
6. Upload a build containing the IDs to at least internal testing before prices resolve.

## Testing

- **License testers**: Play Console ▸ Setup ▸ License testing. Account-level, applies to all your
  apps, gives free "test card" purchases with real dialogs.
- Consumables must be consumed (or refunded via Order management) before the same tester can buy
  again; otherwise you get `ITEM_ALREADY_OWNED`.
- Static test SKUs (`android.test.purchased`) still exist but exercise almost none of the real
  flow. Use them only to prove the bridge is wired.
- Internal testing track propagates in minutes; closed testing can take hours. Product changes
  can take up to a few hours to appear regardless.

## Server side

- **Real-time developer notifications (RTDN)** over Pub/Sub tell your backend about refunds,
  revocations and subscription changes. Without it, a refunded player keeps server-side content
  until their next client sync.
- `purchases.products.get` / `purchases.subscriptionsv2.get` in the Play Developer API validate a
  purchase token. Use a service account, never ship its key in the app.
- The voided-purchases endpoint is the replacement for the removed client-side purchase history.
