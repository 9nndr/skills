---
name: flutter-riverpod-rules
description: >
  Use this skill when creating, modifying, refactoring, reviewing, or debugging
  Flutter applications that use Riverpod 3.x stable. Provides strict guidelines
  for state management, providers, Notifier, AsyncNotifier, AsyncValue,
  dependency injection, widget integration, and clean architecture.
---

# Flutter Riverpod 3.x Stable — Development Skill

## Purpose

This skill defines the mandatory rules for implementing state management
and dependency injection in Flutter applications using Riverpod 3.x Stable.

Follow these instructions whenever working with Riverpod in a Flutter project.

---

## 1. Version and API Requirements

- Use Riverpod 3.x Stable.
- Use stable, non-experimental APIs only.
- Prefer modern Riverpod APIs.
- Do not use deprecated or legacy APIs.
- Do not use code generation unless the project explicitly requires it.
- Prefer manually declared providers for simplicity and maintainability.
- Follow the existing project architecture and conventions.
- Do not migrate the entire project to a different architecture unless requested.

### Prohibited APIs

Do not use:

- StateProvider
- StateNotifier
- StateNotifierProvider
- ChangeNotifier
- ChangeNotifierProvider
- Legacy Riverpod APIs
- Experimental Riverpod APIs
- Unnecessary third-party state management packages

Do not import:

```dart
package:flutter_riverpod/legacy.dart
package:riverpod/legacy.dart
```

---

## 2. Provider Selection

Select the appropriate provider based on the state and its behavior.

| Provider | Use Case |
|---|---|
| Provider | Dependency injection and computed values |
| NotifierProvider | Synchronous mutable state with business logic |
| AsyncNotifierProvider | Asynchronous state with business logic |
| FutureProvider | Simple asynchronous data fetching |
| StreamProvider | Reactive streams |
| Provider.family | Parameterized dependencies |
| FutureProvider.family | Parameterized asynchronous requests |

### Provider

Use Provider for:

- API clients
- Repositories
- Services
- Dependency injection
- Configuration
- Computed values

Example:

```dart
final greetingProvider = Provider<String>((ref) {
  final name = ref.watch(userNameProvider);
  return 'Hello, $name';
});
```

### NotifierProvider

Use NotifierProvider for synchronous state management.

Appropriate use cases:

- Counters
- Form state
- Filters
- Selected items
- Toggle states
- Pagination state
- Local UI state
- Shopping cart state

Example:

```dart
final counterProvider =
    NotifierProvider<CounterNotifier, int>(CounterNotifier.new);

class CounterNotifier extends Notifier<int> {
  @override
  int build() => 0;

  void increment() {
    state++;
  }

  void decrement() {
    state--;
  }

  void reset() {
    state = 0;
  }
}
```

### FutureProvider

Use FutureProvider for simple asynchronous read operations.

```dart
final usersProvider = FutureProvider<List<User>>((ref) async {
  final repository = ref.watch(userRepositoryProvider);
  return repository.getUsers();
});
```

Appropriate use cases:

- Fetching API data
- Read-only asynchronous operations
- Simple one-time requests
- Data that does not require custom state mutation methods

### StreamProvider

Use StreamProvider for reactive data.

```dart
final messagesProvider = StreamProvider<List<Message>>((ref) {
  final chatService = ref.watch(chatServiceProvider);
  return chatService.messagesStream;
});
```

Appropriate use cases:

- Firebase streams
- WebSocket streams
- Real-time updates
- Database observation
- Live notifications

### AsyncNotifierProvider

Use AsyncNotifierProvider for asynchronous state with business logic.

```dart
final userProfileProvider =
    AsyncNotifierProvider<UserProfileNotifier, User>(
  UserProfileNotifier.new,
);

class UserProfileNotifier extends AsyncNotifier<User> {
  @override
  Future<User> build() async {
    final repository = ref.watch(userRepositoryProvider);
    return repository.getCurrentUser();
  }

  Future<void> updateName(String name) async {
    state = const AsyncLoading();

    state = await AsyncValue.guard(() async {
      final repository = ref.read(userRepositoryProvider);
      return repository.updateUser(name: name);
    });
  }

  Future<void> refresh() async {
    ref.invalidateSelf();
    await future;
  }
}
```

Appropriate use cases:

- Authentication
- Profile management
- CRUD operations
- API-driven state
- Complex asynchronous business logic
- Operations involving loading, success, and error states

---

## 3. Family Providers

Use `.family` when a provider requires parameters.

### FutureProvider.family

```dart
final userByIdProvider = FutureProvider.family<User, String>(
  (ref, userId) async {
    final repository = ref.watch(userRepositoryProvider);
    return repository.getUserById(userId);
  },
);
```

Usage:

```dart
final userAsync = ref.watch(userByIdProvider('123'));
```

### NotifierProvider.family

Use the correct Family API for the installed Riverpod version.

Do not manually invent family constructors, notifier parameters, or
provider types.

If family-based mutable state is required:

1. Verify the API against the installed Riverpod version.
2. Check the project's existing implementation.
3. Use the official stable API.
4. Do not introduce experimental or legacy APIs.

---

## 4. Widget Integration

### ConsumerWidget

Use ConsumerWidget when a widget needs Riverpod access.

```dart
class TodoScreen extends ConsumerWidget {
  const TodoScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final todos = ref.watch(todoListProvider);

    return ListView.builder(
      itemCount: todos.length,
      itemBuilder: (context, index) {
        final todo = todos[index];

        return ListTile(
          key: ValueKey(todo.id),
          title: Text(todo.title),
          leading: Checkbox(
            value: todo.completed,
            onChanged: (_) {
              ref.read(todoListProvider.notifier).toggle(todo.id);
            },
          ),
        );
      },
    );
  }
}
```

### Consumer

Use Consumer to isolate provider-dependent UI.

```dart
class MyScreen extends StatelessWidget {
  const MyScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        const Text('Static content'),

        Consumer(
          builder: (context, ref, child) {
            final count = ref.watch(counterProvider);
            return Text('Count: $count');
          },
        ),
      ],
    );
  }
}
```

---

## 5. Selective Rebuilds

Use `select` when a widget only needs a specific property.

```dart
class UserAvatar extends ConsumerWidget {
  const UserAvatar({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final avatarUrl = ref.watch(
      userProvider.select((user) => user?.avatarUrl),
    );

    return CircleAvatar(
      backgroundImage:
          avatarUrl != null ? NetworkImage(avatarUrl) : null,
    );
  }
}
```

Rules:

- Avoid watching entire objects unnecessarily.
- Use `select` for granular rebuilds.
- Do not introduce premature optimization.
- Keep widget code readable.

---

## 6. AsyncValue Handling

Every asynchronous UI must properly handle:

- Loading
- Success
- Error

Example:

```dart
class UserProfileScreen extends ConsumerWidget {
  const UserProfileScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final userAsync = ref.watch(userProfileProvider);

    return userAsync.when(
      data: (user) => UserProfileContent(user: user),
      loading: () => const Center(
        child: CircularProgressIndicator(),
      ),
      error: (error, stackTrace) => ErrorView(
        message: error.toString(),
        onRetry: () => ref.invalidate(userProfileProvider),
      ),
    );
  }
}
```

Rules:

- Do not ignore asynchronous errors.
- Do not show blank screens during loading.
- Provide retry functionality where appropriate.
- Use AsyncValue instead of manually managing loading/error flags.
- Preserve previous data during refresh when appropriate.
- Follow the project's UI design system for loading and error states.

---

## 7. Provider Interaction Rules

| Method | Purpose |
|---|---|
| ref.watch | Reactive dependency observation |
| ref.read | One-time read or action |
| ref.listen | Side effects on state changes |
| ref.invalidate | Reset and recompute provider |
| ref.refresh | Invalidate and immediately read |
| ref.select | Observe a specific property |

### Correct Usage

```dart
// Reactive observation
final counter = ref.watch(counterProvider);

// Action
ref.read(counterProvider.notifier).increment();

// Side effect
ref.listen(authProvider, (previous, next) {
  // Handle authentication changes
});
```

### Incorrect Usage

Do not use `ref.watch` inside callbacks.

```dart
onPressed: () {
  ref.watch(counterProvider);
}
```

Do not use `ref.read` as a replacement for reactive UI observation.

```dart
final counter = ref.read(counterProvider);
```

Use `ref.watch` for UI state that must update when the state changes.

---

## 8. Dependency Injection

Use Riverpod providers for dependency injection.

Example:

```dart
final apiClientProvider = Provider<ApiClient>((ref) {
  return ApiClient();
});

final authRepositoryProvider = Provider<AuthRepository>((ref) {
  final apiClient = ref.watch(apiClientProvider);

  return AuthRepositoryImpl(apiClient);
});
```

Rules:

- Inject dependencies through providers.
- Do not instantiate repositories directly inside screens.
- Do not use service locator packages.
- Do not use GetIt.
- Dependencies must be testable and overridable.
- Keep dependency creation separate from UI code.
- Respect the project's existing dependency injection architecture.

---

## 9. Clean Architecture

Follow Feature-First Clean Architecture when the project uses this structure.

```text
lib/
├── core/
│   ├── network/
│   ├── errors/
│   └── providers/
│
├── features/
│   └── feature_name/
│       ├── data/
│       │   ├── datasources/
│       │   ├── models/
│       │   └── repositories/
│       │
│       ├── domain/
│       │   ├── entities/
│       │   ├── repositories/
│       │   └── usecases/
│       │
│       └── presentation/
│           ├── providers/
│           ├── screens/
│           └── widgets/
```

Provider files should be placed inside:

```text
presentation/providers/
```

Recommended naming:

```text
auth_providers.dart
course_providers.dart
home_providers.dart
profile_providers.dart
```

Rules:

- Keep UI separate from business logic.
- Keep business logic inside Notifiers or UseCases.
- Keep API communication inside DataSources and Repositories.
- Screens must not directly call APIs.
- Providers must not contain unrelated feature logic.
- Do not create unnecessary abstraction layers.

---

## 10. State Immutability

Always treat state as immutable.

Correct:

```dart
state = [...state, newItem];
```

Incorrect:

```dart
state.add(newItem);
```

Correct:

```dart
state = state.where((item) => item.id != id).toList();
```

Incorrect:

```dart
state.removeWhere((item) => item.id == id);
```

Rules:

- Never mutate provider state directly.
- Create new state instances.
- Use immutable models.
- Use copyWith where appropriate.
- Preserve predictable state transitions.

---

## 11. Best Practices

| Do | Don't |
|---|---|
| Use NotifierProvider for synchronous state | Use StateProvider |
| Use AsyncNotifierProvider for async logic | Use StateNotifierProvider |
| Use AsyncValue | Manually manage loading flags |
| Use ref.watch for reactive UI | Use watch inside callbacks |
| Use ref.read for actions | Use read for reactive rendering |
| Use select for granular rebuilds | Watch unnecessary state |
| Use immutable state | Mutate state directly |
| Inject dependencies through providers | Instantiate services in screens |
| Keep logic inside Notifiers/UseCases | Put business logic inside widgets |
| Use AsyncValue.guard when appropriate | Ignore errors |
| Use stable APIs | Use experimental APIs |
| Keep providers feature-specific | Put everything in a global provider file |

---

## 12. Application Setup

Ensure the application is wrapped in ProviderScope.

```dart
void main() {
  runApp(
    const ProviderScope(
      child: MyApp(),
    ),
  );
}
```

Do not create multiple unnecessary ProviderScopes.

Use ProviderScope overrides only when required for testing,
environment configuration, or dependency customization.

---

## 13. Testing

All Notifiers and providers should be testable.

Use ProviderContainer for provider tests.

Example:

```dart
void main() {
  test('counter increments', () {
    final container = ProviderContainer();

    addTearDown(container.dispose);

    expect(container.read(counterProvider), 0);

    container.read(counterProvider.notifier).increment();

    expect(container.read(counterProvider), 1);
  });
}
```

Rules:

- Test business logic independently from widgets.
- Override dependencies when testing repositories or Notifiers.
- Do not make unnecessary real API calls in unit tests.
- Test loading, success, and error states.
- Follow existing project test conventions.

---

## 14. Mandatory Agent Workflow

Before implementing Riverpod-related changes:

1. Inspect the existing project structure.
2. Read the project's pubspec.yaml.
3. Check the installed Riverpod version.
4. Inspect existing providers and state-management conventions.
5. Identify the appropriate provider type.
6. Follow existing architecture.
7. Implement the requested change only.
8. Run Flutter analyze.
9. Run relevant tests.
10. Fix issues introduced by the implementation.

Do not:

- Upgrade packages without permission.
- Rewrite unrelated providers.
- Change the application architecture unnecessarily.
- Modify unrelated files.
- Introduce additional dependencies without justification.
- Generate unnecessary boilerplate.
- Claim tests passed if they were not executed.

---

## 15. Final Enforcement

All Riverpod-related code must:

- Use Riverpod 3.x Stable.
- Use stable APIs only.
- Avoid deprecated and legacy APIs.
- Avoid experimental features.
- Prefer Notifier and AsyncNotifier for state management.
- Use Provider, FutureProvider, and StreamProvider where appropriate.
- Follow immutable state principles.
- Keep UI, business logic, and data layers separated.
- Be testable.
- Follow existing project conventions.
- Implement only the requested changes.

When uncertain about a Riverpod API, verify it against the
installed package version and official documentation before implementation.
