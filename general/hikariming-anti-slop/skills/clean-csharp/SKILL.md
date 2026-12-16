---
name: clean-csharp
description: Use when writing, editing, or reviewing C# and .NET code - nullable reference types, records and pattern matching, async, and the slop patterns common in generated C# such as the null-forgiving operator, .Result and .Wait(), async void, catch Exception, object and dynamic, single-implementation interfaces, regions, and string interpolation in log calls
---

# Clean C#

Read `anti-slop:writing-clean-code` first. This skill adds what is specific to C# and .NET. Use the language version the project targets, and follow the repository's `.editorconfig` and analyzer configuration.

## Nullability

- Nullable reference types stay enabled. Do not add `#nullable disable`.
- No null-forgiving `!` to silence a warning. Fix the annotation or handle the null.
- A reference is `T?` only when absence is a real state.
- `ArgumentNullException.ThrowIfNull(argument)` at public entry points. No null checks on values the type system already guarantees.
- A method that returns a collection returns an empty one, never `null`.
- `?.` and `??` are for values declared nullable. `order?.Customer?.Name ?? ""` on non-nullable types hides a bug.

## Types

- A value object is a `record` or a `readonly record struct`. No hand-written equality.
- A closed set of constants is an `enum`. Alternatives that carry data are a small record hierarchy handled with a `switch` expression.
- Pattern matching (`is`, `switch` expressions, property patterns) replaces chains of type checks and casts.
- No `object` parameters, no `dynamic`, and no `Dictionary<string, object>` passed around as a record.
- `TimeSpan` for durations, `DateTimeOffset` for instants, `Uri` for addresses, not `int` and `string`.
- `required` and `init` properties for objects that must be fully set at creation.
- `var` when the right-hand side shows the type.

## Async

- Async all the way. Never `.Result`, `.Wait()`, or `.GetAwaiter().GetResult()` on a task: they block a thread and can deadlock.
- No `async void` except event handlers. An exception inside one takes down the process.
- Accept a `CancellationToken` in async methods that do I/O and pass it to every call that takes one.
- Async methods end in `Async`.
- No `async` and `await` on a method that only returns another task with no `using` or `try` around it. Return the task.
- No `Task.Run` to make synchronous code look asynchronous on a server.
- Independent operations run with `Task.WhenAll`.

## Exceptions

- No `catch (Exception)` that logs and continues, or returns `null`, `false`, or a default.
- Rethrow with `throw;`. `throw ex;` resets the stack trace.
- Catch the specific exception type. Use an exception filter (`when`) instead of catching and rethrowing by condition.
- Wrap with the original as `innerException`.
- `using` declarations for every `IDisposable` and `await using` for `IAsyncDisposable`.
- Exceptions are for failures. An expected "not found" is a nullable return or a `TryGet` method.

## Layers

- An interface needs a second implementation or a test seam that is used. Do not create `IOrderService` for every `OrderService` by reflex, and follow the repository where its dependency injection setup depends on that pattern.
- No repository wrapper around an ORM that only forwards each call.
- No `Manager`, `Helper`, `Util`, or `Processor` in a type name when the type has a job that can be named.
- No static helper class wrapping what the base class library provides.
- Constructor injection. No service locator calls inside methods.

## Style

- File-scoped namespaces, one type per file, as the repository does.
- No `#region`. A file that needs folding needs splitting.
- Expression-bodied members for one-line members.
- LINQ when it reads as a query. Do not enumerate the same `IEnumerable` twice: materialize it once with `ToList()` when it is reused.
- Interpolated strings for building text.
- Interfaces keep the `I` prefix. That is the platform convention.

## Logging

- `ILogger<T>` with message templates and named placeholders: `logger.LogInformation("Exported {OrderCount} orders", orderCount)`.
- No string interpolation in the log message. It defeats structured logging and formats the string even when the level is off.
- No `Console.WriteLine` outside a console entry point.

## Comments

- XML documentation on public API says what the signature does not. `/// <summary>Gets the order.</summary>` on `GetOrderAsync` is noise.

## Example

Slop:

```csharp
// Gets the order data
public async Task<object> GetOrderData(string id)
{
    try
    {
        var data = _repo.GetAsync(id).Result;
        return data ?? null!;
    }
    catch (Exception ex)
    {
        Console.WriteLine("Error: " + ex.Message);
        return null!;
    }
}
```

Clean:

```csharp
public async Task<Order> GetOrderAsync(OrderId orderId, CancellationToken cancellationToken)
{
    return await orderRepository.FindAsync(orderId, cancellationToken)
        ?? throw new OrderNotFoundException(orderId);
}
```

The return type is concrete, the blocking `.Result` is gone, the caller can cancel, and a missing order is a named exception instead of a `null` smuggled past the compiler with `!`.

## Tests

- Test names state the behaviour: `Rejects_order_with_no_line_items` or the style the repository uses.
- Async tests return `Task` and are awaited.
- Parameterized tests replace copied tests.
