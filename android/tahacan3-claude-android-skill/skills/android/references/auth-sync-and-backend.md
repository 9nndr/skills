# Sign-in, sync and a backend for paid APIs

## Make the account optional

Forcing sign-up on first launch loses users of a personal app. Offer "Continue with Google" as the primary button and
"Continue without an account" as a plain text button. The local database is the source of truth either way; signing
in later uploads local data. When the account already has data, ask: merge, or use the account's data.

Show next to the sign-in button, before the user taps it, that data will be stored in the cloud (and in which
country if your privacy law cares), with a link to the privacy policy.

## Google sign-in with Credential Manager

```kotlin
val request = GetCredentialRequest.Builder()
    .addCredentialOption(GetSignInWithGoogleOption.Builder(webClientId).build())
    .build()
val credential = CredentialManager.create(activity).getCredential(activity, request).credential
if (credential is CustomCredential && credential.type == GoogleIdTokenCredential.TYPE_GOOGLE_ID_TOKEN_CREDENTIAL) {
    val idToken = GoogleIdTokenCredential.createFrom(credential.data).idToken
    // Firebase: FirebaseAuth.getInstance().signInWithCredential(GoogleAuthProvider.getCredential(idToken, null))
}
```

- Handle `GetCredentialCancellationException` (user closed the sheet: no error message), `NoCredentialException`
  (no Google account on the device) and the generic `GetCredentialException` separately.
- `webClientId` is the **web** OAuth client id. The google-services plugin generates it as the string resource
  `default_web_client_id`. If you look it up by name (so the project builds without `google-services.json`), resource
  shrinking deletes it and sign-in fails only in release builds. Keep it in `res/raw/keep.xml`:

  ```xml
  <resources xmlns:tools="http://schemas.android.com/tools" tools:keep="@string/default_web_client_id" />
  ```

- Every signing key that will run the app needs its SHA-1 (and SHA-256) in the Firebase project: the debug key, your
  upload key, and Google Play's app signing key (shown in Play Console after the first upload). Missing fingerprints
  show up as sign-in failing with a configuration error.
- Signing out and back in must keep working; test it on a device.
- A second test account with Gmail: `name+test@gmail.com` reaches the same inbox but is a different Firebase user.

## Firestore sync that survives offline devices

The device database stays the source of truth; Firestore is the meeting point.

- **Last writer wins needs enforcing on the server.** Firestore accepts writes in arrival order, so a phone that was
  offline for a week can overwrite newer data with its old edit. Enforce it in security rules: an update must carry a
  newer `updatedAt` than the stored document. The rejected device then downloads the newer version.
- **Deletes leave tombstones** (id, kind, time) so other devices delete too.
- **Fetch incrementally**: remember the last server time seen and query only documents changed since. Reading
  everything on each launch burns the free daily read quota quickly once users have a year of data.
- **Listen only while the app is in the foreground.**
- **Order dependent uploads**: do not upload a child (an entry) before its parent (the item) has reached the server;
  the other device would drop the orphan.
- **Unknown document types**: an old app version that skips a document it cannot parse must not advance its sync
  cursor past it, or it never receives that document after updating. Mark the collection for a full re-read after an
  app update instead.
- **First sign-in on an empty phone**: download everything first and write it in one transaction behind a short
  "Preparing your account" state. Writing documents one by one made the UI fill in item by item.
- **Ship rules before the app**: a new collection or field is rejected by old rules, and the writes queue up on the
  phone. Publish the rules first.
- Security rules should also whitelist fields, types, string lengths and document id formats. Rules cannot limit the
  number of documents a user creates; App Check plus quotas are the remaining defence.

## Account deletion

Both Google Play and most privacy laws require it, in the app and on a web page.

1. Re-authenticate (Google sign-in again) right before deleting: it is irreversible.
2. Delete cloud data first (after the account is gone, security rules no longer let the client delete).
3. Delete the auth account.
4. Wipe local data.

Run the sequence in the process-wide scope. When the auth account disappears the session ends, the screen closes, and
a screen-scoped coroutine dies before step 4. Also leave shared features (teams) and delete server-side data that
belongs to the user (push tokens, settings).

## A backend for paid APIs (LLMs, messaging)

A key inside an APK is public. Put paid calls behind a small server; serverless (Cloudflare Workers, Cloud Functions)
is enough. What the server must do, in order:

1. **Verify the caller.** For Firebase ID tokens, verify the JWT against Google's public keys with the right issuer
   and audience:

   ```ts
   import { createRemoteJWKSet, jwtVerify } from "jose";
   const KEYS = createRemoteJWKSet(new URL(
     "https://www.googleapis.com/service_accounts/v1/jwk/securetoken@system.gserviceaccount.com"));
   const { payload } = await jwtVerify(token, KEYS, {
     issuer: `https://securetoken.google.com/${projectId}`, audience: projectId });
   const uid = payload.sub;
   ```

2. **Verify entitlement on the server** if the feature is paid. A flag sent by the phone can be forged; verify the
   Play purchase token (`billing-and-subscriptions.md`).
3. **Limit usage atomically.** Check-then-increment in two statements lets 50 parallel requests all pass. Do it in one
   SQL statement (SQLite/D1):

   ```sql
   INSERT INTO usage (uid, key, count) VALUES (?, ?, 1)
   ON CONFLICT (uid, key) DO UPDATE SET count = count + 1 WHERE count < ?
   -- success = rows changed > 0
   ```

   Limit per account **and** per purchase token (one subscription used from many accounts must not multiply the
   quota), plus a global daily cap that bounds the worst-case bill. Add a per-minute rate limit at the edge (e.g. the
   Workers Rate Limiting binding).
4. **Bound the input.** Reject bodies over a size limit while reading the stream, then validate with a schema (zod).
   Accept older app versions' request shapes: phones update slowly.
5. **Keep the model, the prompt and the key on the server.** The client sends data, never instructions.
6. **Clamp the output.** Do not trust the model to respect counts or lengths; trim lists and drop items that refer to
   things you did not send.
7. **Expire counters** automatically (daily ones after 2 days, monthly after 2 months) rather than deleting them on
   account deletion: deleting on request lets abusers reset their limits.
8. Calling Google APIs from the server (Firestore REST, FCM v1, Play Developer API): sign a JWT with a service
   account, exchange it at `https://oauth2.googleapis.com/token` for an access token, cache it until shortly before
   expiry. Keep the service-account JSON in the platform's secret store.

Record the previous deployed version before every deploy and the command to roll back to it.

## AI features in a health or wellness app

- Compute numbers on the device with rules; send the model only aggregates and let it interpret. It cannot invent
  numbers it never saw, the request is small, and the screen can show the exact figures from code.
- Tell the model what each number means (unit, window, "times per week" vs "days"), when tracking started, and forbid
  generalizing from an average to individual days. Real-model tests found each of these mistakes.
- No diagnosis, no drug names, suggest seeing a professional only when the data shows a sustained problem.
- Get explicit consent before sending health data to a cloud model; store the consent time and text version; delete
  stored AI results when consent is withdrawn.
- Google Play requires a way to report AI-generated content without leaving the app.
