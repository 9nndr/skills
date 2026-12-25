---
name: flutter-project-architecture
description: >
  Use this skill when initializing new Flutter projects, designing project
  architecture, organizing folders, configuring dependencies, setting up
  application entry points, environment configuration, networking, storage,
  dependency injection, or implementing Feature-First Clean Architecture.
---

# Flutter Project Architecture Skill

## Purpose

This skill defines the standard architecture and project setup
for Flutter applications.

Use this skill when:

- Creating a new Flutter project.
- Organizing project folders.
- Setting up application architecture.
- Configuring dependencies.
- Implementing dependency injection.
- Setting up networking.
- Configuring environments.
- Setting up local storage.
- Creating the application entry point.
- Refactoring project structure.

Follow Feature-First Clean Architecture with Riverpod,
Dio, and GoRouter unless the project explicitly requires
a different architecture.

---

# 1. Architecture Principles

Use the following principles:

- Feature-First organization.
- Clean Architecture.
- Separation of concerns.
- Dependency inversion.
- Repository pattern.
- Dependency injection through Riverpod.
- Centralized network configuration.
- Centralized theme and design system.
- Testable and maintainable code.
- Scalable folder organization.

Do not introduce unnecessary architectural complexity.

---

# 2. Standard Project Structure

Use the following structure for new projects:

```text
lib/
├── main.dart
├── app.dart
│
├── core/
│   ├── constants/
│   │   ├── app_constants.dart
│   │   └── app_sizes.dart
│   │
│   ├── config/
│   │   └── environment.dart
│   │
│   ├── errors/
│   │   ├── exceptions.dart
│   │   └── failures.dart
│   │
│   ├── network/
│   │   ├── dio_client.dart
│   │   ├── api_endpoints.dart
│   │   └── network_providers.dart
│   │
│   ├── storage/
│   │   ├── secure_storage_service.dart
│   │   └── local_storage_service.dart
│   │
│   ├── theme/
│   │   ├── app_theme.dart
│   │   ├── app_colors.dart
│   │   └── app_text_styles.dart
│   │
│   ├── utils/
│   │   ├── extensions.dart
│   │   └── validators.dart
│   │
│   └── providers/
│       └── core_providers.dart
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
│
├── shared/
│   ├── widgets/
│   └── components/
│
└── routes/
    └── app_router.dart
```

---

# 3. Feature Structure

Every feature must be organized independently.

Example:

```text
features/
└── auth/
    ├── data/
    │   ├── datasources/
    │   │   ├── auth_remote_datasource.dart
    │   │   └── auth_local_datasource.dart
    │   │
    │   ├── models/
    │   │   └── user_model.dart
    │   │
    │   └── repositories/
    │       └── auth_repository_impl.dart
    │
    ├── domain/
    │   ├── entities/
    │   │   └── user.dart
    │   │
    │   ├── repositories/
    │   │   └── auth_repository.dart
    │   │
    │   └── usecases/
    │       ├── login_usecase.dart
    │       ├── register_usecase.dart
    │       └── logout_usecase.dart
    │
    └── presentation/
        ├── providers/
        │   └── auth_providers.dart
        │
        ├── screens/
        │   ├── login_screen.dart
        │   └── register_screen.dart
        │
        └── widgets/
            └── auth_form.dart
```

## Layer Responsibilities

### Data Layer

Responsible for:

- API communication.
- Local storage communication.
- Data serialization.
- DTOs and models.
- Remote and local data sources.
- Repository implementations.
- Mapping external data into domain entities.

### Domain Layer

Responsible for:

- Business entities.
- Repository interfaces.
- Use cases.
- Business rules.

The domain layer must not depend on:

- Flutter.
- Dio.
- Riverpod.
- External API implementations.
- UI-specific packages.

Keep domain code pure Dart whenever possible.

### Presentation Layer

Responsible for:

- Screens.
- Widgets.
- UI state.
- Riverpod providers.
- UI interactions.
- Presentation-specific logic.

Do not place API implementation details inside presentation.

---

# 4. Dependency Rules

Follow this dependency direction:

```text
Presentation
     ↓
   Domain
     ↑
    Data
```

Rules:

- Presentation depends on Domain.
- Data depends on Domain.
- Domain depends on no external implementation layer.
- Data implements Domain repository contracts.
- Presentation must not directly access DataSources.
- Screens must not directly call Dio.
- Screens must not instantiate repositories.
- Use dependency injection to provide implementations.

Do not allow circular dependencies.

---

# 5. Package Management

Use actively maintained packages compatible with the
project's installed Flutter and Dart SDK.

Do not blindly copy outdated dependency versions.

Before adding a package:

1. Check the current project dependencies.
2. Check SDK compatibility.
3. Verify package maintenance status.
4. Confirm the package is necessary.
5. Prefer official or widely maintained packages.
6. Avoid unnecessary dependencies.

## Recommended Packages

### State Management

```yaml
flutter_riverpod:
```

Use Riverpod 3.x Stable.

Follow the `flutter-riverpod-rules` skill.

### Navigation

```yaml
go_router:
```

Use GoRouter for declarative navigation and routing.

### Networking

```yaml
dio:
```

Use Dio for HTTP communication.

### Serialization

```yaml
json_annotation:
```

Use `json_serializable` when model serialization
requires code generation.

### Immutability

```yaml
freezed_annotation:
```

Use Freezed when immutable models or complex state
objects benefit from code generation.

Do not introduce Freezed for trivial models unnecessarily.

### Local Preferences

```yaml
shared_preferences:
```

Use for simple non-sensitive preferences.

Examples:

- Theme preference
- Onboarding completion
- UI settings

### Secure Storage

```yaml
flutter_secure_storage:
```

Use for sensitive information.

Examples:

- Authentication tokens
- Refresh tokens
- Secure credentials

Never store authentication tokens in SharedPreferences.

### Local Database

Choose the database based on the project requirements.

Possible options:

- Hive CE
- SQLite
- Drift
- Isar, if compatible and actively maintained

Do not automatically add multiple local database packages.

Select one appropriate storage solution.

### Image Caching

```yaml
cached_network_image:
```

Use when network image caching and loading states
are required.

### Utilities

```yaml
intl:
```

Use for date, number, currency, and locale formatting.

## Dev Dependencies

Add development dependencies only when needed.

Possible packages:

- flutter_test
- flutter_lints
- build_runner
- json_serializable
- freezed
- mocktail

Do not add code-generation dependencies when
code generation is not being used.

---

# 6. Pubspec.yaml Setup

Use the following as a baseline.

Do not blindly copy package versions.
Resolve compatible stable versions based on the
installed Flutter SDK and project requirements.

```yaml
name: my_app
description: Flutter application
publish_to: none

environment:
  sdk: ">=3.5.0 <4.0.0"

dependencies:
  flutter:
    sdk: flutter

  flutter_riverpod: # Current compatible stable version
  go_router: # Current compatible stable version
  dio: # Current compatible stable version

  json_annotation: # If required
  freezed_annotation: # If required

  shared_preferences: # If required
  flutter_secure_storage: # If required

  cached_network_image: # If required
  intl: # If required

dev_dependencies:
  flutter_test:
    sdk: flutter

  flutter_lints: # Current compatible stable version

  build_runner: # If required
  json_serializable: # If required
  freezed: # If required
  mocktail: # If required
```

Rules:

- Use compatible stable package versions.
- Avoid dependency conflicts.
- Do not downgrade existing packages unnecessarily.
- Do not upgrade the entire dependency tree without permission.
- Do not add packages that duplicate existing functionality.
- Run `flutter pub get` after dependency changes.
- Verify the resulting dependency resolution.

---

# 7. Application Entry Point

The main entry point should perform initialization
before starting the application.

Example:

```dart
// lib/main.dart

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'app.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();

  // Initialize required services here.
  // Examples:
  // await storage.initialize();
  // await Firebase.initializeApp();

  runApp(
    const ProviderScope(
      child: MyApp(),
    ),
  );
}
```

Rules:

- Keep main.dart minimal.
- Initialize only services required by the application.
- Do not perform unnecessary initialization.
- Avoid putting application UI logic in main.dart.
- Ensure initialization errors are handled appropriately.
- Do not initialize services multiple times.

---

# 8. Root Application Setup

Use app.dart for the root application widget.

Example:

```dart
// lib/app.dart

import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'core/theme/app_theme.dart';
import 'routes/app_router.dart';

class MyApp extends ConsumerWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final router = ref.watch(routerProvider);

    return MaterialApp.router(
      title: 'My App',
      routerConfig: router,
      theme: AppTheme.light,
      darkTheme: AppTheme.dark,
      themeMode: ThemeMode.system,
      debugShowCheckedModeBanner: false,
    );
  }
}
```

Rules:

- Use MaterialApp.router when GoRouter is used.
- Keep root application configuration centralized.
- Use centralized themes.
- Keep router configuration separate.
- Avoid unnecessary nested MaterialApp widgets.
- Do not create duplicate application roots.

---

# 9. Environment Configuration

Support separate environments when required.

Possible environments:

- Development
- Staging
- Production

Example:

```dart
// lib/core/config/environment.dart

enum Environment {
  dev,
  staging,
  prod,
}

class EnvConfig {
  static const String environment = String.fromEnvironment(
    'ENV',
    defaultValue: 'dev',
  );

  static Environment get current {
    return switch (environment) {
      'prod' => Environment.prod,
      'staging' => Environment.staging,
      _ => Environment.dev,
    };
  }

  static const String baseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'https://api.example.com',
  );
}
```

Run with:

```bash
flutter run --dart-define=ENV=dev
```

Production:

```bash
flutter build apk --release \
  --dart-define=ENV=prod \
  --dart-define=API_BASE_URL=https://api.example.com
```

Rules:

- Do not hardcode production secrets.
- Do not commit private API keys.
- Use compile-time configuration when appropriate.
- Separate environment-specific settings.
- Do not assume environment configuration is security protection.
- Never expose private credentials in client applications.

---

# 10. Networking Architecture

Use a centralized Dio client.

Recommended structure:

```text
core/
└── network/
    ├── dio_client.dart
    ├── api_endpoints.dart
    ├── network_providers.dart
    ├── interceptors/
    │   ├── auth_interceptor.dart
    │   └── logging_interceptor.dart
    └── exceptions/
        └── api_exception.dart
```

## Dio Client

Example:

```dart
// lib/core/network/dio_client.dart

import 'package:dio/dio.dart';

import '../config/environment.dart';

class DioClient {
  DioClient() {
    dio = Dio(
      BaseOptions(
        baseUrl: EnvConfig.baseUrl,
        connectTimeout: const Duration(seconds: 15),
        receiveTimeout: const Duration(seconds: 15),
        sendTimeout: const Duration(seconds: 15),
        headers: {
          'Accept': 'application/json',
        },
      ),
    );

    // Register required interceptors.
  }

  late final Dio dio;
}
```

Rules:

- Use a centralized Dio instance.
- Do not create a separate Dio instance in every repository.
- Configure timeouts.
- Centralize base URLs.
- Centralize authentication headers.
- Implement interceptors when required.
- Handle network exceptions consistently.
- Do not log sensitive information in production.
- Avoid logging passwords, tokens, or personal data.

---

# 11. Dependency Injection with Riverpod

Use Riverpod providers for dependency injection.

Example:

```dart
final dioClientProvider = Provider<DioClient>((ref) {
  return DioClient();
});

final dioProvider = Provider<Dio>((ref) {
  return ref.watch(dioClientProvider).dio;
});
```

Repository example:

```dart
final authRepositoryProvider = Provider<AuthRepository>((ref) {
  final dio = ref.watch(dioProvider);

  return AuthRepositoryImpl(
    remoteDataSource: AuthRemoteDataSourceImpl(dio),
  );
});
```

Rules:

- Dependencies must be injected.
- Use providers to create and expose dependencies.
- Keep providers organized by feature.
- Avoid service locator patterns.
- Do not use GetIt unless explicitly required.
- Do not instantiate repositories inside screens.
- Use provider overrides for testing when appropriate.

Follow the `flutter-riverpod-rules` skill.

---

# 12. Repository Pattern

Define repository contracts inside Domain.

Example:

```dart
// domain/repositories/auth_repository.dart

abstract interface class AuthRepository {
  Future<User> login({
    required String email,
    required String password,
  });
}
```

Implement the contract inside Data.

```dart
// data/repositories/auth_repository_impl.dart

class AuthRepositoryImpl implements AuthRepository {
  AuthRepositoryImpl({
    required this.remoteDataSource,
  });

  final AuthRemoteDataSource remoteDataSource;

  @override
  Future<User> login({
    required String email,
    required String password,
  }) async {
    final model = await remoteDataSource.login(
      email: email,
      password: password,
    );

    return model.toEntity();
  }
}
```

Rules:

- Domain defines interfaces.
- Data implements interfaces.
- Data sources handle external communication.
- Models handle serialization.
- Entities represent domain concepts.
- Mapping must be explicit and maintainable.

---

# 13. Storage Architecture

Separate storage responsibilities.

## SharedPreferences

Use for non-sensitive preferences.

Examples:

- Theme mode
- Onboarding state
- User interface preferences

## Secure Storage

Use for sensitive information.

Examples:

- Access tokens
- Refresh tokens
- Secure authentication data

## Local Database

Use for structured persistent data.

Examples:

- Offline content
- Cached records
- App data
- Complex queries

Rules:

- Do not store sensitive tokens in plain-text preferences.
- Avoid unnecessary storage packages.
- Create a centralized storage abstraction when needed.
- Keep storage implementation out of UI.
- Use repositories to coordinate data sources.
- Follow the existing storage architecture.

---

# 14. Routing

Centralize routing using GoRouter.

Recommended structure:

```text
routes/
├── app_router.dart
├── route_names.dart
└── route_paths.dart
```

Rules:

- Use named routes where appropriate.
- Centralize route configuration.
- Use redirects for authentication flows when required.
- Avoid scattered navigation configuration.
- Follow the existing routing architecture.
- Do not introduce another navigation package unnecessarily.

Example:

```dart
final routerProvider = Provider<GoRouter>((ref) {
  return GoRouter(
    initialLocation: '/',
    routes: [
      GoRoute(
        path: '/',
        builder: (context, state) {
          return const HomeScreen();
        },
      ),
    ],
  );
});
```

---

# 15. Error Handling

Use centralized error handling.

Recommended structure:

```text
core/
└── errors/
    ├── exceptions.dart
    ├── failures.dart
    └── error_handler.dart
```

Rules:

- Distinguish network errors.
- Distinguish server errors.
- Handle validation errors.
- Handle authentication errors.
- Handle timeout errors.
- Handle local storage errors.
- Do not expose technical exceptions directly to users.
- Convert exceptions into appropriate application failures.
- Follow the existing error-handling architecture.

---

# 16. Constants and Design System

Centralize reusable constants.

Examples:

```text
core/
├── constants/
│   ├── app_constants.dart
│   ├── app_sizes.dart
│   └── app_strings.dart
│
└── theme/
    ├── app_theme.dart
    ├── app_colors.dart
    └── app_text_styles.dart
```

Rules:

- Avoid repeated magic numbers.
- Avoid duplicated configuration.
- Avoid hardcoded API URLs.
- Avoid scattered design values.
- Use the project's design system.
- Follow the flutter-clean-ui skill.

---

# 17. Feature Isolation

Features must remain independent.

Rules:

- Features must not import another feature's internal Data layer.
- Features must not directly access another feature's private providers.
- Shared functionality belongs inside core or shared.
- Cross-feature communication must use appropriate abstractions.
- Avoid circular dependencies.
- Do not create unnecessary global state.

---

# 18. Testing Architecture

Use appropriate testing levels.

### Unit Tests

Test:

- Use cases
- Repositories
- Data sources
- Notifiers
- Utilities
- Mapping logic

### Widget Tests

Test:

- Screens
- Reusable widgets
- UI state
- Loading states
- Error states
- User interactions

### Integration Tests

Test:

- Authentication flows
- Navigation flows
- Important end-to-end functionality

Rules:

- Keep tests independent.
- Avoid unnecessary real API requests.
- Override providers when needed.
- Follow existing project test conventions.
- Do not claim tests passed unless they were executed.

---

# 19. Mandatory Project Initialization Workflow

When initializing a new Flutter project:

1. Inspect the Flutter and Dart SDK versions.
2. Confirm project requirements.
3. Identify the application platform targets.
4. Determine required dependencies.
5. Create the project structure.
6. Configure pubspec.yaml.
7. Configure environment settings.
8. Set up ProviderScope.
9. Set up app.dart.
10. Configure the theme.
11. Configure GoRouter.
12. Configure the network client if required.
13. Configure storage if required.
14. Set up core dependency providers.
15. Verify dependency resolution.
16. Run Flutter analyze.
17. Run relevant tests.
18. Fix setup errors before implementing features.

Do not implement all application features during
initial project setup unless explicitly requested.

---

# 20. Existing Project Workflow

When working on an existing Flutter project:

1. Inspect the current project structure.
2. Read pubspec.yaml.
3. Check installed package versions.
4. Inspect the current architecture.
5. Identify existing implementations.
6. Reuse existing services and providers.
7. Follow existing naming conventions.
8. Avoid unnecessary migrations.
9. Implement only the requested changes.
10. Run Flutter analyze.
11. Run relevant tests.

Do not replace a functioning architecture simply because
a different structure is suggested by this skill.

---

# 21. Strict Agent Rules

- Do not modify unrelated files.
- Do not upgrade dependencies without permission.
- Do not introduce unnecessary packages.
- Do not rewrite the architecture unnecessarily.
- Do not create unnecessary boilerplate.
- Do not duplicate existing services.
- Do not create multiple network clients unnecessarily.
- Do not hardcode secrets.
- Do not put business logic inside UI.
- Do not bypass repository abstractions.
- Do not introduce circular dependencies.
- Do not claim successful execution without verification.

---

# 22. Final Requirements

Every project architecture implementation must:

- Follow Feature-First Clean Architecture.
- Maintain dependency inversion.
- Keep Domain independent.
- Use Riverpod for dependency injection and state management.
- Use centralized networking when networking is required.
- Use centralized configuration.
- Use appropriate local storage.
- Use GoRouter when navigation requires it.
- Keep features isolated.
- Be maintainable and testable.
- Follow the existing project conventions.
- Implement only requested functionality.

When uncertain, inspect the existing codebase
and use the simplest architecture that satisfies
the project requirements.


