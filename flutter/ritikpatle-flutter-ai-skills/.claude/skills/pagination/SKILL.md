---
name: pagination
description: Paginated lists end to end — page and per_page on every list request, one helper that reads the response's pagination block, a page DTO mapped to a PagedList entity, ViewModel state for loading more, a scroll listener that asks for the next page before the end (also for short first pages and swipe pagers), a footer with spinner or retry, de-duplication, and first-page-only blocks (headers, chips) via include= on the same endpoint. Use when building or changing any list, grid, feed or pager that loads from an API, or fixing "load more" bugs.
---

# Pagination

## Look first

Find the list endpoints and their response envelope (is there a `pagination` or `meta` block?),
one existing list data source, its ViewModel state, and the list widget. Check whether lists are
`ListView`, `CustomScrollView` slivers, grids or a `PageView` pager.

## Request and response

- Every list request sends `page` (1-based) and `per_page`, from one page-size constant.
- One shared helper decides whether more pages exist: `pagination.has_next_page`, else
  `current_page < total_pages`, else "a full page came back". An empty page always ends the list.
  A page past the end is an empty list from the server, never an error.
- The data source returns a page DTO (`items` + `hasMore`, both nullable); the repository maps it
  to a `PagedList<T>` entity (`items`, `page`, `hasMore`). Mock data sources page their fixed lists
  with the same helper, so mock and real behave the same.
- Things that belong with the list but are needed once (a profile header, category chips, a
  ticker) come with **page 1 of the same endpoint**: ask with a query parameter such as
  `include=author` and read the object next to `data` (top level or under `meta`). Later pages
  carry only items. Don't add a second endpoint for it.
- An offline cache keys entries by page; usually only page 1 needs to work offline.

## State (ViewModel)

- Loaded state: `items`, `page`, `hasMore`, `isLoadingMore`, `loadMoreFailed` (+ any first-page
  blocks), with `copyWith` and every field in `props`.
- `load()` fetches page 1. A refresh that fails while items are shown keeps them.
- `loadMore()` returns at once when `!hasMore`, `isLoadingMore` is set, or nothing is loaded; it
  fetches `page + 1`, then **appends without duplicates** (by id — newest-first lists shift when
  something is published between requests).
- Drop a late page if the query, category or filter changed while it was loading.
- A failed later page sets `loadMoreFailed` and keeps every loaded item. It never becomes the
  page's error state. An automatic trigger (the scroll listener) never retries it itself — only the
  footer's Retry does; general rules for this and other duplicate/retry-loop calls:
  `repeated-api-calls`.

## Triggering the next page

- Lists and grids: a scroll listener at the root of the scrollable calls `loadMore()` when
  `extentAfter` drops under ~600 px. Listen to `ScrollMetricsNotification` too, so a short first
  page that doesn't fill the screen still asks for the next one.
- Swipe pagers (stories, reels): call it from `onPageChanged` when the index is within 2–3 items of
  the end, and once after the first page shows.
- Never call `loadMore()` from `build`/`itemBuilder`; it emits state during a build.

## What the user sees

- The end of the list: a small spinner while loading; after a failure, a compact message with a
  Retry button (in a swipe pager, a final retry page). Nothing when the list is complete.
- Pull-to-refresh starts again from page 1; changing category or query does too.
- Bottom padding for floating bars goes after the footer, not between the last item and it.

## Tests

- The has-more helper: `has_next_page`, `total_pages`, the full-page fallback, empty page.
- ViewModel: page 2 appended without repeats; a failed page keeps the items and sets
  `loadMoreFailed`; two quick `loadMore()` calls make one request; nothing is requested on the
  last page; a late page after the query changed is dropped.
- The scroll listener fires near the end and for a short first page; the footer shows spinner,
  retry or nothing.
- The data source sends `page`, `per_page` and `include` only on page 1, and reads the side
  object when present and `null` when not.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
