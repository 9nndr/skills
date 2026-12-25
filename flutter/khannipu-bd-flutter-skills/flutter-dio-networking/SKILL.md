---
name: flutter-dio-networking
description: Enforces clean REST API integration using Dio, centralized networking, proper data modeling, repository patterns, and consistent error handling in Flutter applications.
---

# Flutter Dio & REST API Networking

Follow these guidelines when implementing REST API integrations, network requests, API models, data sources, or repositories in Flutter.

## 1. Centralized Dio Client

- Never instantiate `Dio()` directly inside a DataSource, Repository, Provider, or UI.
- Use the existing centralized Dio client from `lib/core/network/`.
- Reuse the existing configuration, interceptors, base URL, timeout settings, authentication, and error handling.
- Do not create another Dio client or duplicate network configuration.
- Inject the existing Dio instance through the project's established dependency injection or Riverpod provider system.
- Use `CancelToken` when request cancellation is necessary, such as search requests or screen-specific requests.

## 2. API Models & Domain Entities

- Keep API response/request models inside the feature's `data/models/` directory.
- Use the naming convention `<Name>Model` where appropriate.
- Implement `fromJson` and `toJson` when required by the API.
- Reuse existing serialization tools such as `json_serializable` or `freezed` if already configured.
- Do not introduce serialization packages unnecessarily.
- Keep domain entities inside `domain/entities/`.
- Domain entities must remain independent of JSON serialization and networking libraries.
- Convert API models into domain entities inside the Data Layer.
- Do not expose raw API response maps directly to the UI or Domain Layer.

## 3. Data Sources

- Keep API request logic inside the appropriate Remote DataSource.
- Use the centralized Dio instance.
- Follow existing endpoint, HTTP method, request parameter, header, and response conventions.
- Keep DataSources responsible only for communicating with the API and returning appropriate data.
- Avoid putting API logic inside widgets, screens, providers, or domain entities.
- Reuse existing DataSources and API methods whenever possible.

## 4. Repository Pattern

- Repositories belong to the Data Layer implementation.
- Repositories coordinate DataSources and convert Models into Domain Entities.
- Domain repository interfaces belong in `domain/repositories/`.
- Implement existing repository interfaces instead of creating duplicate abstractions.
- Return the project's established result type, such as `Either<Failure, T>`, where applicable.
- Do not expose Dio-specific exceptions or implementation details to the Presentation Layer.

## 5. Error Handling

- Handle network requests using appropriate `try-catch` blocks.
- Catch `DioException` where network-specific handling is required.
- Convert network exceptions into existing custom `Failure` types.
- Handle common scenarios appropriately:
  - Connection errors
  - Connection timeouts
  - Receive timeouts
  - HTTP error responses
  - Unauthorized requests
  - Forbidden requests
  - Not-found responses
  - Server errors
  - Invalid response data
  - Request cancellation
- Reuse existing error-handling utilities and Failure classes.
- Never expose raw exception messages directly to users.
- Do not create new Failure classes if existing ones already cover the scenario.

## 6. Authentication & Interceptors

- Use existing Dio interceptors for authentication headers, token refresh, logging, and common request processing.
- Never manually duplicate authentication logic across API calls.
- Store sensitive tokens using the existing secure storage implementation.
- Do not log passwords, access tokens, refresh tokens, or other sensitive data.
- Handle token expiration using the project's existing authentication flow.

## 7. API Response Handling

- Follow the actual API response structure.
- Validate required fields when necessary.
- Handle nullable and missing fields safely.
- Do not assume every API response contains valid data.
- Handle empty lists and unexpected response structures gracefully.
- Do not hardcode API response data as production data.

## 8. Riverpod Integration

- Use the project's existing Riverpod 3.x providers for dependency injection.
- Follow the existing provider architecture.
- Use `Notifier` or `AsyncNotifier` for state management when appropriate.
- Keep API request logic out of UI widgets.
- UI should interact with providers or application-level use cases according to the existing architecture.
- Avoid unnecessary providers, state classes, and wrappers.

## 9. Network Request Best Practices

- Use the correct HTTP methods: GET, POST, PUT, PATCH, and DELETE.
- Use query parameters for filtering, pagination, and search.
- Use request bodies for appropriate POST, PUT, and PATCH requests.
- Apply pagination when supported by the API.
- Use `CancelToken` for requests that should be cancelled when no longer needed.
- Avoid duplicate requests and unnecessary API calls.
- Do not add caching, retries, or background synchronization unless required or already supported by the project.

## 10. Testing

- Test DataSources, Repositories, and state management when relevant to the requested task.
- Reuse existing testing infrastructure and mocks.
- Verify successful responses, failure responses, and important edge cases.
- Avoid unnecessary test infrastructure, mock classes, or fixtures.
- Do not modify unrelated tests.

## 11. Strict Code Generation Rules

- Inspect the existing networking architecture before implementing anything.
- Write only the code necessary to fulfill the requested task.
- Reuse existing Dio clients, interceptors, models, repositories, providers, and Failure classes.
- Do not create duplicate API clients, services, utilities, or abstractions.
- Do not generate unnecessary boilerplate, speculative code, or hypothetical features.
- Do not add dependencies unless they are genuinely required.
- Do not modify unrelated files or functionality.
- Follow the project's existing naming conventions, directory structure, and implementation patterns.
- Prefer the simplest correct, maintainable solution.
- Implement only what the user explicitly requested.
