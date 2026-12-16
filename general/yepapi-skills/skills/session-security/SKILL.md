---
name: session-security
description: "Session security — HttpOnly cookies, session rotation, idle timeouts, anti-fixation."
homepage: https://yepapi.com/skills/session-security
metadata:
  tags: [security, sessions, cookies, authentication]
---

# Session Security

## Rules

- Set cookies with `HttpOnly`, `Secure`, `SameSite=Lax`, and `Path=/` — every time, no exceptions
- Rotate session ID on login to prevent session fixation attacks
- Idle timeout: 30 minutes of inactivity invalidates the session server-side
- Absolute timeout: 24 hours max session lifetime regardless of activity
- Store sessions server-side (Redis, database) — the cookie holds only the session ID
- Fingerprint sessions with IP + User-Agent hash — invalidate on mismatch
- Generate session IDs with `crypto.randomBytes(32)` — never sequential or predictable

```ts
// Secure cookie settings
const sessionCookie = {
  httpOnly: true,
  secure: process.env.NODE_ENV === "production",
  sameSite: "lax" as const,
  path: "/",
  maxAge: 24 * 60 * 60, // 24h absolute timeout
};
```

```ts
// Rotate session on login
async function loginUser(req, user) {
  req.session.destroy(); // destroy old session
  const newSession = await createSession({
    userId: user.id,
    fingerprint: hashFingerprint(req.ip, req.headers["user-agent"]),
    createdAt: Date.now(),
    lastActive: Date.now(),
  });
  return newSession.id;
}
```

## Avoid

- Storing session tokens in localStorage — XSS can steal them instantly
- Cookies without `HttpOnly` — JavaScript can read and exfiltrate the session
- Sessions that never expire — stolen session = permanent access
- Keeping the same session ID after login — session fixation attack
- Trusting client-side session data (JWTs with mutable claims stored client-side without server validation)
