# Arch Hilt Dependency Injection Acceptance Criteria

**Domain**: `arch-hilt-dependency-injection`
**Purpose**: Skill testing acceptance criteria for Dagger Hilt dependency injection modules and component scoping.

---

## 1. Correct Import Patterns

### 1.1 Hilt & Dagger Imports
#### ✅ CORRECT: Hilt Module Annotations & Scopes
```kotlin
import dagger.Module
import dagger.Binds
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.components.SingletonComponent
import dagger.hilt.android.components.ViewModelComponent
import javax.inject.Singleton
```

### 1.2 Anti-Patterns (ERRORS)
#### ❌ INCORRECT: Legacy Dagger-Android or Service Locators
```kotlin
// WRONG - Legacy Dagger Android injector
import dagger.android.AndroidInjection
import dagger.android.HasAndroidInjector
```

---

## 2. Construction & Initialization Patterns

### 2.1 ✅ CORRECT: Binds Module with Interface Binding
```kotlin
@Module
@InstallIn(SingletonComponent::class)
abstract class FooDetailModule {
    @Binds
    @Singleton
    abstract fun bindFooDetailRepository(
        impl: OfflineFirstFooDetailRepository,
    ): FooDetailRepository
}
```

### 2.2 ❌ INCORRECT: Using Provides When Binds Is Applicable
```kotlin
// WRONG - Do not instantiate implementation in @Provides if constructor is @Inject
@Provides
fun provideRepository(): FooDetailRepository = OfflineFirstFooDetailRepository(...)
```

---

## 3. Code Generation & Idiomatic Usage Patterns

### 3.1 ✅ CORRECT: Qualifier Annotations for Dispatchers
```kotlin
@Qualifier
@Retention(AnnotationRetention.BINARY)
annotation class IoDispatcher
```

### 3.2 ❌ INCORRECT: Missing Component Installation
```kotlin
// WRONG - Modules must declare @InstallIn target component
@Module
abstract class UninstalledModule
```
