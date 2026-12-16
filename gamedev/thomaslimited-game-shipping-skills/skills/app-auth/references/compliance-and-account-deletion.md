# Account deletion and compliance

Verified 2026-09-24.

## Account deletion is mandatory on both stores

**Apple, guideline 5.1.1(v)** — in force since 30 June 2022. If your app supports account
creation, it must let the user **initiate deletion from inside the app**.

What gets rejected:

- a link to "email support" or a contact form
- a deactivation that suspends the account but keeps the data
- a deletion buried three menus deep under a different word
- deletion that requires contacting you for the final step

What passes: a visible control in a predictable place (Settings ▸ Account ▸ Delete account), a
confirmation, and actual deletion of the account record and associated personal data. A
cooling-off window is acceptable if you state the duration and delete at the end of it.

**Google Play** requires the same in-app path **plus a publicly reachable web URL** where a user
can request account and data deletion without installing the app. You declare that URL in Play
Console ▸ Data safety. It must work for someone who has already uninstalled.

## Sign in with Apple: revoke the token

If the user signed in with Apple, deleting their account in your system is not enough — you must
call Apple's REST endpoint to revoke the tokens:

```
POST https://appleid.apple.com/auth/revoke
  client_id, client_secret (a JWT signed with your .p8 key),
  token, token_type_hint=refresh_token
```

Apple checks for this during review of apps that offer Sign in with Apple and account deletion.
Store the refresh token at sign-in time or you will have nothing to revoke later.

## A deletion design that survives review and audit

```
user taps Delete account
  → re-authenticate (recent login or password/biometric)
  → show exactly what will be deleted and what is retained, and why
  → confirm
  → server: mark deleted, revoke sessions, revoke provider tokens (Apple, others)
  → hard-delete or irreversibly anonymize personal data
  → retain only what law requires (purchase/tax records), and say so
  → client: clear tokens, clear local save, return to the first-run state
```

Things to decide **before** writing the endpoint, because they are schema decisions:

- What is personal data here? Display name, email, device ids, IP logs, crash reports,
  analytics ids, support tickets, user-generated content.
- What must be retained? Purchase records for tax and refund handling are usually mandatory —
  retain the transaction, not the person; replace the user reference with an anonymous id.
- Cascade or orphan? Leaderboard entries, guild membership, other players' saved chats.
- Third-party processors: analytics, crash reporting, ad SDKs, your email provider. Each needs
  a deletion call or a documented retention window. Facebook Login specifically requires a data
  deletion callback endpoint.

## Purchases after deletion

Deleting your account does **not** revoke store entitlements — those live with the Apple/Google
account. A user who deletes and re-registers must be able to restore purchases. Say this in the
confirmation text, or you will get "I deleted my account and lost the game I paid for" reviews
that are technically wrong and reputationally real.

## Children

If your audience includes children, the default correct design is **no accounts and no personal
data**.

- **COPPA** (US, under 13) requires verifiable parental consent before collecting personal
  information from a child — and an advertising identifier counts. "Verifiable" means more than a
  checkbox.
- **GDPR** treats children's data with heightened protection; the age of digital consent is 13–16
  depending on the member state.
- **Google Play Families**: your target audience declaration drives the whole policy set,
  including which ad SDKs you may use and what you may collect.
- **Apple Kids Category**: no behavioural advertising, no third-party analytics without consent,
  and parental gates on anything commercial or external.

If you need a parental gate: it must be solvable by an adult and not by a young child. A simple
arithmetic question is the conventional form. Do not use a gate a five-year-old can brute-force
("tap the biggest number"), and do not put a purchase or an external link outside it.

For a children's game, "profiles" with a first name typed by a parent, stored only on the device,
are not an account system and trigger none of this. Keep it that way if you can.

## Privacy policy and store declarations

- A privacy policy URL is required by both stores. It must be reachable, specific to the app, and
  list every third party that receives data (each identity provider, analytics SDK, ad SDK).
- Play **Data safety** and Apple **privacy nutrition labels** must match the shipped behaviour and
  each other. A mismatch is itself a violation.
- Re-check both whenever you add an SDK. Adding an identity provider changes what you collect,
  and the declaration is the thing reviewers can check without running your code.
