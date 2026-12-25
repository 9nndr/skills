---
name: routing-deep-links
description: Navigation and deep links — named routes vs pushed pages vs tabs, replacing start-up screens so Back can't return to them, and one link handler that turns web URLs, notification links and in-content links into typed actions (open item by id/legacy id/slug, open list, named route, in-app or external browser). Use when adding a screen or route, handling a new URL pattern, or debugging a link that opens the wrong place.
---

# Routing and deep links

## Look first

Find the route-name constants, the route table, and the link handler (usually in
`lib/core/routing/`). Check `AndroidManifest.xml` for verified link domains and iOS entitlements
for associated domains.

## Routes

- Named routes for screens reachable without data (splash, onboarding, main shell, settings, static
  pages). Pages that need objects are pushed with `MaterialPageRoute` from the page holding them.
- Tabs inside the main shell are not routes.
- Start-up and onboarding screens leave with `pushReplacementNamed`, so Back never returns to them.

## Link handler

Parse a URL into a `sealed` action, then act on it in one place:

| Action | When |
|---|---|
| Open item (by id, by an older system's id, or by slug) | content URLs, old and new formats |
| Open list (category, author, tag) | list URLs |
| Open named route | app sections (live, settings, …) |
| Open in in-app browser | your own site's pages the app doesn't show natively — avoids a deep-link loop back into the app |
| Open external browser | everything else |

- Notification taps, links inside HTML content, and OS deep links all use the same handler.
- Links from outside the app (OS deep links, notification taps) go through one coordinator that
  holds the latest until the main shell is showing, after splash, onboarding and the first-run tour.
  Cold starts keep splash as the only initial route (`onGenerateInitialRoutes`); warm links are
  taken in `didPushRouteInformation` before `MaterialApp` would push the raw path as a route name.
- Verified links need the site files too: `/.well-known/assetlinks.json` (Android) and
  `/.well-known/apple-app-site-association` (iOS), on every host the app claims.
- New URL pattern = handler change + a parsing test. Never parse URLs inside pages.
- Treat every incoming link as untrusted: only known actions, nothing executed from the URL.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
