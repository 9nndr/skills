# Arch Multi-Module Project Structure Acceptance Criteria

**Domain**: `arch-multi-module-project-structure`
**Purpose**: Skill testing acceptance criteria for multi-module boundary enforcement and dependency graph hygiene.

---

## 1. Correct Import Patterns

### 1.1 Module Dependency Contracts
#### ✅ CORRECT: Feature-API Dependency Injection
```kotlin
// In build.gradle.kts or module descriptor
implementation(project(":core:model"))
implementation(project(":feature:foo-detail-api"))
```

### 1.2 Anti-Patterns (ERRORS)
#### ❌ INCORRECT: Cross-Feature Implementation Coupling
```kotlin
// WRONG - Feature depending directly on another feature's internal implementation
implementation(project(":feature:foo-detail-data"))
implementation(project(":feature:bar-impl"))
```

---

## 2. Construction & Initialization Patterns

### 2.1 ✅ CORRECT: API / Implementation Separation
```
:feature:foo-api          (Public interfaces & domain models)
:feature:foo-data         (Private data repository implementation)
:feature:foo-ui           (Compose UI screens & routes)
```

### 2.2 ❌ INCORRECT: Monolithic God Feature Module
```
// WRONG - Mixing data, domain, and UI with circular internal references
:feature:foo (all-in-one without api boundary)
```

---

## 3. Code Generation & Idiomatic Usage Patterns

### 3.1 ✅ CORRECT: Clean Architecture Flow of Control
```
UI Layer (:ui) ➔ Domain API (:api)  Data Layer (:data)
```

### 3.2 ❌ INCORRECT: API Module Depending on Data Layer
```kotlin
// WRONG - API module must have zero dependencies on data or network modules
project(":feature:foo-api") -> project(":core:database")
```
