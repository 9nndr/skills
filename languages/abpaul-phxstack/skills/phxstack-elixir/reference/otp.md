# Elixir Idioms

# OTP Patterns Reference

> **Official docs**: <https://hexdocs.pm/elixir/GenServer.html> | <https://hexdocs.pm/elixir/Supervisor.html>
> **Elixir guides**: <https://hexdocs.pm/elixir/introduction.html> (see OTP section)


## Core Rule: NO PROCESS WITHOUT A RUNTIME REASON

Processes model **runtime properties**, not code organization:

- ✓ Concurrency needs
- ✓ Shared resources requiring serialized access
- ✓ Error isolation domains
- ✓ State that survives between operations
- ✗ Code organization (MAJOR ANTI-PATTERN)
- ✗ Stateless computation
- ✗ Namespacing

## BEAM Architecture Context

Understanding these fundamentals explains WHY patterns exist:

- **Processes are cheap**: 2.6KB each, ~134M possible per VM
- **Complete isolation**: Each has own stack/heap/mailbox
- **Messages are copied**: Keep messages small (except binaries >64 bytes)
- **Per-process GC**: No global GC pauses
- **Preemptive scheduling**: Fair CPU time via reductions
- **"Let it crash"**: Focus on happy path, supervisors restart to known-good state

---

## Plain Functions (Default Choice)

```elixir
# DO: Stateless computation
defmodule Calculator do
  def add(a, b), do: a + b
  def multiply(a, b), do: a * b
end

# DON'T: GenServer for stateless work
defmodule Calculator do
  use GenServer
  def add(a, b), do: GenServer.call(__MODULE__, {:add, a, b})
  def handle_call({:add, a, b}, _from, state), do: {:reply, a + b, state}
end
```

## Agent: Simple State

**Use when**: Only get/update operations, no monitors/timers

**Don't use when**: Need handle_info, monitors, distributed system

```elixir
defmodule Counter do
  use Agent

  def start_link(initial) do
    Agent.start_link(fn -> initial end, name: __MODULE__)
  end

  def value, do: Agent.get(__MODULE__, & &1)
  def increment, do: Agent.update(__MODULE__, &(&1 + 1))
  def reset, do: Agent.update(__MODULE__, fn _ -> 0 end)
end
```

## ETS: Shared State Without Serialization

**Use when**: Many concurrent readers/writers, key-value pairs, performance critical

**Don't use when**: Need complex coordination, complex relationships

```elixir
# Create table (usually in Application.start/2)
:ets.new(:my_cache, [:named_table, :public, read_concurrency: true])

# Use from anywhere
:ets.insert(:my_cache, {:key, value})
[{:key, value}] = :ets.lookup(:my_cache, :key)
:ets.delete(:my_cache, :key)
```

## GenServer: Complex State Management

**Use for**: Complex coordination, serializing access, managing external resources, monitors/timers

**DO NOT use for**: Code organization, stateless computation, simple get/update

```elixir
defmodule ConnectionPool do
  use GenServer

  # Client API
  def start_link(opts) do
    GenServer.start_link(__MODULE__, opts, name: __MODULE__)
  end

  def checkout, do: GenServer.call(__MODULE__, :checkout)
  def checkin(conn), do: GenServer.cast(__MODULE__, {:checkin, conn})

  # Server callbacks
  @impl GenServer
  def init(opts) do
    {:ok, %{available: [], checked_out: %{}, max: opts[:max] || 10}}
  end

  @impl GenServer
  def handle_call(:checkout, {pid, _ref}, state) do
    ref = Process.monitor(pid)  # Clean up if caller crashes
    # ... checkout logic
    {:reply, conn, updated_state}
  end

  @impl GenServer
  def handle_info({:DOWN, _ref, :process, pid, _reason}, state) do
    # Clean up crashed process's connections
    {:noreply, cleanup_for_pid(state, pid)}
  end
end
```

### Expensive Initialization

```elixir
# DO: Use handle_continue (OTP 21+)
@impl GenServer
def init(args) do
  {:ok, initial_state, {:continue, :load_data}}
end

@impl GenServer
def handle_continue(:load_data, state) do
  # GUARANTEED to run before any messages
  {:noreply, %{state | data: load_expensive_data()}}
end

# DON'T: send(self(), :init) - not guaranteed order
```

## Task: One-Off Async Work

```elixir
# Fire-and-forget (won't crash caller)
Task.Supervisor.start_child(MyApp.TaskSupervisor, fn ->
  do_background_work()
end)

# Async with timeout and error handling
task = Task.Supervisor.async_nolink(MyApp.TaskSupervisor, fn ->
  might_fail()
end)

case Task.yield(task, 5000) || Task.shutdown(task) do
  {:ok, result} -> result
  {:exit, reason} -> handle_error(reason)
  nil -> handle_timeout()
end

# Concurrent collection processing
urls
|> Task.async_stream(&fetch_url/1, max_concurrency: 10, timeout: 30_000)
|> Enum.map(fn {:ok, result} -> result end)
```

## Supervisor: Fault Tolerance

**Always supervise processes**. Never use `{:ok, pid} = GenServer.start_link(...)` in production.

```elixir
children = [
  {Registry, keys: :unique, name: MyApp.Registry},
  {MyApp.CacheServer, []},
  {DynamicSupervisor, name: MyApp.WorkerSupervisor, strategy: :one_for_one},
  {Task.Supervisor, name: MyApp.TaskSupervisor}
]

Supervisor.start_link(children,
  strategy: :one_for_one,
  max_restarts: 3,
  max_seconds: 5
)
```

### Restart Strategies

| Strategy | Behavior | Use When |
|----------|----------|----------|
| `:one_for_one` | Restart only crashed child | Children are independent |
| `:one_for_all` | Restart all children | Children are tightly coupled |
| `:rest_for_one` | Restart crashed + those started after | Later depend on earlier |

### Restart Types

- `:permanent` - Always restart (default for most workers)
- `:temporary` - Never restart (one-off tasks)
- `:transient` - Restart only on abnormal exit

## DynamicSupervisor: On-Demand Children

```elixir
# Combined with Registry for named access
def start_worker(user_id) do
  name = {:via, Registry, {MyApp.WorkerRegistry, user_id}}
  spec = {Worker, name: name, user_id: user_id}
  DynamicSupervisor.start_child(MyApp.WorkerSupervisor, spec)
end

def find_worker(user_id) do
  case Registry.lookup(MyApp.WorkerRegistry, user_id) do
    [{pid, _}] -> {:ok, pid}
    [] -> {:error, :not_found}
  end
end
```

## Registry: Dynamic Process Naming

```elixir
# Unique registration (no atom explosion)
name = {:via, Registry, {MyApp.Registry, "user:#{user_id}"}}
GenServer.start_link(UserWorker, args, name: name)

# Lookup
case Registry.lookup(MyApp.Registry, "user:#{user_id}") do
  [{pid, _}] -> {:ok, pid}
  [] -> {:error, :not_found}
end

# Pub/sub broadcast (duplicate keys registry)
Registry.dispatch(PubSubRegistry, "topic", fn entries ->
  for {pid, _} <- entries, do: send(pid, {:broadcast, message})
end)
```

---

## Common Scenarios

### Cache

**Pattern**: ETS (not GenServer)
**Why**: Many concurrent readers/writers, no coordination needed

### Rate Limiting

**Pattern**: ETS + optional GenServer for cleanup
**Why**: ETS for fast lookups, GenServer only if need periodic cleanup

### Background Job

**Pattern**: Task.Supervisor (or Oban for persistence)
**Why**: Don't need long-lived state, just async execution

### Connection Pool

**Pattern**: GenServer
**Why**: Need serialization, monitors, complex coordination

### User Session State

**Pattern**: DynamicSupervisor + Registry + GenServer
**Why**: Dynamic per-user processes, fault isolation, named access

---

## Resource Cleanup: try/after (Not try/rescue)

When wrapping code in instrumentation spans, telemetry, or any
resource that needs guaranteed cleanup:

```elixir
# CORRECT: try/after — runs ALWAYS
def instrumented_call(args) do
  span = Tracer.start_span("operation")
  try do
    do_work(args)
  after
    Tracer.finish_span(span)
  end
end

# WRONG: try/rescue — only runs on exception
def instrumented_call(args) do
  span = Tracer.start_span("operation")
  try do
    do_work(args)
  rescue
    e -> Tracer.finish_span(span); reraise e, __STACKTRACE__
  end
  Tracer.finish_span(span)  # Missed if do_work throws non-exception exit
end
```

**Rule**: `try/rescue` only catches exceptions. `try/after`
runs unconditionally — use it for spans, file handles, locks,
and any cleanup that must happen regardless of outcome.

## Anti-Patterns


### 2. Scattered Process Interfaces

```elixir
# ANTI-PATTERN: Calling Agent from multiple modules
Agent.get(MyApp.Cache, &Map.get(&1, key))  # In various modules

# CORRECT: Encapsulate in single module
defmodule MyApp.Cache do
  use Agent
  def get(key), do: Agent.get(__MODULE__, &Map.get(&1, key))
end
```


### 5. Global Singleton Bottleneck

```elixir
# ANTI-PATTERN: Global singleton for per-user data
GenServer.call(UserStateServer, {:get_user, user_id})

# CORRECT: DynamicSupervisor + Registry for per-user processes
name = {:via, Registry, {MyApp.Registry, "user:#{user_id}"}}
```

---

# Pattern Matching Reference

## Function Heads (Preferred)

```elixir
def process(%{status: :active} = user), do: activate(user)
def process(%{status: :inactive} = user), do: deactivate(user)
def process(_user), do: {:error, :unknown_status}
```

## Pin Operator

Match against existing values:

```elixir
expected = :ok
^expected = get_result()  # Only matches if returns :ok

# Essential for dynamic map keys
key = :user_id
%{^key => value} = data
```

## is_non_struct_map/1 Guard (Elixir 1.17+)

Structs ARE maps, so `is_map/1` matches both:

```elixir
# DO: Distinguish plain maps from structs
def process(data) when is_non_struct_map(data), do: handle_map(data)
def process(%User{} = user), do: handle_user(user)

# DON'T: This matches structs too!
def process(%{} = data), do: handle_data(data)  # Matches User struct!
```

## Custom Guards

```elixir
defguard is_positive_integer(n) when is_integer(n) and n > 0

def process(n) when is_positive_integer(n), do: n * 2
```

## Binary Pattern Matching

```elixir
# UTF-8 prefix matching
"hello " <> rest = "hello world"  # rest = "world"

# Protocol parsing
<<header::8, length::32-big, payload::binary-size(length), rest::binary>> = data

# ANTI-PATTERN: Small sub-binary keeps large parent alive
<<small::binary-size(100), _::binary>> = one_gb_binary
# DO: Copy if keeping only the small part
small = :binary.copy(small)
```

## Guards: Allowed Operations

Guards must be pure, deterministic:

- Type checks: `is_atom/1`, `is_binary/1`, `is_integer/1`, `is_list/1`, `is_map/1`
- Comparisons: `==`, `!=`, `<`, `>`, `<=`, `>=`
- Arithmetic: `+`, `-`, `*`, `/`, `abs/1`, `div/2`, `rem/2`
- Value access: `hd/1`, `tl/1`, `elem/2`, `tuple_size/1`, `map_size/1`, `length/1`

**CRITICAL**: Guards use `and`/`or`/`not`, never short-circuit operators (they require boolean operands)

```elixir
# CORRECT
def process(n) when is_integer(n) and n > 0, do: n * 2

# WRONG - compile error
def process(n) when is_integer(n) && n > 0, do: n * 2
```

---

# With Statement and Pipe Operator Guide

## Why These Are Idiomatic

Both `with` and `|>` are core Elixir idioms that experienced developers expect. Avoiding them leads to less readable, non-idiomatic code.

## Pipe Operator `|>`

### When to Use Pipes

```elixir
# ✅ Data transformation chains
params
|> Map.get("user")
|> normalize_email()
|> String.downcase()
|> String.trim()

# ✅ Query building
User
|> where(active: true)
|> where([u], u.role in ^roles)
|> order_by(desc: :inserted_at)
|> limit(10)
|> Repo.all()

# ✅ Changeset chains
%User{}
|> User.changeset(params)
|> put_change(:status, :pending)
|> validate_required([:email])
|> Repo.insert()

# ✅ Stream processing
1..1000
|> Stream.map(&expensive_operation/1)
|> Stream.filter(&valid?/1)
|> Enum.take(10)
```

### When NOT to Use Pipes

```elixir
# ❌ Single function call - no pipe needed
name |> String.upcase()
# ✅ Just call the function
String.upcase(name)

# ❌ When data isn't the first argument
Enum.map(list, &String.upcase/1) |> Enum.join(", ")
# ✅ Use variable or reorder
list
|> Enum.map(&String.upcase/1)
|> Enum.join(", ")

# ❌ Complex branching mid-pipe
data
|> transform()
|> (fn x -> if condition, do: a(x), else: b(x) end).()  # Ugly!
# ✅ Use case or separate function
data
|> transform()
|> handle_condition(condition)

defp handle_condition(x, true), do: a(x)
defp handle_condition(x, false), do: b(x)
```

### Pipe Style Rules

```elixir
# Start with data, not a function call
# ❌ Wrong
get_user(id)
|> process()

# ✅ Right
id
|> get_user()
|> process()

# Or just use variables for clarity
user = get_user(id)
process(user)
```

## With Statement

### When to Use With

```elixir
# ✅ Multiple dependent operations that can fail
def create_order(params) do
  with {:ok, user} <- get_user(params.user_id),
       {:ok, product} <- get_product(params.product_id),
       :ok <- check_inventory(product),
       {:ok, order} <- Orders.create(user, product, params) do
    {:ok, order}
  end
end

# ✅ Authorization chains
def update_post(user, post_id, params) do
  with {:ok, post} <- get_post(post_id),
       :ok <- authorize(user, :update, post),
       {:ok, updated} <- Posts.update(post, params) do
    {:ok, updated}
  end
end

# ✅ Validations that depend on each other
def process_upload(params) do
  with {:ok, file} <- validate_file_exists(params),
       {:ok, metadata} <- extract_metadata(file),
       :ok <- validate_file_type(metadata),
       {:ok, processed} <- process_file(file, metadata) do
    {:ok, processed}
  end
end
```

### When NOT to Use With

```elixir
# ❌ Single operation - use case instead
with {:ok, user} <- get_user(id) do
  {:ok, user}
end

# ✅ Just use case
case get_user(id) do
  {:ok, user} -> {:ok, user}
  {:error, _} = error -> error
end

# ❌ No failure handling needed - use pipes
with data <- fetch_data(),
     processed <- process(data),
     formatted <- format(processed) do
  formatted
end

# ✅ Use pipes
fetch_data()
|> process()
|> format()
```

### With Patterns

```elixir
# Pattern match in with clauses
with %User{active: true} = user <- get_user(id),
     %Subscription{status: :active} <- get_subscription(user) do
  {:ok, user}
else
  %User{active: false} -> {:error, :user_inactive}
  %Subscription{} -> {:error, :subscription_inactive}
  nil -> {:error, :not_found}
end

# Bare expressions (always match)
with {:ok, user} <- get_user(id),
     # This always succeeds, just assigns
     email = user.email,
     {:ok, _} <- send_notification(email) do
  :ok
end
```

### Handling Else Clauses

**Official anti-pattern**: Complex `else` in `with` — keep else to 1-2 clauses max. Normalize errors in helpers instead.

```elixir
# ✅ Simple: let non-matches pass through
def create_user(params) do
  with {:ok, validated} <- validate(params),
       {:ok, user} <- Repo.insert(validated) do
    {:ok, user}
  end
  # {:error, changeset} passes through unchanged
end

# ✅ When you need to transform errors
def create_user(params) do
  with {:ok, validated} <- validate(params),
       {:ok, user} <- Repo.insert(validated) do
    {:ok, user}
  else
    {:error, %Ecto.Changeset{} = changeset} ->
      {:error, :validation_failed, changeset}
    {:error, reason} ->
      {:error, :creation_failed, reason}
  end
end

# ❌ Avoid complex else clauses - normalize in helpers
# Instead of many else branches, make helpers return consistent errors
defp validate(params) do
  case Validator.validate(params) do
    :ok -> {:ok, params}
    {:error, reasons} -> {:error, {:validation, reasons}}
  end
end
```

## Real-World Examples from Production Code

### Context Function with Authorization

```elixir
def update_deal(broker, deal_id, params) do
  with {:ok, deal} <- get_deal(deal_id),
       :ok <- Bodyguard.permit(Deal, :update_deal, broker, deal),
       {:ok, updated} <- do_update_deal(deal, params) do
    broadcast_update(updated)
    {:ok, updated}
  end
end
```

### Query Building

```elixir
def list_articles(profile_id, opts \\ []) do
  Article
  |> where(profile_id: ^profile_id)
  |> filter_by_search(opts[:search])
  |> filter_by_status(opts[:status])
  |> filter_by_rating(opts[:rating])
  |> apply_sort(opts[:sort_by], opts[:sort_order])
  |> maybe_limit(opts[:limit])
  |> Repo.all()
end
```

### Changeset Operations

```elixir
def confirm_guest(guest, params) do
  guest
  |> Guest.confirm_changeset(params)
  |> maybe_update_attendees(params)
  |> Repo.update()
end
```

### Multi-Step Billing Check

```elixir
def check_feature_access(user, feature) do
  with true <- billing_enforced?(),
       {:ok, subscription} <- get_active_subscription(user),
       true <- feature_included?(subscription, feature) do
    :ok
  else
    false -> {:error, :feature_not_available}
    {:error, :no_subscription} -> {:error, :subscription_required}
  end
end
```


# Error Handling Reference

## Decision Tree

```
Is failure expected in normal operation?
├─ Yes → {:ok, _}/{:error, _} tuples
│   ├─ Chaining operations? → with
│   └─ Need both variants? → Provide foo/foo!
└─ No (unexpected/bug) → raise exception
    └─ Supervision handles recovery
```

## When to Use Each

| Use Exceptions | Use Error Tuples |
|----------------|------------------|
| Programming bugs | Expected failures |
| Truly unexpected errors | User input validation |
| Can't recover gracefully | Caller should handle |
| "Let it crash" scenarios | Control flow decisions |

## Tagged Tuple Pattern

```elixir
# Return error tuples for expected failures
def divide(a, b) when b != 0, do: {:ok, a / b}
def divide(_, 0), do: {:error, :division_by_zero}

# Bang variant raises for callers who want to crash
def divide!(a, b) do
  case divide(a, b) do
    {:ok, result} -> result
    {:error, reason} -> raise ArgumentError, "Cannot divide: #{reason}"
  end
end
```

## With for Happy Path

```elixir
# PREFER: with for multi-step operations
def create_order(params) do
  with {:ok, user} <- get_user(params.user_id),
       {:ok, product} <- get_product(params.product_id),
       {:ok, order} <- Orders.create(user, product) do
    {:ok, order}
  end
end

# AVOID: with for single operation
with {:ok, user} <- get_user(id), do: user  # Just use case!

# AVOID: Complex else clauses - normalize errors in helpers
with {:ok, a} <- normalize_step1(),
     {:ok, b} <- normalize_step2(a) do
  {:ok, b}
end
# Non-matching tuples pass through unchanged
```

## Assertive Map Access

```elixir
# DON'T: Silent nil for missing required keys
{point[:x], point[:y]}  # Returns {nil, nil} if keys missing!

# DO: Use .key for required keys (raises KeyError if missing)
{point.x, point.y}

# DO: Pattern match
def plot(%{x: x, y: y}), do: {x, y}  # Match fails if keys missing
```

## Rescue Only for External Code

```elixir
# DO: Rescue external library exceptions
def safe_parse(json) do
  {:ok, Jason.decode!(json)}
rescue
  e in Jason.DecodeError -> {:error, e.message}
end

# DON'T: Rescue for control flow or catch all
try do
  risky_operation()
rescue
  _ -> :error  # Never do this - masks programming errors
end
```

## Control Flow Decision Tree

```
Need to match against patterns?
├─ Yes → case
│   └─ Multiple dependent operations? → with
└─ No (boolean conditions)
    ├─ Single condition? → if
    └─ Multiple conditions? → cond
```

| Construct | Use When |
|-----------|----------|
| Function heads | First choice - most idiomatic |
| `case` | Pattern matching single value |
| `cond` | Multiple boolean conditions |
| `with` | Chaining operations returning tagged tuples |
| `if` | Single boolean check |

---

# Anti-Patterns Reference

## Memory & Performance

```elixir
# WRONG: length/1 for empty check (O(n))
length(list) == 0

# RIGHT: Pattern match or Enum.empty?
list == []
Enum.empty?(list)

# WRONG: ++ to append (O(n))
list ++ [item]

# RIGHT: Prepend and reverse, or use different structure
[item | list] |> Enum.reverse()

# WRONG: Dynamic atom creation (memory leak - atoms aren't GC'd)
String.to_atom(user_input)

# RIGHT: Explicit mapping or existing atoms
defp status_atom("ok"), do: :ok
defp status_atom("error"), do: :error
# Or: String.to_existing_atom(input)

# WRONG: Sending unnecessary data (copies entire vars between processes)
spawn(fn -> log_ip(conn.remote_ip) end)  # Copies entire conn!
GenServer.cast(pid, {:process, large_struct.id})  # Copies entire struct!

# RIGHT: Extract minimal data before spawning or sending
ip = conn.remote_ip
spawn(fn -> log_ip(ip) end)
id = large_struct.id
GenServer.cast(pid, {:process, id})
```

## Message Handling

```elixir
# WRONG: Selective receive without reference (O(n) mailbox scan)
receive do
  {:response, data} -> data  # Scans entire mailbox
end

# RIGHT: Reference-based (compiler optimizes)
ref = make_ref()
send(server, {self(), ref, :request})
receive do
  {^ref, response} -> response  # Compiler uses receive marker
end
```

## Code Organization

```elixir
# WRONG: String keys internally
%{"name" => value}

# RIGHT: Atom keys internally
%{name: value}

# WRONG: Macro when function works
defmacro sum(a, b), do: quote do: unquote(a) + unquote(b)

# RIGHT: Just use a function
def sum(a, b), do: a + b
```


## Domain States

Prefer a single atom or enum to multiple mutually exclusive booleans.

## Stream vs Enum

```elixir
# Stream processes lazily—only computes what's needed
1..1_000_000
|> Stream.map(&(&1 * 3))
|> Stream.filter(&(rem(&1, 2) != 0))
|> Enum.take(5)  # Only processes ~5 elements

# Enum processes eagerly—entire collection each step
1..1_000_000
|> Enum.map(&(&1 * 3))      # Creates 1M list
|> Enum.filter(&(rem(&1, 2) != 0))  # Creates another list
|> Enum.take(5)
```

**Use Enum** for small/medium collections, immediate results.
**Use Stream** for large collections, multiple transformations, memory constraints.



## Tail Recursion

For tail call optimization, recursive call must be the **last operation**:

```elixir
# Tail recursive (optimized - constant stack)
def sum(list), do: do_sum(list, 0)
defp do_sum([], acc), do: acc
defp do_sum([head | tail], acc), do: do_sum(tail, head + acc)

# Not tail recursive (builds stack - O(n) memory)
def factorial(0), do: 1
def factorial(n), do: n * factorial(n - 1)  # Multiplication after recursion
```

**Rule of thumb**: Use Enum for 95% of cases—cleaner and well-tested.

---

# Elixir 1.20 Type System Reference

> **Blog**: <https://elixir-lang.org/blog/2026/06/03/elixir-v1-20-0-released/>
> **Changelog**: <https://elixir.hexdocs.pm/1.20.0/changelog.html#type-system-improvements>
> **HexDocs**: use `hexdocs-fetcher` for the latest API docs.

## TL;DR

Elixir 1.20 (released 2026-06-03) completed its **first type-system
milestone**: the compiler now infers types and gradually type-checks **every**
program **without any annotations**. It reports **dead/redundant code** and
**verified bugs** — typing violations guaranteed to fail at runtime. Low false
positives by design.

**Requires OTP 27+.** No new struct/typespec syntax — that is a *future*
milestone. There is **nothing new to write**; this release is about
*interpreting new compiler diagnostics*.

## The one thing that changes day-to-day

Type violations are emitted as **`mix compile` warnings** — built into the
compiler. **Not** Dialyzer, **not** a separate tool, **no PLT**.

> On Elixir 1.20+, `mix compile --warnings-as-errors` **now fails the build on
> type violations.** This is what `reference/verify.md`, the work reference checkpoints, and
> the "fix CI" pattern run everywhere — so a verified bug becomes a hard
> failure, not a silent warning.

When a `--warnings-as-errors` build that previously passed starts failing after
a toolchain bump to 1.20, **suspect a newly-detected type violation before
assuming the code regressed** — the code didn't change, the checker got smarter.

## How to read & fix a type violation

1. **Read the message literally** — it states the *accepted* vs *supplied*
   type. The fix is to make them overlap, not to silence the warning.
2. **Check the narrowing chain** — the warning usually points at where the
   variable was *refined* (a guard, a prior clause, a field access), not just
   where it blew up.
3. **It is almost always a real bug.** False positives are rare by design
   (disjoint-only). Prefer fixing the code over restructuring to dodge the
   checker.
4. **Genuinely dynamic boundary?** If a value really is runtime-typed
   (external input), the disjoint-only rule already tolerates it — only a
   provably-impossible call warns.


---

# BEAM Troubleshooting Playbook

Production debugging for Phoenix/BEAM applications.

## Quick Diagnosis

| Symptom | Likely Cause | Section |
|---------|--------------|---------|
| High memory, growing | Process leak, ETS bloat | Memory Issues |
| Slow responses | N+1, GenServer bottleneck | Performance |
| Random crashes | Unhandled errors, supervisor | Crashes |
| Timeouts | DB pool, GenServer call | Timeouts |
| Node unresponsive | Scheduler block, long GC | BEAM Issues |

## Memory Issues

### Without Tidewave

```bash
# Attach to running node
iex --sname debug --remsh myapp@hostname

# In IEx
:observer.start()
```

### Common Causes

1. **LiveView socket assigns** - Use `temporary_assigns` or streams
2. **ETS table growth** - Check for missing cleanup
3. **Process mailbox** - GenServer not keeping up
4. **Binary memory** - Large binaries not GC'd (use `:binary.copy/1`)

## Performance Issues

### N+1 Query Detection

```elixir
# config/dev.exs - log slow queries
config :my_app, MyApp.Repo,
  log: :debug,
  stacktrace: true
```

### Slow Ecto Queries

```sql
-- With Tidewave
mcp__tidewave__execute_sql_query """
SELECT query, calls, mean_time, total_time
FROM pg_stat_statements
ORDER BY mean_time DESC
LIMIT 10
"""

-- Missing indexes
mcp__tidewave__execute_sql_query """
SELECT relname, seq_scan, idx_scan
FROM pg_stat_user_tables
WHERE seq_scan > idx_scan
ORDER BY seq_scan DESC
"""
```

## Crashes

### Common Crash Patterns

| Error | Cause | Fix |
|-------|-------|-----|
| `noproc` | Process died/not started | Check supervisor, handle `{:error, _}` |
| `timeout` | GenServer.call timeout | Increase timeout or use cast |
| `badmatch` | Pattern match failed | Add catch-all clause |
| `function_clause` | No matching function | Check guards, add fallback |
| `badarg` | Wrong argument type | Validate input |

## Timeouts

### DB Pool Exhaustion

**Symptoms:** Random timeouts, "connection not available"

**Check:**

```elixir
# Current pool size
Application.get_env(:my_app, MyApp.Repo)[:pool_size]
```

**Solutions:**

- Increase `pool_size`
- Add `queue_target` and `queue_interval`
- Find long-running queries
- Use `Repo.checkout/1` properly for transactions

### GenServer Call Timeout

```elixir
# Default is 5000ms
GenServer.call(pid, :request, 10_000)  # Increase if needed

# Or use cast + handle_info for async
GenServer.cast(pid, {:request, self()})
```

## BEAM Issues

### Long GC Pauses

```elixir
# Enable GC logging
:erlang.system_flag(:long_gc, 50)  # Log GC > 50ms
```

