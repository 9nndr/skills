---
name: security-headers
description: "Security headers — helmet.js, HSTS, X-Frame-Options, Permissions-Policy, referrer control."
homepage: https://yepapi.com/skills/security-headers
metadata:
  tags: [security, headers, helmet, hsts]
---

# Security Headers

## Rules

- Use `helmet` middleware in Express/Fastify — it sets secure defaults for all critical headers
- HSTS: `max-age=31536000; includeSubDomains; preload` — force HTTPS for one year
- `X-Frame-Options: DENY` — prevent clickjacking by blocking iframe embedding
- `X-Content-Type-Options: nosniff` — stop browsers from MIME-sniffing responses
- `Referrer-Policy: strict-origin-when-cross-origin` — limit referrer leakage to third parties
- `Permissions-Policy` — disable camera, microphone, geolocation unless your app actually needs them
- Remove `X-Powered-By` header — don't advertise your framework

```ts
// Express with helmet
import helmet from "helmet";
app.use(helmet({
  contentSecurityPolicy: {
    directives: {
      defaultSrc: ["'self'"],
      scriptSrc: ["'self'"],
      styleSrc: ["'self'", "'unsafe-inline'"],
      imgSrc: ["'self'", "data:", "blob:"],
      frameAncestors: ["'none'"],
    },
  },
  hsts: { maxAge: 31536000, includeSubDomains: true, preload: true },
}));
```

```ts
// Next.js headers in next.config.js
const securityHeaders = [
  { key: "Strict-Transport-Security", value: "max-age=31536000; includeSubDomains; preload" },
  { key: "X-Frame-Options", value: "DENY" },
  { key: "X-Content-Type-Options", value: "nosniff" },
  { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
  { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=()" },
];

module.exports = {
  async headers() {
    return [{ source: "/(.*)", headers: securityHeaders }];
  },
};
```

## Avoid

- Shipping without HSTS — users on HTTP are vulnerable to SSL stripping attacks
- `X-Frame-Options: ALLOW-FROM` — deprecated, use CSP `frame-ancestors` instead
- Permissive Permissions-Policy — don't grant camera/mic access "just in case"
- Forgetting headers in Next.js — Express middleware doesn't apply, configure in `next.config.js`
