---
name: flutter-routing-navigation
description: >
  Use this skill when implementing, configuring, refactoring, reviewing, or debugging
  routing and navigation in Flutter applications using GoRouter, Riverpod 3.x, and
  Feature-First Clean Architecture. Enforces centralized router configuration, type-safe
  routes and parameters, auth guards with clean reactivity, nested StatefulShellRoute navigation,
  deep linking, custom 404 error handling, and routing best practices.
---

# Flutter Routing & Navigation (GoRouter + Riverpod 3.x) — Development Skill

## Purpose

This skill defines the mandatory standards and architecture for routing and navigation in Flutter applications using **GoRouter**, **Riverpod 3.x**, and **Feature-First Clean Architecture**.

Follow these instructions whenever creating, modifying, or refactoring application routes, navigation flows, auth guards, nested shell layouts, deep links, or error screens.

---

## 1. Feature-First Directory Structure for Routes

Centralize router configuration and route definitions inside `lib/core/routing/`. Place screen implementations inside their respective feature presentation layers.

```text
lib/
├── core/
│   └── routing/
│       ├── app_router.dart          # Central goRouterProvider configuration
│       ├── app_routes.dart          # Route paths, names, and typed parameter helpers
│       └── router_notifier.dart     # Listenable bridge for auth state changes
│
└── features/
    ├── auth/
    │   └── presentation/
    │       ├── providers/
    │       │   └── auth_provider.dart
    │       └── screens/
    │           ├── login_screen.dart
    │           └── splash_screen.dart
    │
    ├── home/
    │   └── presentation/
    │       └── screens/
    │           └── home_screen.dart
    │
    ├── product/
    │   └── presentation/
    │       └── screens/
    │           ├── product_list_screen.dart
    │           └── product_detail_screen.dart
    │
    └── navigation/
        └── presentation/
            └── screens/
                ├── main_shell_screen.dart
                └── not_found_screen.dart
```

### Key Responsibilities

- **`app_routes.dart`**: Declares static route names, path constants, and helper extensions for parameter parsing.
- **`router_notifier.dart`**: Converts Riverpod auth state changes into a `Listenable` for `GoRouter.refreshListenable`.
- **`app_router.dart`**: Defines `goRouterProvider`, configures `GoRouter`, handles auth redirects, shell routes, and 404 error screens.
- **Feature Presentation Layers**: Render screens and trigger navigation using type-safe route names.

---

## 2. Type-Safe Route Definitions and Parameter Passing

Never hardcode path strings or route names inside UI widgets. Define all route constants and navigation contracts in `AppRoutes`.

### Declaring Routes (`app_routes.dart`)

```dart
abstract class AppRoutes {
  // Splash & Auth
  static const splash = (name: 'splash', path: '/splash');
  static const login = (name: 'login', path: '/login');

  // Shell Tabs
  static const home = (name: 'home', path: '/home');
  static const products = (name: 'products', path: '/products');
  static const profile = (name: 'profile', path: '/profile');

  // Sub-routes & Parameterized Routes
  static const productDetail = (
    name: 'productDetail',
    path: '/products/:id',
  );
  static const editProfile = (
    name: 'editProfile',
    path: '/profile/edit',
  );
}
```

### Parameter Handling Rules

1. **Path Parameters (`:id`)**: Use for mandatory object identifiers (e.g., entity IDs).
2. **Query Parameters (`?filter=active`)**: Use for optional UI states, filters, sorting, or pagination.
3. **Extra Objects (`extra`)**: Use only for non-primitive complex objects when deep linking is not required. Always provide fallback or null checks when reading `extra`.

### Extracting Parameters from `GoRouterState`

```dart
// Path parameter extraction
GoRoute(
  path: AppRoutes.productDetail.path,
  name: AppRoutes.productDetail.name,
  builder: (context, state) {
    final productId = state.pathParameters['id']!;
    return ProductDetailScreen(productId: productId);
  },
),

// Query parameter extraction
GoRoute(
  path: AppRoutes.products.path,
  name: AppRoutes.products.name,
  builder: (context, state) {
    final filter = state.uri.queryParameters['filter'] ?? 'all';
    final page = int.tryParse(state.uri.queryParameters['page'] ?? '1') ?? 1;
    return ProductListScreen(filter: filter, page: page);
  },
),

// Extra object extraction
GoRoute(
  path: AppRoutes.editProfile.path,
  name: AppRoutes.editProfile.name,
  builder: (context, state) {
    final initialData = state.extra as UserProfileExtra?;
    return EditProfileScreen(initialData: initialData);
  },
),
```

### Triggering Navigation in Widgets

```dart
// Navigating with route names (Preferred)
context.goNamed(
  AppRoutes.productDetail.name,
  pathParameters: {'id': 'prod_123'},
  queryParameters: {'referrer': 'banner'},
);

// Pushing a screen onto the stack
context.pushNamed(
  AppRoutes.editProfile.name,
  extra: const UserProfileExtra(title: 'Edit Details'),
);
```

---

## 3. Router Listener & Auth State Bridge (`router_notifier.dart`)

To prevent re-instantiating `GoRouter` on every state update (which loses navigation history and causes UI glitches), bridge Riverpod state into a `Listenable` using `ref.listen`.

```dart
import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../features/auth/presentation/providers/auth_provider.dart';

final routerNotifierProvider = Provider<RouterNotifier>((ref) {
  return RouterNotifier(ref);
});

class RouterNotifier extends ChangeNotifier {
  RouterNotifier(this._ref) {
    // Listen to authentication state changes and notify GoRouter to evaluate redirects
    _ref.listen<AuthState>(
      authNotifierProvider,
      (previous, next) {
        if (previous?.status != next.status) {
          notifyListeners();
        }
      },
    );
  }

  final Ref _ref;

  AuthState get authState => _ref.read(authNotifierProvider);
}
```

---

## 4. Centralized Router Configuration (`app_router.dart`)

Declare `goRouterProvider` as a Riverpod provider. Ensure the `GoRouter` instance is initialized cleanly and registered with `MaterialApp.router`.

```dart
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import '../../features/auth/presentation/providers/auth_provider.dart';
import '../../features/auth/presentation/screens/login_screen.dart';
import '../../features/auth/presentation/screens/splash_screen.dart';
import '../../features/home/presentation/screens/home_screen.dart';
import '../../features/navigation/presentation/screens/main_shell_screen.dart';
import '../../features/navigation/presentation/screens/not_found_screen.dart';
import '../../features/product/presentation/screens/product_detail_screen.dart';
import '../../features/product/presentation/screens/product_list_screen.dart';
import '../../features/profile/presentation/screens/profile_screen.dart';
import 'app_routes.dart';
import 'router_notifier.dart';

final rootNavigatorKey = GlobalKey<NavigatorState>(debugLabel: 'root');

final goRouterProvider = Provider<GoRouter>((ref) {
  final routerNotifier = ref.watch(routerNotifierProvider);

  return GoRouter(
    navigatorKey: rootNavigatorKey,
    initialLocation: AppRoutes.splash.path,
    refreshListenable: routerNotifier,
    debugLogDiagnostics: true,
    redirect: (BuildContext context, GoRouterState state) {
      final authState = routerNotifier.authState;
      final status = authState.status;

      final isSplash = state.matchedLocation == AppRoutes.splash.path;
      final isLoggingIn = state.matchedLocation == AppRoutes.login.path;

      // 1. Initial Loading / Splash handling
      if (status == AuthStatus.initial || status == AuthStatus.loading) {
        return isSplash ? null : AppRoutes.splash.path;
      }

      // 2. Unauthenticated user handling
      if (status == AuthStatus.unauthenticated) {
        if (isLoggingIn) return null;
        // Preserve intended target for post-login redirect
        final from = state.matchedLocation;
        if (from != AppRoutes.splash.path && from != AppRoutes.home.path) {
          return '${AppRoutes.login.path}?from=${Uri.encodeComponent(from)}';
        }
        return AppRoutes.login.path;
      }

      // 3. Authenticated user handling
      if (status == AuthStatus.authenticated) {
        if (isSplash || isLoggingIn) {
          final fromQuery = state.uri.queryParameters['from'];
          if (fromQuery != null && fromQuery.isNotEmpty) {
            return Uri.decodeComponent(fromQuery);
          }
          return AppRoutes.home.path;
        }
      }

      // No redirect required
      return null;
    },
    routes: [
      GoRoute(
        path: AppRoutes.splash.path,
        name: AppRoutes.splash.name,
        builder: (context, state) => const SplashScreen(),
      ),
      GoRoute(
        path: AppRoutes.login.path,
        name: AppRoutes.login.name,
        builder: (context, state) => const LoginScreen(),
      ),
      // StatefulShellRoute for Bottom Navigation (See Section 5)
      _buildStatefulShellRoute(),
    ],
    errorBuilder: (context, state) => NotFoundScreen(
      error: state.error,
      uri: state.uri,
    ),
  );
});
```

### Wiring Up `MaterialApp.router` in `main.dart`

```dart
void main() {
  runApp(
    const ProviderScope(
      child: MyApp(),
    ),
  );
}

class MyApp extends ConsumerWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final router = ref.watch(goRouterProvider);

    return MaterialApp.router(
      routerConfig: router,
      title: 'Flutter App',
      theme: ThemeData.light(useMaterial3: true),
      darkTheme: ThemeData.dark(useMaterial3: true),
    );
  }
}
```

---

## 5. Nested Navigation using `StatefulShellRoute.indexedStack`

For bottom navigation bars or persistent drawers, use `StatefulShellRoute.indexedStack`. This maintains independent navigation history and UI state (such as scroll positions and form inputs) for each tab branch.

### Shell Route Configuration

```dart
StatefulShellRoute _buildStatefulShellRoute() {
  return StatefulShellRoute.indexedStack(
    builder: (context, state, navigationShell) {
      return MainShellScreen(navigationShell: navigationShell);
    },
    branches: [
      // Branch 1: Home Tab
      StatefulShellBranch(
        routes: [
          GoRoute(
            path: AppRoutes.home.path,
            name: AppRoutes.home.name,
            builder: (context, state) => const HomeScreen(),
          ),
        ],
      ),

      // Branch 2: Products Tab
      StatefulShellBranch(
        routes: [
          GoRoute(
            path: AppRoutes.products.path,
            name: AppRoutes.products.name,
            builder: (context, state) {
              final filter = state.uri.queryParameters['filter'] ?? 'all';
              return ProductListScreen(filter: filter);
            },
            routes: [
              // Child screen pushed inside Products Branch
              GoRoute(
                path: ':id', // Resolves to /products/:id
                name: AppRoutes.productDetail.name,
                builder: (context, state) {
                  final id = state.pathParameters['id']!;
                  return ProductDetailScreen(productId: id);
                },
              ),
            ],
          ),
        ],
      ),

      // Branch 3: Profile Tab
      StatefulShellBranch(
        routes: [
          GoRoute(
            path: AppRoutes.profile.path,
            name: AppRoutes.profile.name,
            builder: (context, state) => const ProfileScreen(),
            routes: [
              GoRoute(
                path: 'edit', // Resolves to /profile/edit
                name: AppRoutes.editProfile.name,
                builder: (context, state) => const EditProfileScreen(),
              ),
            ],
          ),
        ],
      ),
    ],
  );
}
```

### Implementing `MainShellScreen`

```dart
class MainShellScreen extends StatelessWidget {
  const MainShellScreen({
    super.key,
    required this.navigationShell,
  });

  final StatefulNavigationShell navigationShell;

  void _onTap(int index) {
    // Switch branch; tapping active tab resets branch to initial route
    navigationShell.goBranch(
      index,
      initialLocation: index == navigationShell.currentIndex,
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: navigationShell,
      bottomNavigationBar: NavigationBar(
        selectedIndex: navigationShell.currentIndex,
        onDestinationSelected: _onTap,
        destinations: const [
          NavigationDestination(
            icon: Icon(Icons.home_outlined),
            selectedIcon: Icon(Icons.home),
            label: 'Home',
          ),
          NavigationDestination(
            icon: Icon(Icons.shopping_bag_outlined),
            selectedIcon: Icon(Icons.shopping_bag),
            label: 'Products',
          ),
          NavigationDestination(
            icon: Icon(Icons.person_outline),
            selectedIcon: Icon(Icons.person),
            label: 'Profile',
          ),
        ],
      ),
    );
  }
}
```

---

## 6. Deep Linking Setup & Custom 404 Error Handling

### Deep Linking Configuration

GoRouter handles incoming URIs automatically when OS-level deep linking is configured.

#### Android (`android/app/src/main/AndroidManifest.xml`)

Add intent filters inside the main `<activity>`:

```xml
<intent-filter android:autoVerify="true">
    <action android:name="android.intent.action.VIEW" />
    <category android:name="android.intent.category.DEFAULT" />
    <category android:name="android.intent.category.BROWSABLE" />
    
    <data
        android:scheme="https"
        android:host="example.com" />
</intent-filter>
```

#### iOS (`ios/Runner/Runner.entitlements`)

Enable Associated Domains:

```xml
<key>com.apple.developer.associated-domains</key>
<array>
    <string>applinks:example.com</string>
</array>
```

### Custom 404 / Error Screen (`not_found_screen.dart`)

Always provide a user-friendly error screen for broken links or unhandled routes.

```dart
class NotFoundScreen extends StatelessWidget {
  const NotFoundScreen({
    super.key,
    this.error,
    this.uri,
  });

  final Exception? error;
  final Uri? uri;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);

    return Scaffold(
      appBar: AppBar(title: const Text('Page Not Found')),
      body: Center(
        child: Padding(
          padding: const EdgeInsets.all(24.0),
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(
              Icons.search_off_rounded,
              size: 72,
              color: theme.colorScheme.error,
            ),
            const SizedBox(height: 16),
            Text(
              '404 - Page Not Found',
              style: theme.textTheme.headlineMedium,
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 8),
            Text(
              uri != null
                  ? 'No route exists for "${uri!.path}".'
                  : 'The requested page could not be found.',
              style: theme.textTheme.bodyMedium,
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 24),
            ElevatedButton.icon(
              onPressed: () => context.goNamed(AppRoutes.home.name),
              icon: const Icon(Icons.home),
              label: const Text('Return to Home'),
            ),
          ],
        ),
      ),
    );
  }
}
```

---

## 7. Routing Anti-Patterns & Prohibited Code

| Anti-Pattern | Reason | Required Solution |
|---|---|---|
| **Mixing Navigator 1.0 with GoRouter** (`Navigator.push(context, ...)`) | Breaks declarative route stack, deep links, and browser URL sync. | Use `context.goNamed(...)` or `context.pushNamed(...)`. |
| **Hardcoding Route Strings** (`context.go('/products/123')`) | Prone to typos, refactoring errors, and broken links. | Use `AppRoutes.productDetail.name` with `pathParameters`. |
| **Instantiating `GoRouter` inside `build()`** | Re-creates router on every widget rebuild, resetting navigation state. | Wrap `GoRouter` in a Riverpod `Provider`. |
| **Re-instantiating `GoRouter` on Auth Change** | Clears route stack and destroys tab states. | Use `refreshListenable` with `RouterNotifier`. |
| **Passing Non-Serializable Objects via `extra` for Deep-Linked Routes** | Direct web or deep-link entry lacks `extra` data, causing crashes. | Use path parameters (`:id`) and fetch data from repository. |
| **Redirect Loop in Guards** (`/login` -> `/login`) | Causes stack overflow or freezing app execution. | Check `state.matchedLocation` before returning redirect path. |
| **Using `context.push` when replacing location** | Accumulates backstack unnecessarily. | Use `context.go` for tab switches and replaces; `context.push` only for temporary push overlays. |

### Imperative Dialog Exception

Imperative `showDialog`, `showModalBottomSheet`, or `showDatePicker` calls are allowed for ephemeral UI dialogs because they do not represent application page locations:

```dart
// Allowed for transient dialogs
showDialog<void>(
  context: context,
  builder: (context) => const ConfirmationDialog(),
);
```

---

## 8. Mandatory Agent Workflow

Before implementing or modifying routing in a project:

1. **Inspect Existing Routing**: Check if `app_router.dart` and `app_routes.dart` exist. Respect existing naming schemes.
2. **Review Dependencies**: Verify `go_router` and `flutter_riverpod` versions in `pubspec.yaml`.
3. **Add Route Constants**: Always declare new route names and paths in `AppRoutes` before adding GoRoutes.
4. **Implement Screens**: Ensure screen widgets accept primitive IDs or parameters required by GoRoute builders.
5. **Update Auth Redirects**: If adding a protected or public route, update the `redirect` logic in `goRouterProvider`.
6. **Verify Nested Navigation**: Ensure sub-routes within `StatefulShellRoute` specify relative or full paths correctly.
7. **Run Static Analysis**: Execute `flutter analyze` to ensure zero warnings or errors.

---

## 9. Final Checklist

Every routing implementation must:

- [ ] Centralize `GoRouter` configuration in a Riverpod `Provider`.
- [ ] Use `AppRoutes` for all route names and paths (no hardcoded strings in UI).
- [ ] Use `RouterNotifier` with `refreshListenable` for reactive auth updates.
- [ ] Prevent redirect loops in auth guard logic.
- [ ] Use `StatefulShellRoute.indexedStack` for bottom navigation tabs.
- [ ] Parse `pathParameters`, `queryParameters`, and `extra` cleanly with null safety.
- [ ] Provide custom 404 / `errorBuilder` screen handling.
- [ ] Avoid mixing `Navigator 1.0` with GoRouter.
- [ ] Maintain feature-first clean architecture boundary separation.
