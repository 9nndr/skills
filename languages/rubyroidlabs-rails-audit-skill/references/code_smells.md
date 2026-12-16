# Code Smell Detection Patterns

Reference for identifying common code smells during a Rails application audit. Each smell includes detection criteria, severity, and recommended solutions.

---

## Long Method

**Detection:**
- Method body exceeds 10 lines
- More than one level of nesting (conditionals, loops)
- Method does more than one thing (check method name — does it use "and"/"or"?)

**Severity:** Medium

**Solution:**
- Extract logical chunks into private methods with descriptive names
- Use composed method pattern: each method operates at a single level of abstraction
- Consider extracting to a separate class if the method operates on different data

---

## Large Class

**Detection:**
- Class exceeds 200 lines
- More than 15 public methods
- Cannot describe the class's responsibility in one sentence
- Class has multiple private methods (>7) serving different concerns

**Severity:** High

**Solution:**
- Extract related behavior into separate classes using composition
- Apply Single Responsibility Principle: each class should have one reason to change
- Split by domain concept — what distinct ideas does this class represent?

**Audit check:** Read model files and flag any exceeding thresholds. In Rails, pay special attention to `User`, `Order`, and other central domain models.

---

## Feature Envy

**Detection:**
- A method references another object's data more than its own
- Repeated external method calls on the same collaborator (e.g., `order.user.name`, `order.user.email`)
- Law of Demeter violations: method chains of 3+ objects

**Severity:** Medium

**Solution:**
- Move the method to the class it's most interested in
- Use `delegate` in Rails to shorten chains
- Extract a new method on the collaborator that answers the question directly

**Audit check:** Grep for patterns like `@\w+\.\w+\.\w+` in views and controllers (multiple dots on an instance variable).

---

## Case Statement / Type Code

**Detection:**
- `case`/`when` statements that switch on a type field (e.g., `case status`)
- Multiple `if`/`elsif` checking the same attribute
- Conditional logic that should be polymorphic

**Severity:** Medium

**Solution:**
- Replace conditional with polymorphism (strategy pattern)
- Use inheritance or composition with a type-specific collaborator
- In Rails, consider Single Table Inheritance (STI) or delegated types if appropriate

---

## Shotgun Surgery

**Detection:**
- Making one change requires editing multiple files across the codebase
- A single concept is spread across controllers, models, views, and helpers

**Severity:** Medium

**Solution:**
- Consolidate related behavior into a single class or module
- Apply DRY principle — each piece of knowledge should have one authoritative location
- Consider extracting a domain object that encapsulates the concept end-to-end

---

## Divergent Change

**Detection:**
- A single class changes for multiple unrelated reasons
- Different types of changes require modifying the same file

**Severity:** Medium

**Solution:**
- Split the class so each new class handles one type of change
- Separate concerns that vary independently
- Apply Single Responsibility Principle

---

## Long Parameter List

**Detection:**
- Method accepts more than 3 parameters
- Multiple parameters of the same type passed together
- Parameter list that changes frequently

**Severity:** Low

**Solution:**
- Introduce a parameter object (value object or form object) that groups related data
- Use keyword arguments for clarity (Ruby 2.0+)
- Consider whether the method might be doing too much

---

## Duplicated Code

**Detection:**
- Identical or near-identical blocks of code in multiple locations
- Same logic with different variable names
- Parallel class hierarchies with matching method signatures

**Severity:** High

**Solution:**
- Extract shared code into a module, parent class, or composed object
- Create a shared method with parameters for the variations
- Prefer composition over inheritance for shared behavior
- Use RubyCritic's Flay output or manual review to find duplicates

**Audit check:** RubyCritic includes Flay duplication detection. Review files with >1 mass duplication reported.

---

## Mixin Abuse

**Detection:**
- Module that doesn't reference `self` or host object state
- Module that's really just a namespace for utility functions
- Business logic living in concerns that should be composed objects

**Severity:** Low

**Solution:**
- If the module doesn't use host state, extract to a plain class
- Use composition (`include`) for shared interface, delegation for shared implementation
- Keep Rails concerns focused and cohesive — one concern per responsibility

---

## Callback Complexity

**Detection:**
- ActiveRecord callbacks that contain business logic (not just data transformation)
- Chains of callbacks that create hidden side effects
- `after_create`/`after_save` that trigger external services, send emails, or update other models

**Severity:** High

**Solution:**
- Move business logic out of callbacks into explicit service/command objects
- Use form objects or domain objects that orchestrate the full workflow
- Callbacks should only handle data integrity concerns (e.g., generating slugs, setting defaults)

**Audit check:** Grep for `after_create`, `after_save`, `before_save`, `around_save` and review each callback body.

---

## Comments as Deodorant

**Detection:**
- Comments that explain *what* code does (not *why* it does it)
- Long explanatory comments on methods with unclear names
- Commented-out code blocks

**Severity:** Low

**Solution:**
- Refactor code so it's self-documenting (clear method/variable names)
- Replace "what" comments with well-named extracted methods
- Remove commented-out code (git history preserves it if needed)
- Keep only "why" comments that explain business context or non-obvious decisions

---

## God Class

**Detection:**
- A class that knows too much about the entire system
- Appears as a central dependency for most features
- Usually named after the core domain concept (`User`, `Account`, `Order`)
- Has methods touching many unrelated subsystems

**Severity:** High

**Solution:**
- Break into focused domain objects by area of responsibility
- Apply the Interface Segregation Principle — clients shouldn't depend on methods they don't use
- Gradually extract: start with the most independent behavior and work inward

---

## Dead Code

**Detection:**
- Code paths that are never reached (no links, routes, or callers)
- Methods or classes that are defined but never called
- Unused gems, rake tasks, or initializers
- Commented-out code blocks left in place

**Severity:** Low

**Solution:**
- Remove confirmed-dead code (git history preserves it)
- Use tools like [coverband](https://github.com/danmayer/coverband) to verify unused code in production
- Run `rake stats` and investigate directories with low usage

**Audit check:** Look for controllers without routes, services without callers, unused partials.

---

## HTML in Ruby Code

**Detection:**
- HTML strings concatenated or built in `.rb` files
- `html_safe` or `raw` calls in models or services
- String interpolation building HTML tags

**Severity:** Medium

**Solution:**
- Move HTML generation to views, partials, or helpers
- Use tag helpers (`content_tag`, `tag.div`) instead of raw strings when in Ruby
- Consider ViewComponent or Phlex for reusable UI components

**Audit check:** Grep for `<div`, `</`, `<a `, `<span` in `app/models/`, `app/services/`, `app/controllers/`.

---

## Priority Order for Addressing Smells

1. **Critical/High first:** God Class, Large Class, Callback Complexity, Duplicated Code — these have the biggest impact on maintenance
2. **Medium next:** Long Method, Feature Envy, Case Statement, Shotgun Surgery, Divergent Change, HTML in Ruby
3. **Low last:** Long Parameter List, Mixin Abuse, Comments, Dead Code — these are quality-of-life improvements
