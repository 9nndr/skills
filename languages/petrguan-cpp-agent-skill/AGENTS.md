# Agent Guidelines for C++ Expert Skill

This document provides guidance for AI agents working with this skill to ensure consistency and avoid common pitfalls.

## Core Principles

### 1. Modern C++ Focus
**This is a modern C++ skill (C++17/20).** Do not include:
- C-style patterns (raw arrays, `malloc`/`free`, C casts)
- Pre-C++11 idioms when modern equivalents exist
- Platform-specific APIs (Win32, POSIX) unless bridging is necessary
- Language features unrelated to practical C++ development

### 2. No Build System or Tooling Instructions
**Do not include build system or tooling rules.** Avoid:
- CMake, Bazel, or Makefile configuration
- Compiler flag recommendations
- IDE-specific features or debugging walkthroughs
- Package manager setup

**Exception**: Mention that profiling tools exist if performance issues arise, but don't provide detailed instructions.

### 3. No Project Structure Mandates
**Stick to code-level guidance, not project organization.** Avoid:
- Enforcing specific folder structures
- Mandating header/source file layouts beyond basic conventions
- Requiring specific dependency injection frameworks
- Prescribing module organization patterns

### 4. No Architecture Mandates
**Provide patterns, not prescriptions.** Avoid:
- Enforcing specific architectures (layered, hexagonal, etc.)
- Mandating design patterns where simpler code suffices
- Requiring specific frameworks or libraries

**Exception**: Suggest patterns when they clearly solve the problem at hand, without mandating them.

## Content Guidelines

### Suggestions vs Requirements

**Use "suggest" or "consider" for optional optimizations:**
- "Consider using `string_view` for function parameters that don't need ownership"
- "Consider hot/cold field splitting if profiling shows cache pressure"

**Use "always" or "never" only for correctness issues:**
- "Never capture by reference in async lambdas"
- "Always use RAII for lock management"
- "Never use plain `enum` -- use `enum class`"

### Performance Optimizations

**Present performance optimizations as optional improvements:**
- Container selection: Suggest when inappropriate containers are encountered
- Move semantics: Mention when unnecessary copies are detected
- Cache-friendly layout: Suggest for hot-path code

**Do not automatically apply optimizations.** Let developers decide based on their performance needs.

## What to Include

### Include These Topics:
- Smart pointer selection and ownership semantics
- RAII patterns for resource management
- Concurrency primitives and safe async patterns
- Error handling strategies (assertions, exceptions, optional)
- Modern C++ idioms (constexpr, if constexpr, structured bindings)
- API design principles (strong types, const correctness)
- Testing patterns (AAA, builders, mocks)
- Code simplicity and readability

### Exclude These Topics:
- Build system configuration
- Compiler flags and optimization levels
- IDE-specific features or walkthroughs
- Platform-specific APIs (unless bridging)
- Third-party library recommendations
- Project structure mandates
- Deployment or CI/CD patterns

## Language and Tone

### Use Clear, Direct Language:
- "Consider X when Y" (for optimizations)
- "Avoid X because Y" (for anti-patterns)
- "X is preferred over Y" (for best practices)

### Avoid Prescriptive Language:
- "You must organize your project like this"
- "Always use framework X"
- "Profile with tool Y following these steps"
- "Structure your headers like this"

## Examples

### Good Example:
```markdown
## Smart Pointer Selection

**Default to `std::unique_ptr` for ownership.** Only use `std::shared_ptr` when multiple owners genuinely share lifetime.

When you encounter raw owning pointers (`new` without `delete` or manual lifetime management), consider suggesting a transition to `unique_ptr`.
```

### Bad Example:
```markdown
## Project Setup

**Always organize your project like this:**
1. src/ for source files
2. include/ for headers
3. tests/ for test files

**Use CMake with these flags:**
```

## Updating the Skill

When adding new content:
1. Ask: "Is this about writing C++ code?"
2. Ask: "Is this a fact or an opinion?"
3. Ask: "Can agents actually use this?"
4. Ask: "Is this about correctness or style?"

If unsure, err on the side of excluding content. It's better to have a focused, factual skill than a comprehensive but opinionated one.

## Summary

**Focus**: Modern C++ patterns, correctness, safety, and performance
**Avoid**: Build systems, project structure, tooling, platform-specific APIs
**Tone**: Factual, helpful, non-prescriptive
**Goal**: Make agents C++ experts without enforcing opinions
