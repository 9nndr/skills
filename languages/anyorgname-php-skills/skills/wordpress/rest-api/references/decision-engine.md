---
parent-skill: rest-api
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/rest-api/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: WordPress REST API

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
Who calls this route — anonymous readers, your own logged-in pages, or an
external machine client?

├── External server or integration, no browser session: → application-passwords — the client sends Basic auth with a per-application,
revocable credential over HTTPS; still enforce capabilities per route.

│   └── Client needs stateless bearer tokens, not Basic auth: → jwt — add a JWT authentication layer when clients need short-lived stateless
bearer tokens; keep the same per-route capability checks.

├── Your own theme or admin pages, logged-in user: → cookie-nonce — rely on the auth cookie plus the wp_rest nonce in the
X-WP-Nonce header, with a capability check in permission_callback.

└── Anonymous read of already-public data: → public — permission_callback __return_true, read-only methods, and no private
fields; still sanitize and validate every argument.

```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | Cookie plus X-WP-Nonce | The caller is your own logged-in theme or admin JavaScript on the same origin. | The caller is an external server or a browserless integration with no<br>WordPress session. |
| 2 | Application passwords | An external server or integration calls the API over HTTPS and you want a<br>built-in, revocable per-application credential. | You need short-lived stateless tokens or the site cannot enforce HTTPS. |
| 3 | JWT bearer tokens | A decoupled or mobile client needs stateless, short-lived bearer tokens and<br>you can add and maintain a JWT auth layer. | Application passwords already meet the need, since JWT adds moving parts and<br>key management. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| A same-origin request from a logged-in user returns 401 with<br>rest_cookie_invalid_nonce. | Send the wp_rest nonce in the X-WP-Nonce header and include credentials so the<br>auth cookie is sent. | The request authenticates and returns the expected 200 response. |
| A parameter is wrongly rejected as invalid, or an out-of-range value reaches<br>the handler unchecked. | Correct the args schema — type, enum, and validate_callback for validation,<br>sanitize_callback for normalization — so each parameter is handled once. | Valid input passes and invalid input returns a rest_invalid_param error. |
| An external integration using Basic auth is rejected even with correct<br>credentials. | Confirm application passwords are enabled, the request uses HTTPS, and the<br>Authorization header reaches PHP (some servers strip it). | The external client authenticates and the permission_callback passes. |
| The client reports invalid JSON or sees stray text before the JSON body. | Remove any echo, print, or var_dump from the callback and hooks, and return a<br>WP_REST_Response instead. | The response body is valid JSON with no leading output. |
| Registering the route logs a doing_it_wrong notice that permission_callback is<br>missing. | Add a permission_callback with a real capability or ownership check, or<br>__return_true only for an intentionally public read. | The notice disappears and the route enforces the intended access. |
