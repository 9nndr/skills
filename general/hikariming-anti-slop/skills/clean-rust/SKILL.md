---
name: clean-rust
description: Use when writing, editing, or reviewing Rust - ownership, error types, enums and matching, and the slop patterns common in generated Rust such as unwrap in library code, clone to quiet the borrow checker, Arc<Mutex> by default, traits with one implementation, catch-all match arms, and allow attributes that hide warnings
---

# Clean Rust

Read `anti-slop:writing-clean-code` first. This skill adds what is specific to Rust. `cargo fmt` and `cargo clippy` with the repository's configuration pass without new `allow` attributes.

## Errors

- Fallible functions return `Result` and propagate with `?`.
- No `unwrap()` or `expect()` on a path that can fail at runtime. `expect("reason")` is for an invariant the code itself guarantees, and the message states that invariant.
- A library exposes a concrete error enum that callers can match on. An application may use an opaque error with context. Use the error crates the repository already has.
- Add context where the error crosses a layer, so the final message says which file or which request.
- No `Box<dyn Error>` in a public library signature.
- Do not turn an `Err` into a default with `unwrap_or_default()` or `.ok()` unless a missing value is a normal case and the code says why.
- `panic!`, `unreachable!`, and indexing that can go out of bounds are for bugs, not for input.

## Ownership

- Parameters borrow: `&str` not `&String`, `&[T]` not `&Vec<T>`, `&Path` not `&PathBuf`. Take ownership only when the function keeps the value.
- A `.clone()` added to get past the borrow checker is a design question, not a fix. Restructure the borrow first. Clone on purpose, where a second owner is needed.
- No `Arc<Mutex<T>>` by reflex. Start with a single owner, then `&mut`, then message passing, and share state only when the design requires it.
- No `Rc<RefCell<T>>` to imitate a garbage-collected object graph.
- Write lifetimes only when elision fails.

## Types

- A state with alternatives is an `enum` whose variants carry their own data. Not a struct with `Option` fields and a `kind` string.
- Match your own enums exhaustively. A `_ =>` arm silences the compiler when a variant is added.
- A newtype is worth it when two values of the same primitive type could be swapped: `struct UserId(u64)`.
- Use `std::time::Duration`, `PathBuf`, and `NonZeroU32` instead of bare integers and strings that need a comment.
- No `bool` parameters whose meaning is invisible at the call site. Use an enum.
- Derive `Debug`, `Clone`, `PartialEq`, and the rest. Do not hand-write what `derive` produces.

## Abstraction

- No trait with a single implementation. Write the struct and its methods. Add the trait when a second implementor or a real test seam exists.
- No generic parameter where one concrete type is used.
- `impl Trait` in argument position before a named type parameter, when the name is not needed.
- A `dyn Trait` or a generic is a choice between runtime and compile-time dispatch. Make it deliberately.
- Builders are for types with many optional fields. A struct literal or a `new` with three arguments needs none.
- No macro where a function works.

## Structure

- Items are private by default. `pub(crate)` before `pub`.
- No `mod utils` or `mod helpers`. Name the module for what it holds.
- Iterator chains when they read as a pipeline. A `for` loop when the body has side effects or early exits. No indexing loops over `0..len` where an iterator works.
- No collecting into a `Vec` only to iterate it again.

## Unsafe and attributes

- `unsafe` needs a `// SAFETY:` comment stating why the invariants hold. If you cannot write the comment, do not write the block.
- `#[allow(...)]` needs a reason. `#[allow(dead_code)]` on new code means delete the code.
- No `todo!()` or `unimplemented!()` left in a finished change.

## Async

- Do not make a function `async` unless it awaits.
- No blocking call (`std::fs`, `std::thread::sleep`, a long computation) inside an async task. Use the runtime's async API or its blocking pool.
- Do not hold a lock guard across an `.await`.
- Every spawned task has an owner that joins it or cancels it.

## Comments

- `///` doc comments on public items say what the types do not: errors returned, panics, units.
- No comment restating the line below it.

## Example

Slop:

```rust
// Parse the port from a string
pub fn parse_port(s: String) -> u16 {
    let s2 = s.clone();
    match s2.parse::<u16>() {
        Ok(p) => p,
        Err(_) => 8080,
    }
}
```

Clean:

```rust
pub fn parse_port(port_text: &str) -> Result<u16, ParseIntError> {
    port_text.parse()
}
```

Then notice the function is one standard library call and delete it: the caller writes `port_text.parse::<u16>()?`. The owned `String`, the clone, and the silent fallback to 8080 for a typo were all slop, and so in the end was the function.

## Tests

- Unit tests live in a `#[cfg(test)] mod tests` beside the code. Integration tests go in `tests/`.
- A test that expects an error matches the variant, not the message text.
- `unwrap()` is fine in tests.
