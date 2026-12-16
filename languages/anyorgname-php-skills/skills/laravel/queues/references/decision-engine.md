---
parent-skill: queues
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/queues/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Laravel Queues

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
Do you need real async processing, and if so is the platform managed AWS or
self-hosted with Redis available?

├── No Redis or AWS, low volume: → database driver — zero extra infrastructure and transactional with your data;
fine for low volume but polls and contends on writes as load grows.

├── Redis available, need throughput and Horizon: → redis driver with Horizon — low latency, atomic pops, per-queue autoscaling and
metrics; the default choice for high-throughput self-hosted apps.

├── AWS-managed, no Redis to operate: → sqs driver — fully managed, scales without servers to run; accept ~seconds of
latency and the 15-minute visibility-timeout ceiling.

└── Local dev or tests only: → sync driver — runs jobs inline in the current process; use only in local
development and tests, never in production.

```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | Redis + Horizon | You self-host, need low latency and high throughput, and want Horizon's<br>autoscaling, metrics, and failed-job dashboard. | You have no Redis instance to operate, or the platform mandates a managed queue<br>with no servers. |
| 2 | Amazon SQS | You run on managed AWS, want zero queue servers to operate, and can accept a few<br>seconds of latency and the 15-minute visibility-timeout ceiling. | You need sub-second latency, jobs longer than 15 minutes, or Horizon's<br>per-queue metrics and autoscaling. |
| 3 | Database | Volume is low, you want zero extra infrastructure, and transactional consistency<br>with your application data is valuable. | Throughput is high — polling and row-locking on the jobs table add latency and<br>write contention that Redis or SQS avoid. |
| 4 | Sync (inline) | You are in local development or an automated test and want jobs to run inline for<br>deterministic, immediate execution. | Any production or staging environment — inline execution blocks the request and<br>removes every benefit of queueing. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| After deploying, workers keep running the old job code because long-lived workers<br>boot the framework once and hold it in memory. | Run `php artisan queue:restart` in the deploy pipeline so workers finish the<br>current job and exit, and let the process manager restart them on new code. | New behavior appears in the next job run after the deploy step completes. |
| Jobs exhaust their tries and pile up in the failed_jobs table, and the team is<br>not notified or has no recovery path. | Implement the job's `failed(Throwable $e)` hook to alert and compensate, then<br>triage with `queue:failed` and requeue fixed ones via `queue:retry`. | A forced failure records a row, fires the alert, and `queue:retry` reprocesses it successfully. |
| Jobs land on the queue but are never processed, or QUEUE_CONNECTION is still sync<br>so they run inline instead of asynchronously. | Confirm QUEUE_CONNECTION is set to a real driver, then run a worker<br>(queue:work or Horizon) that consumes the specific queue name. | `php artisan queue:work` drains pending jobs and the jobs table or Redis list empties. |
| A long-lived worker's memory climbs over time and jobs are eventually killed for<br>exceeding the memory limit. | Cap memory with `--memory`, cycle the worker with `--max-jobs`/`--max-time`, and<br>free large models inside the job so the process restarts before it leaks. | `queue:work --max-jobs=1000` recycles the process and resident memory stays bounded across runs. |
| A job runs longer than the connection's retry_after, so the queue keeps releasing<br>and re-running it (the job appears to retry forever or run in duplicate). | Raise the connection's retry_after above the job's worst-case runtime and set the<br>worker --timeout below retry_after so the job is killed, not silently duplicated. | A long job runs exactly once; no duplicate processing appears in logs, and<br>retry_after in config/queue.php exceeds the observed max job duration. |
