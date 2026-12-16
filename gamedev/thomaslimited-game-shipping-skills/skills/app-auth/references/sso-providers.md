# SSO providers

Verified 2026-09-24.

## Sign in with Google (Android) — Credential Manager

The legacy `GoogleSignInClient` API (`com.google.android.gms.auth.api.signin`) was deprecated in
April 2024 and removed from the Play Services Auth SDK. New work uses **Credential Manager**
(`androidx.credentials`), which handles passkeys, saved passwords and Sign in with Google through
one bottom sheet and deduplicates methods belonging to the same account.

```kotlin
val credentialManager = CredentialManager.create(context)

val googleIdOption = GetGoogleIdOption.Builder()
    .setFilterByAuthorizedAccounts(true)   // returning users: silent, one tap
    .setServerClientId(WEB_CLIENT_ID)      // the WEB client id, not the Android one
    .setNonce(nonce)                       // tie the token to this request
    .build()

val request = GetCredentialRequest.Builder().addCredentialOption(googleIdOption).build()
val result = credentialManager.getCredential(context, request)
// → GoogleIdTokenCredential.createFrom(result.credential.data).idToken
```

Two mistakes that cost an afternoon each:

1. **`setServerClientId` takes the *web* OAuth client ID**, not the Android one — even on Android.
   The Android client exists so Google can check your signing certificate.
2. **Register every signing certificate SHA-1**: debug, upload key, *and* the Play App Signing
   key. A build that works locally and fails from the Play Store is almost always the missing
   Play App Signing SHA-1.

Flow: first call with `setFilterByAuthorizedAccounts(true)` for returning users; if that throws
`NoCredentialException`, call again with `false` to show the full account picker.

Send the ID token to your server; verify signature, `aud` (your client id), `iss`, `exp` and the
nonce there.

## Sign in with Apple

Mandatory on iOS if you offer any other third-party login (guideline 4.8).

```swift
let request = ASAuthorizationAppleIDProvider().createRequest()
request.requestedScopes = [.fullName, .email]
request.nonce = sha256(rawNonce)        // raw nonce goes to your server
let controller = ASAuthorizationController(authorizationRequests: [request])
```

The things that surprise people:

- **Name and email arrive exactly once**, on the very first authorization. Persist them
  immediately. Re-running the flow returns a user identifier and nothing else, forever. Testers
  who "reset" by deleting the app will report the email as missing — they must revoke the app
  under Settings ▸ Apple Account ▸ Sign in with Apple.
- The email may be a **private relay** (`@privaterelay.appleid.com`). It works, but to send mail
  to it you must register your sending domain with Apple. Never treat the relay address as a
  stable public identifier.
- The stable identifier is `credential.user`, scoped to your developer team.
- Check `ASAuthorizationAppleIDProvider().getCredentialState(forUserID:)` at launch to detect
  revoked credentials and sign the user out.
- **On account deletion you must call the Apple REST API to revoke the user's token.** Apple
  checks this. See `compliance-and-account-deletion.md`.
- Sign in with Apple is available on Android and web through Apple's JS/REST flow if you need
  parity.

## Passkeys

Worth adding whenever you have any password at all — they remove the recovery flow that causes
most of your support load.

- Android: `CreatePublicKeyCredentialRequest` / `GetPublicKeyCredentialOption` via Credential
  Manager, plus a `assetlinks.json` on your domain.
- iOS: `ASAuthorizationPlatformPublicKeyCredentialProvider`, plus an
  `apple-app-site-association` file with the `webcredentials` service.
- Both require a **verified domain association**, so a passkey cannot ship without a website.
- Server side you need a WebAuthn/FIDO2 library — do not hand-roll attestation parsing.

## Facebook and other social providers

Add only with a concrete reason (an existing player base, a social graph feature you actually
ship). Each one adds: an SDK, a privacy declaration, a data-deletion callback obligation, and a
review checkpoint. Facebook Login specifically requires a **Data Deletion Request callback** and
periodic app review of the permissions you request.

## Anonymous/guest as a first-class provider

Firebase Auth and Supabase both support anonymous users that are later *linked* to a real
provider, keeping the same uid. If you use one of those, prefer linking over
create-new-and-copy — it avoids the whole merge problem for the common single-device case.
See `game-identity-and-guest-accounts.md` for the case where both sides already have data.

## Backends worth considering

| Option | Good when | Cost to remember |
|---|---|---|
| **Firebase Auth** | mobile game, want anonymous→linked accounts, Play Games integration | Google lock-in; pricing changed with Identity Platform tiers |
| **Supabase Auth** | you already have Postgres, want row-level security | self-managed pieces at scale |
| **Auth0 / Clerk / Stytch** | enterprise requirements, fast start | per-MAU cost grows quickly with a free-to-play audience |
| **Your own** | you have a server team and a real reason | password hashing (argon2id), rotation, reuse detection, breach handling — all yours |

For a game with a million free players, per-MAU auth pricing is the item that surprises the
budget. Check the price at your projected scale before you integrate, not after.
