---
description: Set up Atlas (atlasauth.net) auth in this project — detect the framework and wire sign-in, then point to the right Atlas skill for backend verification, orgs/SSO, FGA, machines, or migration.
---

# /atlas-auth:atlas

Set up Atlas auth in the current project.

Follow the **atlas-setup** skill now: detect the framework from `package.json`, install the matching `@atlasauth/*` package, mount `AtlasProvider` (or add `atlasMiddleware` for Next.js), set the publishable + secret key env vars, and drop in `<SignIn />` / `<UserButton />` / `<SignedIn>` / `<SignedOut>`.

If the user named a more specific goal, use that skill instead:
- Verify sessions/JWTs on a backend or API → **atlas-verify-backend**
- Organizations, B2B, enterprise SSO (SAML/OIDC), SCIM → **atlas-orgs-b2b**
- Fine-grained / per-object authorization (OpenFGA-compatible) → **atlas-fga**
- Machine-to-machine / device identities → **atlas-machines**
- Migrating off Clerk or Auth0 → **atlas-migrate**

$ARGUMENTS

Ask for the instance's publishable key (`pk_…`), secret key (`sk_…`), and Frontend API host (`https://<slug>-fapi.atlasauth.net`) if they are not already in the project's env. Docs: https://atlasauth.net/docs
