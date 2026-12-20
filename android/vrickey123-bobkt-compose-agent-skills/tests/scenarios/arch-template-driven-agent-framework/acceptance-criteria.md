# Arch Template-Driven Agent Framework Acceptance Criteria

**Domain**: `arch-template-driven-agent-framework`
**Purpose**: Skill testing acceptance criteria for template-driven code generation, single source of truth, token conservation, and strict list/detail module isolation across Pattern 1 and Pattern 2 prompts.

---

## 1. Correct Import Patterns

### 1.1 Template Architecture Conventions
#### ✅ CORRECT: Asset Reference Patterns
```markdown
<!-- Canonical template located in assets/ directory -->
assets/FooDetailTemplate.md
```

#### ✅ CORRECT: Isolated Feature Module Dependencies
```kotlin
// Feature List UI depends on API contract and core UI, never on -data or detail
implementation(project(":feature:article-list-api"))
implementation(project(":core:ui"))
```

### 1.2 Anti-Patterns (ERRORS)
#### ❌ INCORRECT: Inlining Giant Boilerplate in SKILL.md
```markdown
// WRONG - Bloating SKILL.md beyond 65 lines with inline implementations
```

#### ❌ INCORRECT: Bundling List and Detail into Monolithic Module
```kotlin
// WRONG - Bundling both list and detail screens into a single module
package com.example.fooapp.feature.article.ui
// Having both ArticleListViewModel and ArticleDetailViewModel in :feature:article
```

---

## 2. Construction & Initialization Patterns

### 2.1 ✅ CORRECT: Single Source of Truth & Module Isolation
```
assets/             ➔ Production-ready Kotlin code templates (*Template.md)
SKILL.md            ➔ Concise trigger phrases & guardrails (35-65 lines)
documentation.md    ➔ Component overviews & architectural diagrams (90-160 lines)
:feature:foo-list   ➔ Isolated List UI, ViewModels, and screens
:feature:foo-detail ➔ Isolated Detail UI, ViewModels, and screens
```

### 2.2 ❌ INCORRECT: Out-of-Sync Code Snippets & God Feature Modules
```markdown
// WRONG - Divergent copies of code templates across documentation files
// WRONG - Monolithic :feature:foo containing both List and Detail presentations
```

---

## 3. Code Generation & Idiomatic Usage Patterns

### 3.1 ✅ CORRECT: Scaffolding Prompt Generation Routing
```kotlin
// _Pattern 1: List Prompt_ -> Scaffolds :feature:foo-list and registers NavGraph in AppNavHost
// "Scaffold a new 'Article' feature with bobkt templates."
// Output: ArticleListUiState.kt, ArticleListViewModel.kt, ArticleListScreen.kt, ArticleNavGraph.kt, AppNavHost.kt

// _Pattern 1: Detail Prompt_ -> Scaffolds :feature:foo-detail consuming FooItemsRepository
// "Scaffold a new 'Article Detail' feature with bobkt templates."
// Output: ArticleDetailUiState.kt, ArticleDetailViewModel.kt, ArticleDetailScreen.kt

// _Pattern 2: Detail Prompt_ -> Scaffolds :feature:foo-detail with dedicated FooDetail model
// "Scaffold a new 'Article' detail feature using a detail item model with bobkt templates."
// Output: FooDetail.kt, DetailInsetItem.kt, FooDetailRepository.kt, FooDetailEntityDao.kt
```

### 3.2 ❌ INCORRECT: Unparameterized Static Templates or Cross-Generation Leaks
```kotlin
// WRONG - Hardcoded com.example.foo without scaffolding variables
// WRONG - Generating ArticleDetailViewModel when executing Pattern 1 List prompt
// WRONG - Generating Pattern 2 dedicated detail artifacts without explicit opt-in
```
