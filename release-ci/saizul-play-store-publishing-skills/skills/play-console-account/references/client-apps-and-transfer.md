# Publishing a client's app, and transferring apps

## Preferred: client-owned account, developer invited

1. The client creates the Play Console account (organization if they are a business) and pays
   the registration fee with their own card.
2. The client opens *Users and permissions* and invites the developer's Google account.
3. Grant only what is needed, for example: create and edit draft apps, manage testing tracks,
   release to production, manage store presence, reply to reviews. Leave financial data,
   order management and user management with the client.
4. The developer uploads builds with Play App Signing enabled. Keep the upload key in the
   agency's secure store and document how to reset it (the client's account owner can request
   an upload key reset).
5. At handover, remove the developer's access or reduce it to view-only.

Never ask a client for their Google password or 2-step codes, and never create an account in the
client's name yourself.

## When the app is in the wrong account: app transfer

Play Console has an app transfer flow (see the Help Center article "Transfer apps to a different
developer account" for the current steps and requirements). Prepare this checklist:

- Both accounts active and in good standing; the receiving account fully verified.
- The receiving account ID (Play Console > Settings > Developer account) and anything else the
  current form asks for.
- What moves with the app: listing, reviews and ratings, installs and statistics, Play App
  Signing key, in-app products and subscriptions, testing tracks.
- What does not move automatically and must be handled separately:
  - Firebase project (transfer project ownership or re-link), Google Cloud project, API keys
  - AdMob app (link the app in the new AdMob account), Google Analytics properties
  - Play Games Services project, Google Sign-In OAuth clients (check SHA-1 / SHA-256 values)
  - Merchant/payments profile: subscription revenue goes to the new account after transfer
- Users with active subscriptions: tell them if the seller name on their receipts will change.
- The new owner must keep the same package name; you cannot change it during a transfer.
- Expect a short review period; do not publish updates while the transfer is pending.

## Account deleted or closed

An app in a closed or terminated account cannot be transferred. A new account must publish a
new package name, and users must reinstall. This is why ownership should be right from day one.
