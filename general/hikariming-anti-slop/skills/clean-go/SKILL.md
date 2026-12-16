---
name: clean-go
description: Use when writing, editing, or reviewing Go - idiomatic error handling, consumer-side interfaces, naming, and concurrency, plus the slop patterns common in generated Go such as interface{} and any, premature interfaces, log-and-return, else after return, getters, and util packages
---

# Clean Go

Read `anti-slop:writing-clean-code` first. This skill adds what is specific to Go. Where the two differ, Go convention wins: `gofmt`, `go vet`, and the repository's linter configuration are not negotiable.

## Errors

- Check every error. No `_ =` to discard one, and no ignored second return value.
- Add context when returning an error upward, and wrap with `%w`: `fmt.Errorf("read config %s: %w", configPath, err)`.
- Context says what this function was doing, in lowercase, with no trailing punctuation. Skip "failed to" and "error while": a chain of them reads as `failed to x: failed to y: failed to z`.
- Either return the error or log it. Not both.
- Compare with `errors.Is` and `errors.As`, never by matching the message string.
- `panic` is for a broken invariant in the program itself. Library code returns errors.
- Do not return a nil value with a nil error to mean "not found". Return a sentinel error or a second `bool`.

## Control flow

- Handle the error and return. The successful path stays at the left margin.
- No `else` after a branch that returns.
- No nesting where a guard clause and early return would do.

## Interfaces and types

- Do not define an interface next to its only implementation. The package that consumes a behaviour defines the interface it needs, when it needs one.
- Functions accept interfaces and return concrete types.
- Interfaces are small. One or two methods is normal.
- No `any` or `interface{}` in a signature unless the function really works for every type. No `map[string]any` standing in for a struct.
- Add a type parameter when two concrete types need the same code today. Not before.
- Make the zero value usable. No `NewThing()` that only returns `&Thing{}`.
- No getters and setters for fields that could be exported. A getter that exists is named `Owner`, not `GetOwner`.
- Give durations the type `time.Duration`, not `int` seconds.

## Naming

- Go's short conventional names stay short: `ctx`, `err`, `i`, `ok`, a one or two letter receiver, `r` and `w` in an HTTP handler. Everything else is a full word, and the further a name lives from its declaration, the more it must say.
- `MixedCaps`, never underscores. Initialisms keep one case: `userID`, `HTTPClient`, `parseURL`.
- No stutter. `order.Service`, not `order.OrderService`.
- Package names are short, lowercase, singular, and say what the package provides. No `util`, `common`, `helpers`, `base`, or `models`.
- No `I` prefix and no `Impl` suffix. A one-method interface is named after the method: `Reader`, `Validator`.

## Concurrency

- Do not add a goroutine, channel, or mutex to code that is correct when sequential.
- Before starting a goroutine, know how it stops and who waits for it. `errgroup` covers most cases.
- `context.Context` is the first parameter of anything that blocks or does I/O. It is passed down, not stored in a struct.
- Never synchronize with `time.Sleep`.
- The sender closes a channel. A `sync.Mutex` sits directly above the fields it guards.

## Standard library first

Check before writing a helper: `slices`, `maps`, `strings`, `errors.Join`, `log/slog`, `cmp`, the `min` and `max` builtins, `sync.OnceValue`, `context.WithTimeout`, `net/http` routing with method patterns. Which of these exist depends on the Go version in `go.mod`.

## Comments

- A doc comment on an exported name is a full sentence that starts with the name.
- No comment above each block saying what the block does.

## Example

Slop:

```go
// GetUserData gets the user data
func (s *UserServiceImpl) GetUserData(id string) (interface{}, error) {
	data, err := s.repo.Find(id)
	if err != nil {
		log.Printf("failed to get user: %v", err)
		return nil, err
	} else {
		if data != nil {
			return data, nil
		}
	}
	return nil, nil
}
```

Clean:

```go
// User returns the user with the given ID, or ErrUserNotFound.
func (s *Store) User(ctx context.Context, userID string) (User, error) {
	user, err := s.db.FindUser(ctx, userID)
	if err != nil {
		return User{}, fmt.Errorf("find user %s: %w", userID, err)
	}
	return user, nil
}
```

The return type is concrete, the error is wrapped once instead of logged and returned, the context is passed through, and a missing user is an error the caller can test for instead of two nils.

## Tests

- Table-driven tests with `t.Run` subtests when cases share a shape. One plain test when there is one case.
- The standard `testing` package, plus whatever assertion library the repository already uses. Do not introduce one.
- Test helpers call `t.Helper()`. Cleanup goes through `t.Cleanup`. Temporary files go in `t.TempDir()`.
- Define a fake in the test file against the small interface the consumer declares. No generated mock for a two-method interface.
