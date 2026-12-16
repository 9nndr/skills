---
name: atlas-setup
description: Add Atlas (atlasauth.net) sign-in/auth to a web app — install the right @atlasauth/* package for the framework (Next.js, React/Vite, Vue, Svelte, Astro, etc.), wrap the app in AtlasProvider or add atlasMiddleware, set the publishable + secret key env vars, and drop in SignIn / UserButton / SignedIn / SignedOut. Use when the user wants to add login, authentication, "sign in with Atlas", or set up Atlas in a frontend project.
---

# Set up Atlas auth in an app

Atlas is a Clerk/Auth0-style auth platform. Keys: **publishable** (`pk_live_…`/`pk_test_…`, browser-safe) and **secret** (`sk_live_…`/`sk_test_…`, server-only). Each instance has a per-instance Frontend API (FAPI) host `https://<slug>-fapi.atlasauth.net`; the Backend API (BAPI) is `https://api.atlasauth.net`.

## 1. Detect the framework
Read `package.json` for `next`, `react`+`vite`, `vue`, `@sveltejs/kit`/`svelte`, `astro`, `nuxt`, `solid-js`, `@builder.io/qwik`, `@tanstack/react-start`, `expo`/`react-native`. Pick the matching package.

| Framework | Package | Also installs |
| --- | --- | --- |
| Next.js | `@atlasauth/nextjs` | `@atlasauth/react` |
| React (Vite/CRA) | `@atlasauth/react` | |
| Vue 3 | `@atlasauth/vue` | |
| Svelte/SvelteKit | `@atlasauth/svelte` | |
| Astro | `@atlasauth/astro` | |
| Nuxt | `@atlasauth/nuxt` | |
| SolidJS | `@atlasauth/solid` | |
| Qwik | `@atlasauth/qwik` | |
| Expo / React Native | `@atlasauth/expo` / `@atlasauth/react-native` | |

Install with the project's package manager, e.g. `npm i @atlasauth/nextjs @atlasauth/react` (or `pnpm add` / `yarn add`). Tip: `npm create @atlasauth/atlas-app` scaffolds a pre-wired Next.js or React+Vite starter.

## 2. Set env vars
Frontend keys are PUBLIC-prefixed; the secret key is server-only (never a `NEXT_PUBLIC_`/`VITE_` prefix).

- **Next.js** (`.env.local`):
  ```
  NEXT_PUBLIC_ATLAS_PUBLISHABLE_KEY=pk_test_...
  NEXT_PUBLIC_ATLAS_FRONTEND_API=https://<slug>-fapi.atlasauth.net
  ATLAS_JWKS_URL=https://<slug>-fapi.atlasauth.net/.well-known/jwks.json
  ATLAS_ISSUER=https://<slug>-fapi.atlasauth.net
  ATLAS_SECRET_KEY=sk_test_...
  ```
- **Vite/React** (`.env`): `VITE_ATLAS_PUBLISHABLE_KEY=pk_test_...` and `VITE_ATLAS_FRONTEND_API=https://<slug>-fapi.atlasauth.net`.

## 3. Wrap the app in the provider

**React / Vite** — mount `<AtlasProvider>` at the root:
```tsx
import { AtlasProvider } from '@atlasauth/react';
<AtlasProvider
  publishableKey={import.meta.env.VITE_ATLAS_PUBLISHABLE_KEY}
  frontendApi={import.meta.env.VITE_ATLAS_FRONTEND_API}
>
  <App />
</AtlasProvider>
```

**Next.js (App Router)** — a client component `Providers` mounted in `app/layout.tsx`:
```tsx
'use client';
import { AtlasProvider } from '@atlasauth/react';
export function Providers({ children }) {
  return (
    <AtlasProvider
      publishableKey={process.env.NEXT_PUBLIC_ATLAS_PUBLISHABLE_KEY!}
      frontendApi={process.env.NEXT_PUBLIC_ATLAS_FRONTEND_API!}
    >{children}</AtlasProvider>
  );
}
```

**Vue** — install the plugin in `main.ts`: `app.use(createAtlas({ publishableKey: import.meta.env.VITE_ATLAS_PUBLISHABLE_KEY }))` (from `@atlasauth/vue`).

## 4. Next.js middleware (protect routes at the edge)
`middleware.ts` at the project root:
```ts
import { atlasMiddleware } from '@atlasauth/nextjs';
import { NextResponse, type NextRequest } from 'next/server';
const handle = atlasMiddleware({
  jwksUrl: process.env.ATLAS_JWKS_URL!,
  issuer: process.env.ATLAS_ISSUER!,
  publishableKey: process.env.NEXT_PUBLIC_ATLAS_PUBLISHABLE_KEY,
  signInUrl: '/sign-in',
  publicRoutes: ['/', '/sign-in(.*)'],
});
export function middleware(req: NextRequest) {
  return handle(req as any, NextResponse as any);
}
export const config = { matcher: ['/((?!_next/static|_next/image|favicon.ico|.*\\..*).*)'] };
```
`authMiddleware` is a Clerk-parity alias of `atlasMiddleware`. In server components/route handlers use `auth()` / `currentUser()` from `@atlasauth/nextjs/server` (they read the ambient request; need `ATLAS_JWKS_URL` + `ATLAS_ISSUER`).

## 5. Drop in UI components (`@atlasauth/react`, same names in Vue/Svelte)
- `<SignIn />`, `<SignUp />` — full multi-step hosted-style flows (email/password, OAuth, passkeys, MFA).
- `<UserButton />` — avatar + account menu + sign-out; `<UserAvatar />`.
- `<SignInButton>`, `<SignUpButton>`, `<SignOutButton>`, `<RedirectToSignIn>`.
- `<SignedIn>` / `<SignedOut>` — conditionally render by auth state; `<AtlasLoading>`/`<AtlasLoaded>`.
- `<Protect condition={...}>` — gate UI on a role/permission/plan/feature.
- Orgs: `<OrganizationSwitcher />`, `<OrganizationProfile />`, `<CreateOrganization />`.
- Hooks: `useUser()`, `useAuth()`, `useSession()`, `useOrganization()`, `useSignIn()`, `useSignUp()`.

Example page: route `app/sign-in/[[...rest]]/page.tsx` renders `<SignIn />`; a header renders `<SignedIn><UserButton /></SignedIn><SignedOut><SignInButton /></SignedOut>`.

## 6. Verify
Start the dev server, visit `/sign-in`, complete a sign-in, confirm `<UserButton />` shows the session. For protected API routes / backends, hand off to the **atlas-verify-backend** skill.
