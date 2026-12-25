---
name: flutter-testing-strategies
description: Flutter testing guidelines for unit tests, widget tests, Riverpod provider testing, integration tests, golden tests, and Mocktail. Use when writing, updating, debugging, or reviewing Flutter tests.
---

# Flutter Testing Strategies

Follow reliable Flutter testing practices using Flutter's testing framework, Riverpod 3.x Stable, and Mocktail.

Write tests that verify actual behavior, are maintainable, and avoid unnecessary complexity.

## 1. Test Types

| Test Type | Purpose | Scope | Speed |
|---|---|---|---|
| Unit Tests | Business logic, utilities, validation, repositories | Individual functions/classes | Fast |
| Widget Tests | UI behavior and rendering | Individual widgets/screens | Medium |
| Integration Tests | Complete user workflows | Multiple screens and components | Slow |
| Golden Tests | UI visual regression | Widget appearance | Medium |

Choose the appropriate test type based on the requested functionality.

Do not create every type of test for a feature when only one type is necessary.

## 2. Unit Testing

Use unit tests for:

- Business logic
- Validators
- Utility functions
- Data transformations
- Repository methods
- Use cases
- State management logic

### Guidelines

- Test expected behavior.
- Test important edge cases.
- Test invalid inputs when relevant.
- Test error handling when relevant.
- Keep tests isolated and deterministic.
- Avoid unnecessary setup and boilerplate.

Example:

```dart
import 'package:flutter_test/flutter_test.dart';

void main() {
  group('Validator', () {
    test('returns error for empty email', () {
      expect(Validator.email(''), 'Email is required');
    });

    test('returns error for invalid email', () {
      expect(Validator.email('invalid'), 'Invalid email format');
    });

    test('returns null for valid email', () {
      expect(Validator.email('test@example.com'), isNull);
    });
  });
}
```

Adapt examples to the actual project implementation.

Do not create a new Validator class just to match this example.

## 3. Widget Testing

Use widget tests to verify:

- Widget rendering
- User interactions
- Navigation behavior when testable
- Form validation
- Loading states
- Error states
- Empty states
- Provider-dependent UI
- Responsive behavior when relevant

### Guidelines

- Use `pumpWidget()` to render widgets.
- Use `pump()` for state updates.
- Use `pumpAndSettle()` when animations and asynchronous operations complete normally.
- Avoid unnecessary delays.
- Prefer finding widgets by keys, text, or semantic properties.
- Verify behavior instead of implementation details whenever possible.

Example:

```dart
testWidgets('button interaction updates UI', (tester) async {
  await tester.pumpWidget(
    const MaterialApp(
      home: CounterScreen(),
    ),
  );

  expect(find.text('0'), findsOneWidget);

  await tester.tap(find.byIcon(Icons.add));
  await tester.pump();

  expect(find.text('1'), findsOneWidget);
});
```

## 4. Testing with Riverpod 3.x

Use `ProviderScope` to test provider-dependent widgets.

### Guidelines

- Override only the providers required by the test.
- Use the project's existing provider architecture.
- Prefer the appropriate provider override mechanism supported by Riverpod 3.x.
- Test loading, success, and error states when applicable.
- Keep test provider overrides isolated.
- Avoid unnecessary production code modifications solely to make tests easier.

Example:

```dart
testWidgets('displays user name', (tester) async {
  await tester.pumpWidget(
    ProviderScope(
      overrides: [
        userProvider.overrideWith(
          (ref) async => User(name: 'Test User'),
        ),
      ],
      child: const MaterialApp(
        home: UserScreen(),
      ),
    ),
  );

  await tester.pump();

  expect(find.text('Test User'), findsOneWidget);
});
```

Adapt provider overrides to the actual provider type and implementation.

### AsyncValue Testing

Verify relevant states when applicable:

- `AsyncLoading`
- `AsyncData`
- `AsyncError`

Do not write separate tests for all states when they are irrelevant to the requested change.

## 5. Mocking with Mocktail

Use Mocktail when external dependencies need to be isolated.

Typical use cases:

- API clients
- Repositories
- Services
- External dependencies
- Complex dependency interactions

### Guidelines

- Reuse existing mocks and test utilities.
- Create mocks only when necessary.
- Use `Mock` and `Fake` appropriately.
- Register fallback values only when required.
- Verify important interactions.
- Avoid mocking simple objects unnecessarily.
- Do not mock the entire application architecture.

Example:

```dart
class MockApiService extends Mock implements ApiService {}

void main() {
  late MockApiService mockApi;

  setUp(() {
    mockApi = MockApiService();
  });

  test('fetches user from API', () async {
    when(() => mockApi.getUser(any()))
        .thenAnswer((_) async => User(name: 'Test'));

    final repository = UserRepository(api: mockApi);

    final user = await repository.getUser('123');

    expect(user.name, 'Test');

    verify(() => mockApi.getUser('123')).called(1);
  });
}
```

Use the project's actual interfaces and dependency injection patterns.

## 6. Integration Testing

Use integration tests when verifying complete application workflows.

Examples:

- Login
- Registration
- Navigation
- Checkout
- API-driven workflows
- Multi-screen user interactions

### Guidelines

- Use `integration_test` only when necessary.
- Test realistic user behavior.
- Keep workflows deterministic.
- Use appropriate test environments.
- Avoid real production services.
- Use test accounts or mocked backend responses when appropriate.
- Avoid fragile selectors.
- Ensure the test does not depend on uncontrolled external conditions.

Example:

```dart
testWidgets('complete login flow', (tester) async {
  app.main();

  await tester.pumpAndSettle();

  await tester.tap(find.text('Login'));
  await tester.pumpAndSettle();

  await tester.enterText(
    find.byKey(const Key('email_field')),
    'test@example.com',
  );

  await tester.enterText(
    find.byKey(const Key('password_field')),
    'password123',
  );

  await tester.tap(find.text('Sign In'));
  await tester.pumpAndSettle();

  expect(find.text('Welcome'), findsOneWidget);
});
```

Adapt the workflow to the actual application.

## 7. Golden Tests

Use golden tests to verify visual consistency when visual regression testing is required.

### Guidelines

- Use golden tests for important reusable components or screens.
- Maintain consistent test environments.
- Avoid unnecessary golden files.
- Update golden files only when the visual change is intentional.
- Review visual changes before accepting updated goldens.

Example:

```dart
testWidgets('matches golden', (tester) async {
  await tester.pumpWidget(
    const MaterialApp(
      home: MyWidget(),
    ),
  );

  await expectLater(
    find.byType(MyWidget),
    matchesGoldenFile('goldens/my_widget.png'),
  );
});
```

Do not introduce golden testing infrastructure into projects that do not need it.

## 8. Test Helpers

Create shared test helpers only when repeated test setup justifies them.

Examples:

- `pumpApp`
- Shared ProviderScope setup
- Test fixtures
- Common mock factories

Guidelines:

- Reuse existing test helpers.
- Avoid creating abstractions for one-time test setup.
- Keep helpers simple.
- Do not introduce test utilities that obscure the actual test behavior.

## 9. Existing Project Workflow

Before writing or modifying tests:

1. Inspect the existing test structure.
2. Review the implementation being tested.
3. Check existing mocks, fixtures, and test helpers.
4. Identify the appropriate test type.
5. Write only the tests necessary for the requested change.
6. Run the relevant tests.
7. Fix failures caused by the changes.
8. Report the test results accurately.

Do not rewrite unrelated tests.

Do not modify production code merely to satisfy an incorrect test.

## 10. Test Quality Requirements

Tests should:

- Be deterministic.
- Be independent.
- Have clear names.
- Verify meaningful behavior.
- Avoid unnecessary assertions.
- Avoid excessive mocking.
- Avoid fragile implementation-dependent expectations.
- Be maintainable and readable.

Never claim a test passed unless it was actually executed successfully.

If tests cannot be executed, clearly report that they were not run.

## 11. Strict Code Generation Rules

- Write only the code necessary to fulfill the user's explicit request.
- Do not generate unnecessary, redundant, or speculative code.
- Do not create files, folders, classes, functions, widgets, providers, mocks, fixtures, or abstractions unless required.
- Always inspect existing code before creating new implementations.
- Reuse existing test utilities, mocks, fixtures, and architecture.
- Do not add functionality that was not requested.
- Do not implement hypothetical future requirements.
- Do not introduce unnecessary dependencies or packages.
- Avoid overengineering and excessive abstraction.
- Do not duplicate existing functionality.
- Keep implementations minimal, clean, readable, and maintainable.
- Modify only the files necessary for the requested task.
- If the requested functionality can be tested with a small test, do not create a large testing framework.
- Prioritize the simplest correct test that verifies the requested behavior.

## Final Requirement

Follow the project's existing architecture, Flutter stable APIs, Riverpod 3.x Stable conventions, and the user's explicit requirements.

**Do not write unnecessary code or tests. Test only what is relevant and required.**