---
parent-skill: queues
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/queues/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Laravel Queues

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Running queue:work without a process supervisor | The worker exits on fatal errors, deploys, or memory limits, and silently stops processing jobs with no restart. | Manage workers with Supervisor, systemd, or Horizon so they auto-restart and stay running. |
| Serializing heavy state into the job payload | Bloated payloads slow enqueue and dequeue, blow size limits (SQS caps at 256 KB), and can capture stale data. | Pass identifiers (or use `SerializesModels`, which stores only the model key) and<br>reload fresh state inside `handle()`. |
| QUEUE_CONNECTION=sync in production | Inline execution blocks the response and removes all queue benefits — slow requests, timeouts, and no retry safety. | Set a real driver (redis, sqs, or database) in production and run a worker or Horizon to process jobs. |
