# Oban Background Jobs Reference

Quick reference for Elixir Oban patterns.

## Oban Pro Detection

**Before applying patterns, check for Oban Pro:**


**If Oban Pro detected**, use Pro patterns for ALL new workers:

| Standard Oban | Oban Pro |
|---------------|----------|
| `use Oban.Worker` | `use Oban.Pro.Worker` |
| `def perform(%Job{})` | `def process(%Job{})` |
| `Oban.Testing` | `Oban.Pro.Testing` |
| Advisory lock engine | `Oban.Pro.Engines.Smart` |

**Pro features** (all optional): `args_schema` (typed args), Workflows, Batches, Chunks,
Relay, hooks, encryption, deadlines, chaining, Smart Engine (global concurrency + rate limiting).
Pro plugins (DynamicCron, DynamicLifeline, DynamicPruner) **enhance** OSS equivalents — swap module, don't run both.

---

## Iron Laws — Never Violate These

1. **JOBS MUST BE IDEMPOTENT** — Safe to retry. Use idempotency keys for payments
2. **JOBS MUST STORE IDs, NOT STRUCTS** — JSON serialization. `%{user_id: 1}` not `%{user: %User{}}`
3. **JOBS MUST HANDLE ALL RETURN VALUES** — `:ok`, `{:error, _}`, `{:cancel, _}`, `{:snooze, _}`
4. **ARGS USE STRING KEYS** — Pattern match `%{"user_id" => id}` not `%{user_id: id}`
5. **UNIQUE CONSTRAINTS FOR USER ACTIONS** — Prevent double-click duplicates
6. **NEVER STORE LARGE DATA IN ARGS** — Store references (IDs, paths), not content
7. **SMART ENGINE: NEVER USE `attempt` TO LIMIT SNOOZES** — Snooze rolls back attempt counter. Use `meta["snoozed"]` instead. Causes infinite loops


## Return Value Meanings

| Return | State | Behavior |
|--------|-------|----------|
| `:ok` | `completed` | Success |
| `{:ok, value}` | `completed` | Success with value |
| `{:error, reason}` | `retryable` | Retry with backoff |
| `{:cancel, reason}` | `cancelled` | Stop permanently |
| `{:snooze, seconds}` | `scheduled` | Delay and retry |

## Quick Decisions

### Which Queue?

- **Critical operations** → High concurrency (20+)
- **Mailers/Webhooks (I/O)** → Medium concurrency (30-50)
- **CPU-intensive** → Low concurrency (3-5)
- **External APIs** → Use `dispatch_cooldown` for rate limiting



# Worker Patterns Reference

## Worker Options

```elixir
use Oban.Worker,
  queue: :mailers,           # Queue name
  max_attempts: 5,           # Retries before discarded
  priority: 1,               # 0-9, lower = higher priority
  tags: ["email"],           # For filtering/monitoring
  unique: [                  # Deduplication
    period: {5, :minutes},
    keys: [:user_id],
    states: [:available, :scheduled, :executing],
    fields: [:worker, :queue, :args]
  ]
```

## Unique Jobs (Deduplication)

```elixir
use Oban.Worker,
  unique: [
    period: {2, :minutes},     # Uniqueness window
    keys: [:user_id],          # Only compare these arg keys
    states: [:available, :scheduled, :executing],
    fields: [:worker, :queue, :args]
  ]
```

## Custom Backoff

```elixir
@impl Oban.Worker
def backoff(%Job{attempt: attempt}) do
  # Exponential with jitter
  trunc(:math.pow(attempt, 4) + 15 + :rand.uniform(30) * attempt)
end
```

## Custom Timeout

```elixir
@impl Oban.Worker
def timeout(_job), do: :timer.minutes(5)
```

## Idempotency Pattern

```elixir
defmodule MyApp.Workers.ChargeWorker do
  use Oban.Worker,
    queue: :payments,
    max_attempts: 3,
    unique: [period: {24, :hours}, keys: [:idempotency_key]]

  @impl Oban.Worker
  def perform(%Job{args: %{"idempotency_key" => key, "user_id" => user_id, "amount" => amount}}) do
    case Payments.find_by_idempotency_key(key) do
      {:ok, existing} ->
        {:ok, existing}

      :not_found ->
        Payments.charge(user_id, amount, idempotency_key: key)
    end
  end
end
```

## Error Handling & Telemetry

```elixir
# In application.ex or telemetry.ex
:telemetry.attach(
  "oban-errors",
  [:oban, :job, :exception],
  &MyApp.ObanErrorReporter.handle_event/4,
  []
)

defmodule MyApp.ObanErrorReporter do
  def handle_event([:oban, :job, :exception], _measure, %{job: job}, _config) do
    %{reason: exception, stacktrace: stacktrace} = job.unsaved_error

    Sentry.capture_exception(exception,
      stacktrace: stacktrace,
      extra: Map.take(job, [:id, :args, :queue, :worker]),
      tags: %{oban_worker: job.worker}
    )
  end
end
```

## Runtime Queue Control

```elixir
# Pause/resume
Oban.pause_queue(queue: :mailers)
Oban.resume_queue(queue: :mailers)

# Scale
Oban.scale_queue(queue: :mailers, limit: 50)

# Start new queue at runtime
Oban.start_queue(queue: :new_queue, limit: 10)
```

## Anti-patterns

```elixir
# ❌ Atom keys in args (JSON roundtrip converts to strings)
def perform(%Job{args: %{user_id: id}})  # Won't match!

# ✅ String keys
def perform(%Job{args: %{"user_id" => id}})

# ❌ Struct in args
%{user: %User{id: 1, name: "Jane"}}  # Can't serialize!

# ✅ Just the ID
%{user_id: 1}

# ❌ Silent failures
def perform(%Job{args: args}) do
  Mailer.send(args["email"])  # Ignores return value!
end

# ✅ Handle all outcomes
def perform(%Job{args: %{"email" => email}}) do
  case Mailer.send(email) do
    {:ok, _} -> :ok
    {:error, :invalid_email} -> {:cancel, "Invalid email"}
    {:error, reason} -> {:error, reason}
  end
end
```

---

# Queue Configuration Reference

## Basic Configuration

```elixir
# config/config.exs
config :my_app, Oban,
  repo: MyApp.Repo,
  queues: [
    critical: 20,           # High priority, fast
    mailers: 50,            # I/O-bound
    webhooks: 30,           # External API calls
    media_processing: 3,    # CPU-intensive
    external_api: [limit: 5, dispatch_cooldown: 100],
    imports: 10             # Bulk processing
  ],
  plugins: [
    {Oban.Plugins.Pruner, max_age: 60 * 60 * 24 * 7},  # 7 days
    {Oban.Plugins.Lifeline, rescue_after: :timer.minutes(30)}
  ]
```

## Queue Design Principles

- **I/O vs CPU bound** — Separate queues prevent CPU work from blocking I/O
- **External dependencies** — Different APIs get isolated queues
- **Priority separation** — Critical jobs in dedicated high-concurrency queue
- **Rate limiting** — Queue-level `dispatch_cooldown` for API respect

## Connection Pool Sizing

```elixir
# Rule: pool_size >= num_queues + sum(queue_limits) + buffer
config :my_app, MyApp.Repo, pool_size: 25
```

## Cron Scheduling

```elixir
plugins: [
  {Oban.Plugins.Cron,
    timezone: "America/New_York",
    crontab: [
      {"* * * * *", MyApp.MinuteWorker},
      {"0 * * * *", MyApp.HourlyWorker},
      {"0 0 * * *", MyApp.DailyWorker},
      {"0 12 * * MON", MyApp.MondayNoonWorker},
      {"@daily", MyApp.MidnightWorker},
      {"@reboot", MyApp.StartupWorker}
    ]}
]
```

## Smart Engine (Oban Pro)

If using Oban Pro, switch to Smart Engine for multi-node features:

```elixir
config :my_app, Oban,
  engine: Oban.Pro.Engines.Smart,
  queues: [
    default: [local_limit: 10, global_limit: 50],
    api_calls: [
      local_limit: 5,
      rate_limit: [allowed: 100, period: 60]
    ],
    media: [local_limit: 3, global_limit: 10]
  ]
```

- `local_limit` — per-node concurrency (replaces plain integer)
- `global_limit` — cluster-wide concurrency cap
- `rate_limit` — distributed rate limiting (check docs for algorithm/partition options)

### Pro Plugin Config

Pro plugins **enhance** OSS equivalents — swap the module name, don't run both:

```elixir
plugins: [
  {Oban.Pro.Plugins.DynamicCron, crontab: [{"0 0 * * *", DailyWorker}]},
  {Oban.Pro.Plugins.DynamicLifeline, rescue_interval: 60_000},
  {Oban.Pro.Plugins.DynamicPruner, mode: {:max_age, {7, :days}}}
  # Optional: DynamicQueues for runtime queue management
  # Optional: DynamicPrioritizer for starvation prevention
]
```

## Production Checklist

- [ ] Connection pool sized: `>= num_queues + sum(limits) + buffer`
- [ ] Pruner configured with `max_age`
- [ ] Lifeline plugin enabled for stuck jobs
- [ ] Telemetry attached for error tracking
- [ ] Graceful shutdown period set
- [ ] Unique constraints on user-triggered jobs
- [ ] All workers handle return values explicitly
- [ ] Idempotency for critical operations (payments, emails)

---

# Oban Testing Patterns Reference

> **Official docs**: <https://hexdocs.pm/oban/testing.html>
> **Oban Pro testing**: <https://hexdocs.pm/oban_pro/testing.html>

## Oban Pro Testing

> If project uses Oban Pro, use `Oban.Pro.Testing` instead of `Oban.Testing`.
> Pro.Testing API may vary between versions — check `mix hex.docs online oban_pro`.


### Drain Jobs

```elixir
# Pro uses drain_jobs/1 instead of drain_queue/2
assert %{success: 3, failure: 0} = drain_jobs()
drain_jobs(with_scheduled: true, with_recursion: true)
```

### Test Workflows and Batches

```elixir
# Workflow test — insert and drain
test "ETL workflow completes" do
  alias Oban.Pro.Workflow

  Workflow.new()
  |> Workflow.add(:extract, ExtractWorker.new(%{source: "test"}))
  |> Workflow.add(:load, LoadWorker.new(%{}), deps: [:extract])
  |> Oban.insert_all()

  assert %{success: 2} = drain_jobs()
end
```

---

