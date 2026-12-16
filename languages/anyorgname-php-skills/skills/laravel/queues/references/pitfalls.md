---
parent-skill: queues
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/queues/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Laravel Queues

## Workers leak memory without recycling

A long-lived worker accumulates memory across jobs and is eventually killed for
exceeding the limit, dropping the in-flight job.

**Why:** Static caches, event listeners, and retained models keep growing the resident set of a persistent process.

**Fix:** Recycle workers with `--max-jobs` and `--max-time`, cap `--memory`, and avoid
holding large collections in the job after they are processed.

## Poison messages retry forever and block the queue

A job that always throws (a poison message) with no retry limit keeps failing and
being re-queued, wasting workers and delaying healthy jobs behind it.

**Why:** Unbounded retries turn one permanently-broken payload into a queue-wide denial of service.

**Fix:** Set a finite `$tries` (or `retryUntil()`) and a `$maxExceptions` cap so the job is
sent to failed_jobs instead of cycling forever.

## Confusing retry_after with the worker timeout

`retry_after` is a connection setting (when the queue re-offers a reserved job)
while `--timeout` is a worker setting (when the process is killed); they are
different knobs and are easy to swap.

**Why:** If `--timeout` is greater than or equal to `retry_after`, the queue re-dispatches
the job to another worker while the first is still running it, causing duplicates.

**Fix:** Always set `--timeout` a few seconds below `retry_after`, and size `retry_after`
above the job's worst-case runtime.

## Long-lived workers run stale code after deploy

`queue:work` boots the framework once and keeps it in memory, so deployed code
changes are ignored until the worker restarts.

**Why:** Workers silently process jobs with the old code, producing confusing "the fix didn't deploy" bugs.

**Fix:** Run `php artisan queue:restart` at the end of every deploy so workers exit and reload on new code.
