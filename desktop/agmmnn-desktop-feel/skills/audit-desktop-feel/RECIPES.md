<!-- Copied from skills/desktop-native/RECIPES.md by scripts/sync-shared.mjs. Edit the source, not this file. -->

# Where fixes go, per framework

Defaults from each framework's official starter. Projects move things; confirm by finding the CSS file the root layout imports.

| Framework | Global CSS | Root layout / entry | Client-only code | Production check | Tauri note |
| --- | --- | --- | --- | --- | --- |
| Vite + React | `src/index.css` | `src/main.tsx` | anywhere | `import.meta.env.PROD` | root element is `#root`; give it `height: 100%` |
| Next.js (App Router) | `app/globals.css` | `app/layout.tsx` | `"use client"` component, effects in `useEffect` | `process.env.NODE_ENV === "production"` | needs `output: "export"`; see WQ-07, WQ-08 |
| React Router (framework mode) | `app/app.css` | `app/root.tsx` | effects in `useEffect` | `import.meta.env.PROD` | run as SPA (`ssr: false`) |
| TanStack Start | `src/styles.css` | `src/routes/__root.tsx` | effects in `useEffect` | `import.meta.env.PROD` | SPA mode (`spa: { enabled: true }`) |
| Astro | `src/styles/global.css` | `src/layouts/*.astro` | a framework island with `client:load` | `import.meta.env.PROD` | static output |
| SvelteKit | `src/app.css` | `src/routes/+layout.svelte` | `onMount` | `!dev` from `$app/environment` | `adapter-static`, `ssr = false` in the root layout |

Rules that apply everywhere:

- Put document-level listeners (DN-06, DN-08, DN-14 click handler, DN-18) in one client-only module mounted once at the root, not in pages.
- Never touch `window`, `document` or `@tauri-apps/api` at module top level in Next.js, React Router, Start, Astro or SvelteKit. Import Tauri APIs inside effects or with `await import(...)` (WQ-07).
- Gate browser-behavior guards (DN-06, DN-07, DN-08) on **inside the shell and a release build of the shell**, never on `import.meta.env.PROD`. The Production check column above is the bundler's flag: right for build-time choices, wrong for these guards. Find out first how the app runs in development (dev server, or a built frontend loaded from disk or a local server) and whether the same build also runs in a browser.
  - Tauri: `isTauri()` from `@tauri-apps/api/core`.
  - Electron: expose both from the preload script. `app.isPackaged` lives in the main process, so pass it through, e.g. with `additionalArguments` in `webPreferences` or a synchronous IPC call at preload time:

    ```js
    // preload.cjs
    contextBridge.exposeInMainWorld("desktop", {
      isElectron: true,
      isPackaged: process.argv.includes("--app-packaged"), // main adds this arg when app.isPackaged
    })
    ```

    **Verify** that `process.argv` is available in a sandboxed preload for your Electron version; otherwise use a synchronous IPC call. Reuse the bridge the app already has if there is one.
  - Tauri: `isTauri()`, and the release flag from the desktop-native skill's TAURI.md (section DN-06, DN-08).
