---
name: aftercheck
description: Analyzes the code changed in the current task (via git diff) to find what else in the ASP.NET backend and Next.js frontend might be affected, then ACTUALLY VERIFIES the affected areas with dummy test data (not just a checklist) and produces a traced, validated final report. Use this whenever the user is about to finish a task, asks "what should I re-check", "what might break", "regression check", "تأكد انها تشتغل صح", "اختبرها", or before opening a pull request — even if they don't explicitly say "run the impact analysis". Especially useful because this project has no automated test suite, so verification needs to be scoped intelligently and actually executed, not just suggested.
---

# Regression Impact Checklist

Helps a developer answer: "I changed X — what else in the app might now be broken, did it actually break, and what's the proof?"

This project has no automated tests, so the goal is NOT to run a test suite — it's to (1) narrow down a large, vague "test everything" task into a short, specific list of what's at risk, then (2) actually exercise that code with dummy data and trace the result, rather than just telling the user what to go click on themselves.

**Core principle: don't just report what *might* be affected — verify it, and show your work.** Every claim of "this still works" or "this broke" in the final report must be backed by an actual traced request/check the skill ran, not an assumption.

## When to use this

- Right before opening a PR / merging a branch
- Right after finishing a task, before moving to the next one
- Whenever the user asks something like "what should I check", "هل ممكن كسرت شي", "regression", "ايش يتأثر"

## Steps

### 0. (Optional, cheap) Check hotspots before diving in

If this is the start of a work session rather than a single-diff check, it's worth a quick glance at which files have historically caused trouble:

```bash
node scripts/hotspots.js
```

This reads `history.json` (built up over time by step 6/`record_history.js`) and ranks files by how often they've been changed and, more heavily, how often a change to them led to a failed check. If the file you're about to touch is already a known hotspot, treat even a small change to it with extra caution in step 3's prioritization. If no `history.json` exists yet, the script says so plainly — that's expected on a fresh setup, just proceed to step 1.

### 1. Run the impact-analysis script

```bash
node scripts/find_impact.js
```

This compares the working tree against the last commit (uncommitted changes). If the user wants to check a specific branch/PR instead, pass the base ref:

```bash
node scripts/find_impact.js main
```

The script outputs JSON: for every changed `.cs`/`.ts`/`.tsx` file, the symbols it found (classes, interfaces, methods, functions, components), every other file in the repo that references each symbol, a **confidence level** per symbol, and a **hotspot** block if `history.json` has past data on that file.

**What's new here — read this before interpreting the output:**

- **DI/interface awareness (C#)**: when a changed class implements an interface (`class OrderService : IOrderService`), the script also searches for usages of the interface name itself, not just the class name. This catches the very common ASP.NET pattern where callers only ever reference `IOrderService` (constructor injection) and never mention `OrderService` directly — a plain name search would have missed those callers entirely.
- **Confidence levels** (`high` / `medium` / `low` / `n/a`) tell you how much to trust each match:
  - `high` — specific name (often an interface match), few references: very likely a real usage.
  - `medium` — a moderate number of references; probably real, worth a glance.
  - `low` — generic name (e.g. "Id", "Get", "Service") or a very large number of references: likely noise from common naming, don't chase every hit.
  - `n/a` — no references found at all.
  When building the checklist in step 2, weight `high`-confidence findings heavily and mention `low`-confidence ones only briefly (or not at all) so the user isn't drowned in noise.
- **Hotspot block**: if present, it means this file has shown up in past recorded runs. A `timesFailed > 0` note is a strong signal — bump this file's priority in step 3 regardless of how small the current diff looks.

**Still-real limitations to mention to the user if relevant:** this remains regex + text search, not a full call graph. It still misses dynamic dispatch, reflection-based resolution, and dynamic imports in Next.js. Treat the output as a well-informed starting point, not a guarantee of completeness — especially for `low`-confidence or `n/a` results.

### 2. Turn the raw JSON into a checklist, not a file dump

Don't just paste the JSON back at the user. For each changed file:

- **If it's an ASP.NET controller/action** (has `[HttpGet]`, `[HttpPost]`, etc., or lives under `Controllers/`): translate it to the actual route/endpoint (check `[Route(...)]` attributes and the controller name convention) and tell the user which endpoint(s) to hit and with what kind of request.
- **If it's an ASP.NET service/class referenced elsewhere**: list the other backend files that call it, and summarize *what flow* those callers are part of (e.g., "OrderService is also used by RefundController — check that refunds still calculate totals correctly").
- **If it's a Next.js page or API route** (matched as `__ROUTE__:...` in the output, under `pages/` or `app/`): convert the file path to the actual URL route (Next.js file-based routing) and tell the user which page to open in the browser.
- **If it's a shared component/hook**: list every page/component that imports it, and describe what to visually check on each (e.g., "Button is also used on /checkout and /settings — check it still renders and click handlers still fire on both").

### 3. Prioritize — decide what actually gets verified

Group by risk, not by file:

```
🔴 High priority (directly changed logic) — MUST be actually verified in step 4
🟡 Medium priority (shared code, changed indirectly) — verify if feasible, else flag for manual check
🟢 Low priority / worth a glance — mention, don't necessarily verify
```

If the script found 15+ referencing files for one symbol, that's a signal it's a widely-shared primitive (e.g. a base utility) — say that plainly, and verify a representative sample rather than every single caller.

### 4. Verify strictly — actually run it, don't just recommend it

For every 🔴 High priority item (and 🟡 where feasible), don't stop at describing it — execute a real check with dummy/fake data and capture the result. This is the step that turns a guess into evidence.

**Before running anything, confirm the required safety conditions (see "Safety guardrails" below) — target must be local, data must be clearly fake, and mutating requests need the user's awareness.**

**Backend (ASP.NET) — verify with `scripts/verify_endpoint.js`:**

1. Infer the endpoint's expected request shape from the controller action's parameter/model class (look at the `.cs` file — the model's properties tell you what dummy JSON to construct).
2. Build a dummy payload using obviously-fake values (prefix strings with `TEST_`, use clearly out-of-range or placeholder IDs) so it's never mistaken for real data and is easy to spot/clean up later.
3. Run it against the local dev server, e.g.:
   ```bash
   node scripts/verify_endpoint.js \
     --url http://localhost:5000/api/orders \
     --method POST \
     --data '{"productId":"TEST_DUMMY_1","qty":1}' \
     --expect-status 200
   ```
4. Read the trace it prints (request, response, status, timing, pass/fail). If it fails, read the actual response body/error — that's your diagnosis, not a guess.
5. If the local dev server isn't running, say so and ask the user to start it (or start it yourself if you have a way to, e.g. `dotnet run` in the background) before verifying — don't skip verification silently.

**Frontend (Next.js) — verify with the `webapp-testing` skill (Playwright), if available:**

1. Use `scripts/with_server.py` (from the webapp-testing skill) to boot the Next.js dev server if it isn't already running.
2. Navigate to the actual affected route (translated from the file path in step 2, e.g. `pages/checkout.tsx` → `/checkout`).
3. Wait for `networkidle`, then:
   - Take a screenshot as visual evidence.
   - Capture console logs/errors during load and interaction.
   - If the changed component involves an action (button, form), actually perform it with dummy input and check the resulting DOM state, not just that the page loaded.
4. Record pass/fail per page based on: no console errors, expected element present, expected interaction outcome achieved.
5. **Also run a visual regression check** for any affected page whose change could plausibly touch layout/CSS (not just logic):
   ```bash
   python scripts/visual_regression.py --url http://localhost:3000/checkout --name checkout
   ```
   First run for a given `--name` just saves the baseline (nothing to compare yet — that's expected, not a failure). Every run after that reports a pixel-difference percentage against the baseline. This catches layout breakage a functional check would miss entirely — e.g. a shared component's CSS change that pushes something off-screen on a page nobody thought to click through. If a real diff shows up and it's an *intentional* redesign, tell the user and let them decide whether to delete the old baseline so the new look becomes the accepted baseline going forward — don't do that silently.

If Playwright/webapp-testing isn't available in this environment, say so explicitly and fall back to a clearly-labeled manual checklist for the frontend portion (including visual checks) instead of silently skipping verification.

### 5. Validation rules to apply to every check

A check only counts as "passed" if it satisfies the relevant rules below — don't mark something ✅ on a technicality (e.g. a 200 response with an error message inside the body is a FAIL):

- **Status/shape**: response status matches what a healthy call should return (2xx for valid dummy input, expected 4xx for intentionally invalid input); response body matches the expected schema (right fields present, right types).
- **No silent errors**: no unhandled exceptions, stack traces, or `console.error` output — even if the status code looks fine.
- **Round-trip integrity**: if you sent dummy data, the response reflects it correctly (e.g. an echoed field matches what you sent) — catches silent data-mangling bugs.
- **Boundary sanity**: for endpoints/components that take input, verify at least one clearly-invalid dummy input is rejected properly (not crash, not silently accepted) — this is where regressions from refactors often hide.

### 6. Safety guardrails — apply to every verification task, no exceptions

- **Local only, by default.** `verify_endpoint.js` refuses non-localhost URLs unless `--allow-remote` is explicitly passed — never target a staging/production URL for a "dummy data" check. Don't override this without explicit user confirmation for that specific request.
- **Obviously-fake data only.** Prefix test values (`TEST_`, `DUMMY_`) so they're never confused with real records and are trivially greppable for later cleanup.
- **Be extra cautious with mutating requests (POST/PUT/DELETE/PATCH), even locally.** Before running one against a local dev DB, tell the user what you're about to send and why. For destructive operations (DELETE, or anything that looks irreversible), ask for explicit confirmation first rather than assuming it's fine because it's "just dev."
- **Never log or print secrets/tokens** that might appear in headers or env vars while tracing requests — redact anything that looks like a credential in the final report.
- **Timeouts, always.** Both scripts enforce request/operation timeouts so a hung endpoint doesn't stall the whole verification run — don't remove or drastically increase these without reason.
- **If any of the above can't be satisfied** (e.g. no local dev server available, verification would require touching data you can't confirm is safe to touch), stop and say so plainly instead of silently downgrading to an unverified checklist.

### 7. Final report — what was done, and the actual result

Close with a report the user can trust at a glance, structured like:

```
## Verification summary

Changed: OrderController.CreateOrder, OrderSummary.tsx

✅ POST /api/orders — tested with TEST_DUMMY_1, expected 200, got 200.
   Response correctly echoed qty=1. Round-trip OK.

✅ /checkout page — loaded cleanly, no console errors.
   Clicked "Add to cart" with dummy product, cart count updated 0 → 1 as expected.

❌ /admin/orders — GET returned 500.
   Error body: "NullReferenceException in OrderService.GetAll — line 42"
   Likely cause: OrderService.CalculateTotal change didn't handle the null discount case
   used by the admin list view. Needs a fix before merge.

Not verified (recommend manual check): Button component — 15+ usages across the app,
too broad to script confidently; spot-check /settings and /profile visually.
```

Always state explicitly which items were **actually executed and verified** vs. which were only **flagged for manual review** — never blur the two together.

### 8. Record this run so future runs get smarter

After presenting the report, log it — this is what powers the hotspot detection in step 0 of every future run:

```bash
node scripts/record_history.js \
  --changed "Controllers/OrderController.cs,pages/checkout.tsx" \
  --check "POST /api/orders:pass" \
  --check "/checkout page:pass" \
  --check "/admin/orders:fail" \
  --notes "NullReferenceException in OrderService.GetAll"
```

Do this every time, pass or fail — a clean run still teaches the hotspot system "this file was touched and nothing broke," which matters for the risk score too. This is a quick, silent bookkeeping step; don't make a big deal of it to the user, just do it and move on.

### 9. Offer the natural follow-up

After the report, offer — don't force — one of:
- Writing a minimal automated test for the highest-risk changed piece, based on the dummy check that just passed/failed (a good way to start test coverage incrementally: test what you touch)
- Re-running the full verification after the user fixes a failure, to confirm the fix

## Notes on the scripts

- `scripts/find_impact.js` requires Node.js and must be run from inside the git repo (or any subdirectory of it — it resolves the repo root itself via `git rev-parse`). Uses `grep -rl -w` under the hood (available by default on macOS/Linux; on Windows use WSL or Git Bash). Reads `history.json` if present to attach hotspot data.
- `scripts/verify_endpoint.js` requires Node.js 18+ (uses built-in `fetch`). No dependencies to install. Refuses non-local URLs by default — see Safety guardrails above.
- `scripts/visual_regression.py` requires Python, Playwright, and Pillow (`pip install Pillow --break-system-packages`). Refuses non-local URLs by default, same as `verify_endpoint.js`. Baselines are stored under `.agents/skills/aftercheck/baselines/` — decide with the user whether to commit these (reproducible regression detection for the team) or gitignore them (avoids repo bloat from binary PNGs); either is reasonable.
- `scripts/record_history.js` / `scripts/hotspots.js` require Node.js only. History is stored at `.agents/skills/aftercheck/history.json` — same commit-or-gitignore tradeoff as baselines applies here.
- Frontend verification depends on the separate `webapp-testing` skill (Playwright) being available in the environment. If it isn't, verification falls back to a manual checklist for the frontend portion only — the backend verification via `verify_endpoint.js` has no such dependency.
