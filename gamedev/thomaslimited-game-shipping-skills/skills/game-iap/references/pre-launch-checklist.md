# IAP pre-launch checklist

Run through this before the first paid build reaches testers, and again before production.

## Catalog

- [ ] Product IDs in the game's catalog file match the store console **character for character**
- [ ] IDs contain no version numbers and nothing you would want to change later (they are permanent)
- [ ] Every product is **Active** in Play Console / at least "Ready to Submit" in App Store Connect
- [ ] Bundles cover their parts in `is_covered`, and a bundle owner cannot buy a part
- [ ] Prices set for every market you ship to, and sanity-checked in your home currency
- [ ] A build containing the IDs has reached a track (internal testing is enough) so prices resolve

## Client behaviour

- [ ] Entitlement sync runs at **every launch**, not only when the store screen opens
- [ ] Sync failure (offline) leaves cached entitlements untouched
- [ ] A successful sync **replaces** entitlements, so refunds actually remove content
- [ ] A purchase completing during an in-flight sync is not lost
- [ ] Android: every purchase is acknowledged or consumed within 3 days
- [ ] iOS: `Transaction.updates` listener starts at launch and `finish()` is called after granting
- [ ] Pending purchases grant nothing and show a "waiting for approval" state
- [ ] `USER_CANCELED` / `.userCancelled` shows no error dialog
- [ ] Prices come from the store; no hard-coded currency string reaches the UI
- [ ] Visible, reachable **Restore purchases** control
- [ ] Buying while already owning is impossible from the UI and safe if forced

## Tests

- [ ] Fake backend covers: offline, refund, race, bundle coverage, cancel, unknown SKU
- [ ] Tests run in CI with no store and no network
- [ ] One real end-to-end purchase per platform on a real device with a real account

## Policy

- [ ] All digital content sells through the platform IAP; no external payment path (except a
      US-storefront external link if you deliberately built one)
- [ ] Subscription paywalls state price, period and renewal before purchase
- [ ] If children are an audience: purchase entry is behind a parental gate that a young child
      cannot solve, and the store-listing declarations match
- [ ] Privacy policy mentions purchase processing, and the store data-safety forms match reality

## Money

- [ ] Payments profile complete, tax forms submitted, bank account verified — a live app with an
      incomplete payments profile takes money you cannot withdraw
- [ ] Someone other than the developer has bought one product on a real account and confirmed the
      content appeared, then requested a refund and confirmed it disappeared
