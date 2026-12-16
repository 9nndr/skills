# Server-side validation

## Do you need it?

| Situation | Verdict |
|---|---|
| Single-player game, local save, cosmetic or content unlocks | No. Client-side entitlement with store sync is proportionate. A cheater who unlocks levels for themselves costs you nothing real. |
| Anything with a server-held balance, leaderboard economy, or trading | Yes. Non-negotiable. |
| Subscriptions | Yes in practice — renewal state lives on the store's servers and you need notifications to track it. |
| Cross-device entitlements you promise to restore | Yes, or accept "restore only via the same store account". |

Do not add a server "for security" if the thing being protected only affects the buyer's own
device. It adds an outage mode to a game that previously had none.

## The shape

```
client buys → gets purchase token (Android) / transaction id (iOS)
           → POST to your API with the token + user id
server     → calls the store API to verify
           → checks: package/bundle id, product id, purchase state,
                     not already redeemed by another user
           → records entitlement against the user
           → returns entitlement set
client     → caches entitlement locally for offline play
```

**Never trust a client-reported "I bought X".** Trust only the token, and only what the store's
API says about it.

## Android

- `androidpublisher.purchases.products.get(packageName, productId, token)` — one-time products.
- `androidpublisher.purchases.subscriptionsv2.get(packageName, token)` — subscriptions.
- Auth with a Google Cloud **service account** granted access in Play Console
  (Users and permissions ▸ invite the service account email ▸ grant "View financial data" and
  app-level access). Never ship the key with the app.
- Acknowledge either client-side or server-side (`purchases.products.acknowledge`), but exactly
  once, and within 3 days.
- **RTDN**: Play Console ▸ Monetization setup ▸ set a Pub/Sub topic. You get
  `ONE_TIME_PRODUCT_*` and `SUBSCRIPTION_*` events plus `VOIDED_PURCHASE`. Subscribe with a push
  endpoint and acknowledge the Pub/Sub message only after you have committed the change.

## iOS

- **App Store Server API** — `GET /inApps/v1/transactions/{transactionId}`. Authenticate with a
  JWT signed by an App Store Connect API key (Keys ▸ In-App Purchase).
- The response is **JWS**. Verify the `x5c` certificate chain up to Apple's root, check the
  `bundleId`, and only then read the payload.
- **Server Notifications V2** — one URL for production, one for sandbox. Handle at minimum
  `REFUND`, `REVOKE`, `CONSUMPTION_REQUEST`, `DID_CHANGE_RENEWAL_STATUS`, `EXPIRED`.
- Apple retries failed notifications, so your handler must be idempotent on
  `notificationUUID`.

## Idempotency and replay

Store the raw token/transaction id with a unique constraint. Two requests with the same token must
produce one entitlement. This is not theoretical: retries, app restarts mid-flow and the
`Transaction.updates` listener all deliver the same purchase more than once.

Also check the token has not already been redeemed by a *different* user id — that is the
classic "sell my receipt on a forum" attack.

## Refunds

Both stores refund without asking you. Your server learns via RTDN / Server Notifications.
Decide the policy explicitly:

- content unlock → revoke
- consumed currency already spent → usually do not claw back, but flag the account; repeated
  refund-after-spend is fraud and both stores expose the signal
- subscription refund → revoke immediately, do not wait for period end

## Keys

Service account JSON, App Store Connect `.p8`, and Pub/Sub credentials are production secrets.
Environment variables or a secret manager, never the repo, never the client bundle. Rotate when
someone leaves. An attacker with your Play service account key can read your revenue and, with a
wider role, publish builds.
