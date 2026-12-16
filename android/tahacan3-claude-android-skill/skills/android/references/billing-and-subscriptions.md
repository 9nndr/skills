# Play Billing subscriptions

Examples use Play Billing Library 9.x. Read the release notes before upgrading: method names and required calls change
between major versions.

## Model

- In Play Console: one **subscription** product (e.g. `app_pro`) with several **base plans** (`monthly`,
  `six_month`, `yearly`). Free trials and intro prices are **offers** on a base plan.
- An entitlement belongs to the **Google Play account** that bought it, not to your app's login. The same Play
  account on a new phone gets it back by querying purchases; a different Play account does not. If you need it tied
  to your own account (or to share with a partner), verify purchases on a server.
- Real purchases can only be tested after uploading a build to a Play testing track, with license-tester accounts.

## Client

```kotlin
val client = BillingClient.newBuilder(context)
    .setListener { result, _ ->
        when (result.responseCode) {
            BillingResponseCode.OK, BillingResponseCode.ITEM_ALREADY_OWNED -> scope.launch { refresh() }
            BillingResponseCode.USER_CANCELED -> Unit            // not an error
            else -> purchaseFailed.tryEmit(Unit)
        }
    }
    .enablePendingPurchases(PendingPurchasesParams.newBuilder().enableOneTimeProducts().build())
    .enableAutoServiceReconnection()
    .build()
```

- **Single source of truth**: one class exposes `isPro: StateFlow<Boolean>`. Cache the last known value in
  preferences so the app does not flash "free" at launch or when Play is unreachable; only change it on a successful
  query.
- **Refresh every time the app comes to the foreground** (ProcessLifecycleOwner `STARTED`): renewals, cancellations
  and expiries happen outside the app.
- `queryPurchasesAsync(SUBS)` -> active if `purchaseState == PURCHASED` and the product matches.
- **Acknowledge** every new purchase (`acknowledgePurchase`). Unacknowledged purchases are refunded automatically after
  a few days. Retry failed acknowledgements on the next refresh.
- Connect lazily and serialize connection attempts with a `Mutex`; return "unknown" (not "free") when Play does not
  answer.

## Showing plans

- `queryProductDetails` returns only the offers this user is **eligible** for; a trial offer disappears for someone
  who already had one. Treat "trial offer present" as the signal to show trial wording.
- The base plan's offer id is empty. Prices are micros (`priceAmountMicros / 1_000_000`), periods are ISO 8601
  (`P1M`, `P1Y`, `P1W`). Use `formattedPrice` for display; it is localized.
- Policy (check the current text): price, billing period and automatic renewal must be clear **before** the user taps
  subscribe, next to the button. A per-month breakdown of a yearly price must not be more prominent than the real
  price. Trials must state length, what unlocks, the price after the trial, and how to cancel.
- Prefer honest comparisons: "Monthly would cost X per year" and "save N%" instead of striking through a price that
  was never charged. Several jurisdictions regulate "was" prices.
- Link to Play's subscription management from the app (`https://play.google.com/store/account/subscriptions?sku=<product>&package=<package>`).

## Downgrade behaviour

Decide in advance what happens when Pro ends: e.g. keep the first N items active (in the user's order) and archive
the rest without deleting data, and tell the user once. Run this only when the app itself sees Play report "not Pro"
while running, never at launch before Play answers. Do not apply it to data that arrives through sync or import: a
second device without Pro would archive items on the device that has Pro.

## Debug-only switch

A `BuildConfig.DEBUG`-only toggle that turns Pro on lets you test paid screens on emulators without Play. Make sure
the release build cannot reach it (check `BuildConfig.DEBUG` in the setter too).

## Server verification

The phone sends the purchase token with requests to paid server features. The server calls
`GET https://androidpublisher.googleapis.com/androidpublisher/v3/applications/{package}/purchases/subscriptionsv2/tokens/{token}`
with a service account that has been granted access in Play Console. Treat 400/404/410 as "no subscription", other
errors as "try later" (do not call the paid API). Do not store the raw token; store a SHA-256 hash for per-purchase
quotas. For refunds and cancellations in real time, add Real-time developer notifications (Pub/Sub).

## Revenue facts to confirm before pricing

Google's service fees changed in 2026 and vary by country, program and billing method; see
`monetization-and-growth.md` for the current structure and taxes. An app published
as free cannot later be changed to paid; in-app purchases can always be added to a free app. Confirm current numbers
in Play Console; tax treatment of app income is country-specific and needs an accountant.
