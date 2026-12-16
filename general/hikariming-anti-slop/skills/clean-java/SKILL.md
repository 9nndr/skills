---
name: clean-java
description: Use when writing, editing, or reviewing Java - modern idioms (records, sealed types, pattern matching) and the slop patterns common in generated Java, such as Impl classes behind single-use interfaces, Manager and Helper names, Map<String, Object> records, null returns, and catch Exception with printStackTrace
---

# Clean Java

Read `anti-slop:writing-clean-code` first. This skill adds what is specific to Java. Use the language features of the Java version the build targets, and follow the repository's formatter and static analysis configuration.

## Use the language you have

- A value object is a `record`. No hand-written class with getters, `equals`, `hashCode`, and `toString`.
- A closed set of alternatives is a `sealed interface` with records, handled by a `switch` with pattern matching and no `default` branch, so the compiler reports a missing case.
- A closed set of constants is an `enum`, not `public static final String`.
- `var` when the right-hand side shows the type. Spell the type when it does not.
- `List.of`, `Map.of`, and `Stream.toList()` for immutable collections. Text blocks for multi-line strings.
- A stream when it reads as a pipeline. A loop when the body has side effects or needs three nested lambdas.

## Layers and patterns

Generated Java reaches for enterprise patterns by reflex. Each one needs a reason that exists today.

- No `FooService` interface with a single `FooServiceImpl`. Write the class. Extract the interface when a second implementation arrives.
- No builder for a type with a handful of fields. A record constructor is enough.
- No factory whose only method calls a constructor.
- No abstract base class with one subclass.
- No `Manager`, `Helper`, `Util`, `Processor`, or `Handler` in a class name when the class has a real job that can be named.
- No class of static methods wrapping what `Objects`, `Files`, `Collections`, or `String` already do.
- No getters and setters generated for every field. Fields are `final`, set in the constructor, and exposed only where a caller needs them.
- Lombok only if the repository already uses it.

## Null

- A method that returns a collection returns an empty one, never `null`.
- `Optional` is a return type for "may be absent". It is not a field type or a parameter type, and it is not created to be unwrapped on the next line.
- Check for `null` where untrusted values enter. Do not re-check inside code whose callers you control.
- No `if (x != null)` around a value that a constructor or the type already guarantees.

## Exceptions

- No `catch (Exception e)` and no `catch (Throwable t)`. Catch the type the call throws.
- Never `e.printStackTrace()`, and never a catch block that returns `null`, `false`, or an empty collection.
- Do not log an exception and rethrow it. The layer that handles it logs it once.
- When wrapping, pass the cause: `throw new ReportExportException(reportId, exception)`.
- No `throws Exception` on a signature.
- Resources are opened in try-with-resources.
- Programming errors are unchecked exceptions. Checked exceptions are for failures the caller is expected to recover from.

## Types

- No raw types. `List<Order>`, not `List`.
- No `Object` parameters and no `Map<String, Object>` passed around as a record. Write the record.
- No `@SuppressWarnings` without a comment giving the reason.
- A wrapper type for an identifier (`record OrderId(String value)`) is worth it when two identifiers of the same primitive type could be swapped at a call site.

## Naming

- Units in the name, or better, in the type: `Duration requestTimeout` instead of `long timeout`.
- No `I` prefix on interfaces and no `Impl` suffix on classes.
- Methods are verbs that say what comes back: `findOrder` returns an `Optional`, `requireOrder` throws when it is missing.

## Dependency injection and logging

- Constructor injection into `final` fields. No field injection.
- One logger per class, through the logging facade the repository uses.
- Parameterized messages: `log.info("Exported {} orders to {}", orderCount, exportPath)`. No string concatenation in log calls and no `System.out.println`.

## Comments

- No Javadoc that restates the signature, and no `// Constructor`, `// Getters and setters`, or `// Private fields` labels.
- Javadoc on public API says what the types cannot: units, thread safety, which exception means what.

## Example

Slop:

```java
public class OrderManagerImpl implements IOrderManager {
    /**
     * Gets the order info.
     * @param id the id
     * @return the order info
     */
    public Map<String, Object> getOrderInfo(String id) {
        try {
            Map<String, Object> data = repository.find(id);
            if (data != null) {
                return data;
            }
            return null;
        } catch (Exception e) {
            e.printStackTrace();
            return null;
        }
    }
}
```

Clean:

```java
public record Order(OrderId id, CustomerId customerId, Instant placedAt) {}

public Order requireOrder(OrderId orderId) {
    return orderRepository.findById(orderId)
            .orElseThrow(() -> new OrderNotFoundException(orderId));
}
```

The order has fields a reader can see, a missing order and a database failure are no longer the same `null`, and the interface with one implementation is gone.

## Tests

- Test names state the behaviour: `rejectsOrderWithNoLineItems`, not `testCreateOrder2`.
- Use the assertion library the repository uses. Assert on results, not on a list of `verify` calls that mirrors the implementation.
- Parameterized tests replace copies of one test with different inputs.
