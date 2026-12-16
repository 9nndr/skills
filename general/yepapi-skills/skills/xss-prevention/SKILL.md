---
name: xss-prevention
description: "XSS prevention — Content Security Policy, DOMPurify, output encoding, CSP nonces."
homepage: https://yepapi.com/skills/xss-prevention
metadata:
  tags: [security, xss, csp, sanitization]
---

# XSS Prevention

## Rules

- Set Content Security Policy headers: restrict `script-src` to `'self'` + nonces, block `unsafe-inline`
- Never use `dangerouslySetInnerHTML` without sanitizing with DOMPurify first
- React/Vue/Svelte auto-escape output by default — never bypass with raw HTML injection
- Generate unique nonces per request for inline scripts: `crypto.randomBytes(16).toString('base64')`
- Sanitize user-generated markdown before rendering — use a sanitizing markdown library or DOMPurify post-render
- Enable CSP violation reporting to catch issues in production

```ts
// Next.js CSP headers in next.config.js
const cspHeader = `
  default-src 'self';
  script-src 'self' 'nonce-${nonce}';
  style-src 'self' 'unsafe-inline';
  img-src 'self' blob: data:;
  connect-src 'self';
  frame-ancestors 'none';
  report-uri /api/csp-report;
`.replace(/\n/g, "");
```

```ts
// Safe user HTML rendering in React
import DOMPurify from "isomorphic-dompurify";

function UserComment({ html }: { html: string }) {
  const clean = DOMPurify.sanitize(html, {
    ALLOWED_TAGS: ["b", "i", "a", "p", "br", "ul", "li"],
    ALLOWED_ATTR: ["href"],
  });
  return <div dangerouslySetInnerHTML={{ __html: clean }} />;
}
```

## Avoid

- `dangerouslySetInnerHTML` with unsanitized user content — direct XSS
- `eval()`, `new Function()`, or `document.write()` with any user data
- CSP with `unsafe-inline` and `unsafe-eval` — defeats the entire purpose
- Trusting markdown libraries to be XSS-safe by default — most are not
- Reflecting URL parameters into the page without encoding
