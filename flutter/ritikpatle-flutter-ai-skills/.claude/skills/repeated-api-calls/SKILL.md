---
name: repeated-api-calls
description: Stopping the same API call from firing more than once when it shouldn't — one in-flight call shared by every caller that asks for it, guarding double-taps on submit/action buttons, debouncing rapid-fire triggers (typing, scroll, resize), never letting an automatic trigger retry a failure in a loop, exponential backoff with a cap, dropping stale responses, and a "no progress" stop for paging against a stuck backend. Use when a button or action can be triggered twice quickly, a screen reloads more than it should, a retry loop could hammer the server, or two callers might request the same data at once.
---

# Repeated API calls

## Look first

Open the ViewModel/Cubit for the screen in question: does it already guard an action with an
`isLoading`/`isLoadingMore`/`isSubmitting` flag? Is there a debounce `Timer`? Is the same use case
or repository method reachable from more than one screen or widget at once? Match what the feature
already does before adding a new guard shape.

## Why it matters

A duplicate call wastes data and battery, can double-apply a server-side action (an extra "like",
a double submit), can race the UI into showing an older result after a newer one already arrived,
and reads to a user as "I tapped it once and it did it twice."

## One logical action, one call in flight

- Before firing a call, check whether its own in-flight flag is already set; if it is, return
  instead of racing a second identical call. One boolean per action (`isLoading`, `isLoadingMore`,
  `isSubmitting`) is enough inside a single ViewModel — no map needed.
- When the *same* request can genuinely be triggered from more than one place at once (two screens
  sharing a repository, two widgets asking for the same resource), keep a single in-flight
  `Completer`/`Future` for it; every caller awaits that same one instead of starting a new request,
  and the field is cleared in a `finally` once it completes or fails. This is the same mechanism
  `auth-login` uses so three requests hitting an expired token in parallel cause one refresh, not
  three.
- Disable or ignore the control that triggered the call for as long as it's in flight
  (`onPressed: isSubmitting ? null : _submit`) instead of relying on the user not tapping twice —
  this is also what the overlap/tap tests in `ui-layout-widgets` and `testing` check for.

## Debounce rapid-fire triggers

- Typing, resizing, fast repeated scroll events: restart a short timer (~300 ms) on every event and
  call only when it fires; cancel the timer when the widget/Cubit is disposed or closed — a call
  that lands after that is a leak, and emitting from a closed Cubit is a bug in itself.
- A trigger that repeats the exact request already shown or already pending (same query, same
  filter) is dropped before the timer even starts, not merely deduplicated after it fires.
- An explicit action — pull-to-refresh, a submit, opening the screen — bypasses the debounce and
  runs immediately; debouncing is for events the user doesn't consciously repeat, never for an
  intentional one.

## Never let an automatic trigger retry a failure in a loop

- A scroll listener, a resume-from-background check, or a reactive stream must never itself retry
  a call that just failed — only an explicit user action (tapping Retry) retries. Otherwise a
  failing endpoint gets hit on every scroll pixel or every time the app comes back to the
  foreground.
- When an automatic retry genuinely is warranted (e.g. reconnecting after a dropped connection),
  use exponential backoff with a small cap (for example 1s, 2s, 4s, capped around 30s) and a
  maximum attempt count — never a tight loop.
- If paging keeps asking the server for "more" but a page comes back with nothing actually new
  (every id already seen), stop asking instead of requesting the next page again — the backend's
  own paging is stuck, and looping against it never resolves on its own.

## Stale responses

- Compare a response against the request's own identity (query, page, filter, id) when it arrives;
  if the screen has since moved on (a newer query, a changed filter, the screen closed), drop the
  response instead of applying it. A race where the *older* request's answer lands after the
  *newer* one's is far more common in practice than it looks on paper.

## Where this already applies

- Search-as-you-type debouncing and dropping stale results: `search`.
- `loadMore()` guarded by `isLoadingMore`/`hasMore`, and automatic paging never retrying a failed
  page on its own: `pagination`.
- A single in-flight token refresh shared by every request that needs one, instead of each
  refreshing separately: `auth-login`.
- Keeping the technical reason for a failure out of the UI either way (a retried call still only
  shows one calm message, not one per attempt): `networking-api`.

## Tests

- Fire the triggering action twice quickly (two taps, two keystrokes inside the debounce window,
  two concurrent callers) and assert the mock use case/repository was called **exactly once**.
- Let the in-flight call resolve or fail, then fire the action again: assert it **is** called a
  second time — the guard must release, not become permanent.
- An automatic trigger (scroll near the end, app resume) does not call again after a failure; an
  explicit Retry does.
- A disposed/closed Cubit never calls or emits after a pending debounce timer or in-flight call
  completes (no "emit after close" in the test output).

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
