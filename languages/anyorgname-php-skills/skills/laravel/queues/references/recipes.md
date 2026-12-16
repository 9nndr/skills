---
parent-skill: queues
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/queues/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Laravel Queues

## Recipe: Dispatch Job

1. Run `php artisan make:job SendInvoiceEmail`; it implements `ShouldQueue` and
gets the queueable traits so it runs asynchronously.
   - Verify: The generated class implements `ShouldQueue` and has a `handle()` method.
2. Type-hint dependencies in `handle()` so the container injects them, and set
`public int $tries` and `public array $backoff` for bounded, backed-off retries.
   - Verify: `handle()` receives its dependencies and $tries is a finite number.
3. Dispatch with `SendInvoiceEmail::dispatch($invoice)` (pass an id, not a heavy
graph) and run a worker with `php artisan queue:work` to process it.
   - Verify: The request returns immediately and the worker log shows the job processed once.

## Recipe: Configure Redis Driver

1. Install predis or phpredis, then set `QUEUE_CONNECTION=redis` and configure the
redis connection's `retry_after` in `config/queue.php` above your longest job.
   - Verify: `config('queue.default')` is `redis` and `retry_after` exceeds the max job runtime.
2. Run `php artisan queue:work redis --timeout=<below retry_after>` (or install
Horizon) and manage the process with Supervisor or systemd for auto-restart.
   - Verify: The worker consumes the redis queue and restarts automatically after it exits.
3. Add `php artisan queue:restart` to the deploy pipeline and configure a
failed_jobs store plus alerting so exhausted jobs are surfaced.
   - Verify: A deploy reloads worker code and a forced failure records to failed_jobs and alerts.
