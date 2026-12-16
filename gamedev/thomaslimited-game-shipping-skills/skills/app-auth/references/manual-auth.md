# Manual authentication

"Manual" meaning credentials you issue yourself: email/password, email OTP, or magic link.

## Choose one primary method

| Method | Support load | UX on mobile | Use when |
|---|---|---|---|
| **Email OTP (6-digit code)** | low | good — code arrives, paste, done | default choice for mobile-first products |
| **Magic link** | medium | poor on mobile — the link often opens the wrong browser or a different app context | web-first products |
| **Email + password** | high — resets, reuse, breaches | familiar | users expect it, or you need offline credential entry |

If you pick password, **add passkeys alongside** (see `sso-providers.md`). If you pick OTP, you
never store a password at all, which removes an entire class of incident.

## Password rules, if you must

Current guidance (NIST SP 800-63B and every modern equivalent):

- minimum **8** characters, allow at least 64, allow all printable characters including spaces
- **no composition rules** (no "must contain an uppercase and a symbol") — they measurably reduce
  entropy by pushing users to `Password1!`
- **no forced periodic rotation** — rotate only on evidence of compromise
- **check against a breached-password list** (k-anonymity range query against Have I Been Pwned,
  or a local bloom filter of the top million)
- hash with **argon2id** (or scrypt/bcrypt if constrained), per-user salt, parameters tuned to
  ~100–250 ms on your hardware
- never log the password, never email it, never allow it in a URL

## Email verification

Verify before granting anything that costs you money or reaches other users. But let the user
*use* the app while unverified where you can — a hard wall at signup kills conversion.

- codes/links expire in 10–15 minutes
- single use, invalidated on use and on a new request
- rate-limited per email **and** per IP
- the "resend" button has its own cooldown and says how long

## Rate limiting and enumeration

- **Do not reveal whether an email exists.** Same response and same timing for "sent you a code"
  whether or not the account exists. Same for password reset.
- Throttle by account and by IP, with exponential backoff. A CAPTCHA only after repeated failures,
  never on the first attempt.
- Lock out progressively rather than permanently; a permanent lock is a denial-of-service tool
  pointed at your own users.

## Sessions

```
access token   — 15 min, JWT or opaque, sent per request
refresh token  — long-lived, rotating, stored in Keychain/Keystore
```

- **Rotate the refresh token on every use** and record the chain. If an old token in the chain is
  presented again, that is theft: invalidate the whole family and force re-auth.
- Bind the refresh token to a device id where you can, and show the user their active sessions
  with a "sign out everywhere" control.
- On sign-out, revoke server-side. Deleting the local copy alone leaves a valid token in whatever
  copied it.

## 2FA

Add TOTP before SMS. SMS costs money, is SIM-swappable, and needs per-country compliance. If you
have accounts worth attacking, TOTP plus recovery codes (shown once, stored hashed) is the
proportionate answer for a game.

## Offline

A game that must launch offline cannot require a live token check at startup. Pattern:

1. access token valid → proceed
2. expired but refresh token present and last successful auth within N days → proceed in a
   degraded "offline" mode, refresh when a network appears
3. beyond N days → require sign-in for online features only; **local single-player content still
   plays**

Never trap a paying player behind a login screen they cannot pass on a plane.

## Kids

If children are your audience, do not build this. Collecting a child's email triggers verifiable
parental consent under COPPA and the GDPR equivalents, plus Play Families and Apple Kids Category
obligations. Use device-local profiles with no personal data, and put anything parental behind a
gate. See `compliance-and-account-deletion.md`.
