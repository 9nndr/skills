# Apple StoreKit 2

Verified 2026-09-24 against [StoreKit documentation](https://developer.apple.com/documentation/storekit)
and the [App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/).

## Use StoreKit 2 unless you support iOS 14

StoreKit 2 (iOS 15+) is a different, much smaller API than the original. It verifies transaction
signatures on device and hands you typed values instead of receipt blobs.

| Task | StoreKit 2 |
|---|---|
| Load products | `try await Product.products(for: ids)` |
| Buy | `try await product.purchase()` |
| Current entitlements | `Transaction.currentEntitlements` (async sequence) |
| Restore | iterate `currentEntitlements`; `AppStore.sync()` only for an explicit user-initiated restore |
| Finish | `await transaction.finish()` |
| Out-of-band purchases | `Transaction.updates` listener |
| Localized price | `product.displayPrice` (already formatted — do not format it yourself) |

## The listener you must not forget

```swift
func startTransactionListener() -> Task<Void, Error> {
    Task.detached {
        for await result in Transaction.updates {
            guard case .verified(let transaction) = result else { continue }
            await grant(transaction.productID)
            await transaction.finish()
        }
    }
}
```

Start it at app launch, before any UI, and keep it for the process lifetime. It delivers: Ask to
Buy approvals (families — very common in kids' games), purchases made on another device,
interrupted purchases, and refunds/revocations. Without it, a parent approves a purchase and the
child's game never unlocks.

`transaction.revocationDate != nil` means refunded or family-shared-revoked → remove the
entitlement.

## Purchase result handling

```swift
switch try await product.purchase() {
case .success(let verification):
    guard case .verified(let t) = verification else { break }   // failed signature check
    await grant(t.productID)
    await t.finish()                                            // MUST finish or it replays
case .userCancelled:
    break                                                       // not an error, no dialog
case .pending:
    break                                                       // Ask to Buy / SCA — grant nothing
@unknown default:
    break
}
```

Unfinished transactions are re-delivered at every launch forever. `finish()` only after the
entitlement is durably stored.

## Testing, in order of fidelity

1. **StoreKit configuration file** (`.storekit` in the Xcode scheme) — works in the simulator with
   no App Store Connect entry at all. Can simulate ask-to-buy, refunds, failures, price changes.
   Fastest loop; catches none of your Console misconfiguration.
2. **Sandbox** — real devices, sandbox Apple Account set in Settings ▸ Developer. Subscription
   renewals are accelerated (1 month → 5 minutes). Products must exist in App Store Connect and
   be in a state at least "Ready to Submit".
3. **TestFlight** — uses sandbox billing, but exercises the real build and real review-adjacent
   configuration.

A first submission that includes IAP must submit the IAP products **with** the build; products
left unsubmitted are a standard rejection.

## Guidelines that get IAP builds rejected

- **3.1.1** — digital content inside the app uses IAP. No external payment sheets for in-app
  content, no "contact us to upgrade".
- **3.1.1(a), US storefront only, since May 2025** — buttons/links to external purchase pages are
  allowed with **no entitlement required**. This is a US-storefront carve-out from a court order,
  not a worldwide rule. Other storefronts still need the StoreKit External Purchase Link
  Entitlement where one exists at all.
- **Missing "Restore Purchases"** for non-consumables. Must be a visible control, not implicit.
- **Consumables that behave like entitlements** — if it never runs out, it is not a consumable,
  and Apple will say so.
- **Kids Category** — no behavioural advertising, and purchase entry behind a parental gate.
  See the `store-listing` skill for the Kids Category and age-rating declarations.
- **Price/subscription disclosure** — for subscriptions, the paywall itself must state price,
  period, and what happens at renewal before purchase.

## Server side

- **App Store Server API** validates a transaction ID and returns signed transaction info.
- **App Store Server Notifications V2** (set the URL in App Store Connect) pushes `REFUND`,
  `REVOKE`, `DID_RENEW`, `EXPIRED` and friends. Same role as Play's RTDN.
- Verify the JWS signature chain against Apple's root CAs; do not trust the payload because it
  arrived at your endpoint.
- The old `verifyReceipt` endpoint is deprecated. Do not build new integrations on it.
