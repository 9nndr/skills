---
parent-skill: laravel
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/audit/laravel/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Audit — Laravel Smells

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
For the smell you found, does it expose data or credentials (security), degrade
production behavior (reliability/performance), or is it purely a maintainability concern?

├── Pure maintainability concern: → Lower severity — facade abuse in domain code or business logic in controllers that hurts
testability but does not break production. Emit a finding with modest impact; remediation
is inject dependencies / move logic into services, ranked below security and reliability.

├── Degrades production behavior: → High impact — a sync queue driver in production or an N+1 query on a hot endpoint.
Emit a finding; remediation is switch to a real queue driver / add eager loading, scored
by request volume and user-facing latency.

└── Exposes data or credentials: → Highest severity — a leaked .env secret or a controller taking unvalidated input straight
from the request. Emit a security finding; remediation is rotate the secret / add a
FormRequest, and this outranks pure maintainability items at equal effort.

```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | Leaked .env secrets and unvalidated request input | Credentials are committed to the repo or a controller consumes raw request input with no<br>FormRequest or validator, exposing data or enabling injection. | The .env is git-ignored and inputs already flow through FormRequests, so there is no<br>security exposure to rank. |
| 2 | Sync queue in production and N+1 queries | QUEUE_CONNECTION is sync in a production config, or a hot endpoint issues one query per<br>row, so users feel slow responses and timeouts. | The queue already uses a real driver and the endpoints in question are low-traffic admin<br>screens where latency is irrelevant. |
| 3 | Facade abuse and fat controllers | Domain services reach for facades or static helpers instead of injected dependencies, or<br>controllers hold business logic, making the code hard to test in isolation. | Facades appear only in thin HTTP or console glue where their global convenience is<br>idiomatic and testability is not compromised. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| A `.env` with real credentials is committed to the repo, secrets are hard-coded in config<br>or code, or `env()` is called outside config files so cached config drops the value. | Emit a high-severity AUD-LARAVEL security finding citing the file:line; remediation is to<br>git-ignore .env, rotate the exposed secrets, and read config only through `config()`. | No real secrets remain in version control, exposed credentials are rotated, and the app<br>reads them via `config()` so `config:cache` is safe. |
| Domain or service classes call facades (`DB::`, `Cache::`, `Auth::`) or global helpers<br>directly instead of receiving collaborators through the constructor. | Emit an AUD-LARAVEL finding citing the facade call site as evidence; remediation is to<br>inject the underlying contract via the service container so the class is unit-testable. | The class no longer references the facade, receives the dependency in its constructor, and<br>can be tested with a mock without booting the framework. |
| A controller action reads `$request->input()` / `$request->all()` and either skips<br>validation or validates inline, instead of type-hinting a FormRequest. | Emit an AUD-LARAVEL finding citing the action as evidence; remediation is to extract a<br>FormRequest with `rules()` and `authorize()` and type-hint it in the action signature. | The action receives a FormRequest, invalid input is rejected before the action body runs,<br>and authorization is enforced in one place. |
| A loop iterates an Eloquent collection and accesses a relation per row without eager<br>loading, so the query log shows one query per record on a hot endpoint. | Emit an AUD-LARAVEL finding citing the loop and relation as evidence; remediation is to<br>eager-load with `with()` / `load()` or enable `Model::preventLazyLoading()` in non-prod. | The query count for the endpoint drops from N+1 to a small constant and the debugbar or<br>query log confirms the relation is eager-loaded. |
| A production or shared config sets `QUEUE_CONNECTION=sync` (or leaves the default) while<br>jobs implementing `ShouldQueue` are dispatched, so every job runs inline in the request. | Emit an AUD-LARAVEL finding citing the config line as evidence; remediation is to set a<br>real driver (redis, sqs, database) and run a supervised worker or Horizon. | `config('queue.default')` is a real driver in production and dispatched jobs run on a<br>worker off the request path. |
