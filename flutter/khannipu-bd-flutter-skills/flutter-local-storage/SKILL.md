---
name: flutter-local-storage
description: Modern Flutter local storage and caching guidelines covering SharedPreferencesAsync, flutter_secure_storage, Hive CE, Drift, Isar Community, and Riverpod integration. Use when implementing local persistence, secure storage, caching, offline data, or storage-related features.
---

# Flutter Local Storage & Caching

Use modern, actively maintained, and appropriate local storage solutions for Flutter applications.

Prioritize security, reliability, maintainability, and simplicity.

## 1. Storage Selection Rules

Choose storage based on the type of data and requirements.

| Data Type | Recommended Storage |
|---|---|
| Authentication tokens | `flutter_secure_storage` |
| Sensitive credentials | `flutter_secure_storage` |
| Simple key-value settings | `SharedPreferencesAsync` |
| Onboarding completion | `SharedPreferencesAsync` |
| Theme and language preferences | `SharedPreferencesAsync` |
| Structured offline data | Hive CE, Drift, or Isar Community |
| Relational data and complex queries | Drift / SQLite |
| Offline caching | Appropriate local database or cache layer |

### Rules

- Never store authentication tokens in plain SharedPreferences.
- Never store passwords or sensitive credentials in unencrypted storage.
- Avoid abandoned packages and legacy APIs.
- Use the existing storage solution when it already satisfies the requirements.
- Do not introduce multiple storage packages unnecessarily.
- Select the simplest storage solution appropriate for the data.

## 2. Secure Storage

Use `flutter_secure_storage` for sensitive information.

Examples:

- Access tokens
- Refresh tokens
- Secure authentication credentials
- Sensitive application data

### Guidelines

- Use the platform's secure storage mechanisms.
- Keep secure storage access centralized.
- Handle storage errors appropriately.
- Never log sensitive values.
- Delete sensitive data when it is no longer required.
- Avoid storing unnecessary sensitive information.

### Example

```dart
final secureStorageProvider = Provider<FlutterSecureStorage>((ref) {
  return const FlutterSecureStorage();
});
```

Use platform-specific configuration only when required by the project.

### Token Storage

Create a token storage service only when token persistence is required.

The service should support the operations required by the application, such as:

- Save token
- Read token
- Delete token
- Clear authentication data

Do not create unnecessary storage methods or abstractions.

## 3. SharedPreferencesAsync

Use `SharedPreferencesAsync` for simple non-sensitive key-value persistence.

Examples:

- Theme mode
- Language preference
- Onboarding completion
- Simple user preferences
- Non-sensitive settings

### Guidelines

- Prefer the modern asynchronous API.
- Avoid legacy `SharedPreferences.getInstance()` when implementing new storage.
- Do not use SharedPreferences for complex structured databases.
- Do not store sensitive credentials.
- Handle missing values using appropriate defaults.

### Provider Example

```dart
final sharedPreferencesAsyncProvider =
    Provider<SharedPreferencesAsync>((ref) {
  return SharedPreferencesAsync();
});
```

Create a storage service only when multiple operations or centralized storage logic justify it.

## 4. Structured Local Storage

Use a suitable local database when the application requires structured persistence.

Possible solutions:

- Hive CE
- Drift
- Isar Community

### Hive CE

Suitable for:

- Offline data
- Structured local objects
- Simple NoSQL storage
- Local caching

### Drift

Suitable for:

- Relational data
- Complex queries
- Transactions
- SQL-based storage

### Isar Community

Consider when the application requires an appropriate object-oriented local database and the package is compatible with the current Flutter and Dart SDK.

### Rules

- Never use the abandoned original `hive` package for new implementations.
- Verify package compatibility and maintenance status.
- Do not introduce a database for simple key-value settings.
- Avoid multiple databases unless the requirements justify them.
- Follow the existing database architecture.

## 5. Storage Architecture

Keep storage access outside UI widgets.

Depending on the project architecture, storage may belong inside:

```text
lib/
├── core/
│   └── storage/
│       ├── secure_storage_service.dart
│       └── local_storage_service.dart
│
└── features/
    └── feature_name/
        └── data/
            └── datasources/
                └── local_datasource.dart
```

This is a reference structure, not a mandatory requirement to create every file.

### Rules

- Reuse existing storage services.
- Keep storage implementation out of screens.
- Use repositories or data sources when required by the architecture.
- Avoid exposing database implementation details to the UI.
- Maintain separation between sensitive and non-sensitive data.

## 6. Riverpod Integration

Use Riverpod 3.x Stable for dependency injection when required.

### Guidelines

- Provide storage dependencies through providers.
- Reuse existing core providers.
- Keep storage initialization centralized when necessary.
- Avoid creating duplicate storage instances unnecessarily.
- Use `ref.watch()` for reactive dependencies.
- Use `ref.read()` for one-time access and operations.
- Follow the existing provider architecture.

Example:

```dart
final secureStorageProvider = Provider<FlutterSecureStorage>((ref) {
  return const FlutterSecureStorage();
});
```

Do not introduce additional state management solutions.

## 7. Error Handling

Handle storage errors appropriately.

Potential errors:

- `PlatformException`
- Initialization failures
- Encryption failures
- Database errors
- Invalid serialized data
- Missing values
- Corrupted cached data

### Rules

- Handle errors at the appropriate architectural layer.
- Do not silently ignore important storage failures.
- Do not expose raw technical exceptions directly to users.
- Preserve application stability when optional cached data is unavailable.
- Follow the project's existing error-handling architecture.

## 8. Caching Guidelines

Use caching when it improves application behavior.

Examples:

- API response caching
- Offline content
- User preferences
- Frequently accessed data

### Rules

- Define appropriate cache invalidation behavior when necessary.
- Avoid storing duplicate data without justification.
- Keep cached data consistent with the application's data flow.
- Do not cache sensitive data insecurely.
- Handle expired or invalid cached data.
- Avoid unnecessary cache abstractions.

## 9. Existing Project Workflow

Before implementing storage:

1. Inspect the existing storage architecture.
2. Review current dependencies.
3. Identify whether the required data already has a storage implementation.
4. Determine the appropriate storage type.
5. Reuse existing services, repositories, and providers.
6. Implement only the required storage operations.
7. Handle relevant errors.
8. Run Flutter analyze and relevant tests.

Do not migrate existing storage systems unless explicitly requested or necessary to solve the problem.

## 10. Strict Code Generation Rules

- Write only the code necessary to fulfill the user's explicit request.
- Do not generate unnecessary, redundant, or speculative code.
- Do not create files, folders, classes, functions, providers, services, repositories, or abstractions unless required.
- Always inspect existing code before creating new implementations.
- Reuse existing utilities, storage services, providers, repositories, and architecture.
- Do not add functionality that was not requested.
- Do not implement hypothetical future requirements.
- Do not introduce unnecessary dependencies or packages.
- Avoid overengineering and excessive abstraction.
- Do not duplicate existing functionality.
- Keep implementations minimal, clean, readable, and maintainable.
- Modify only the files necessary for the requested task.
- Prioritize the simplest correct solution that satisfies the requirements.

## Final Requirement

Use secure, modern, and appropriate local storage APIs while maintaining the existing project architecture.

**Never write unnecessary code. Implement only the storage functionality actually required.**