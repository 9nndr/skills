# Atlas Claude Skills

Agent Skills that teach [Claude Code](https://claude.com/claude-code) how to integrate **[Atlas](https://atlasauth.net)** — a drop-in auth platform (sign-in, organizations & B2B SSO/SCIM, fine-grained authorization, machine-to-machine identities, Clerk/Auth0 migration).

This repo is **both a Claude Code plugin and a single-plugin marketplace**, so every skill here auto-loads when you ask Claude to work on Atlas, grounded in the real `@atlasauth/*` packages and the live API — no invented endpoints.

## Install

```
/plugin marketplace add Atlas-Authorization/atlas-claude-skills
/plugin install atlas-auth@atlas
```

Then just describe what you want ("add Atlas sign-in to this Next.js app", "verify the Atlas JWT in this API", "set up B2B SSO") and the matching skill fires automatically. There is also a helper command: `/atlas-auth:atlas`.

## Skills

| Skill | What it does |
| --- | --- |
| **atlas-setup** | Add Atlas sign-in to an app: detect the framework, install the right `@atlasauth/*` package (`nextjs`/`react`/`vue`/`svelte`/`astro`/…), mount `AtlasProvider` or add `atlasMiddleware`, set the publishable + secret key env vars, and drop in `<SignIn />` / `<UserButton />` / `<SignedIn>`. |
| **atlas-verify-backend** | Verify an Atlas session/JWT on a backend with `@atlasauth/backend` (Node) or a per-language SDK (Rust `atlasauth`, `atlas-java`, `atlas-go`, Python `atlas-backend`, Ruby `atlas-auth`, `atlas-php`) — `AtlasBackend.verify` / `authenticateRequest`, the FAPI JWKS, the claims shape, and `has()`/`protect()`. |
| **atlas-orgs-b2b** | Organizations / B2B: create orgs, memberships & roles, invitations, enterprise SSO (SAML/OIDC) + SCIM directory sync, and the active-org claim (`org_id`/`org_role`/`org_permissions`). |
| **atlas-fga** | Fine-grained, relationship-based authorization via the OpenFGA-compatible `/v1/fga` (and `/v1/openfga`) surface with `@atlasauth/fga-js` / `atlas-fga-go` / `atlas-fga` — write a model, write tuples, `check` / `list-objects`. |
| **atlas-machines** | Machine-to-machine / device identities: mint an enrolment token, enroll a device (`public_key_pem` / `device_key`), the challenge→sign→token ceremony for a short `token_use:m2m` JWT, verify it, plus the device registry, caps, and refusal codes. |
| **atlas-migrate** | Migrate off Clerk/Auth0: the `@atlasauth/upgrade` codemod for Clerk codebases, and Atlas's lazy / custom-database migration (`legacy_auth_connection`) that drains the old user store on first login. |

## MCP server

The plugin also wires Atlas's official MCP server ([`@atlasauth/mcp`](https://www.npmjs.com/package/@atlasauth/mcp)), so Claude can manage your instance (users, organizations, invitations, sessions, API keys) directly. On install, set your **Atlas secret key** (`sk_live_…` / `sk_test_…`) when prompted for the plugin's `secret_key` option — it is passed to the server as `ATLAS_SECRET_KEY`.

The server is **read-only by default**; destructive tools are opt-in via the server's `ATLAS_MCP_SCOPES` / `ATLAS_MCP_ALLOWED_TOOLS` env vars (see the [`@atlasauth/mcp` docs](https://www.npmjs.com/package/@atlasauth/mcp)).

## Key reference

- **Backend API (BAPI):** `https://api.atlasauth.net` — authenticate with a secret key `sk_live_…` / `sk_test_…` (server-only).
- **Frontend API (FAPI):** per-instance `https://<slug>-fapi.atlasauth.net` — browser uses the publishable key `pk_live_…` / `pk_test_…`.
- **JWKS:** `https://<slug>-fapi.atlasauth.net/.well-known/jwks.json`; **issuer** = the FAPI origin.
- Docs: <https://atlasauth.net/docs> · OpenAPI: <https://api.atlasauth.net/v1/openapi.json>

## License

MIT
