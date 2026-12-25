---
name: flutter-performance-optimization
description: Flutter performance optimization guidelines covering profiling, widget rebuilds, Riverpod selective watching, list and image optimization, Isolates, animation performance, and memory management. Use when investigating or improving Flutter application performance.
---

# Flutter Performance Optimization

Optimize Flutter applications for smooth rendering, efficient resource usage, responsive UI, and maintainable code.

Prioritize measured performance problems over speculative optimizations.

## 1. Performance Profiling

Use profiling tools to identify actual performance bottlenecks before making optimization changes.

### Commands

```bash
flutter run --profile
flutter analyze
flutter build apk --release
flutter build ios --release
```

- Use Profile mode for performance measurements.
- Use DevTools to inspect CPU, memory, rendering, and widget rebuilds.
- Use Release mode when evaluating real-world performance.
- Do not rely on Debug mode for final performance conclusions.

### Rules

- Identify the actual bottleneck before optimizing.
- Avoid speculative performance changes.
- Do not optimize code that has no meaningful performance impact.
- Preserve existing functionality and UI behavior.

## 2. Widget Rebuild Optimization

Use `const` constructors wherever widgets and their properties are compile-time constants.

- Prefer `const` widgets when possible.
- Extract reusable or complex widgets when it improves rebuild isolation or readability.
- Avoid unnecessary widget rebuilds.
- Keep frequently changing state localized.
- Do not unnecessarily rebuild entire screens for small state changes.

Example:

```dart
class MyScreen extends StatelessWidget {
  const MyScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return const Column(
      children: [
        Header(),
        Description(),
      ],
    );
  }
}
```

Do not extract widgets into separate classes solely to reduce rebuilds unless it provides a meaningful benefit.

## 3. Riverpod Selective Watching

Use Riverpod 3.x Stable efficiently.

- Prefer `ref.watch()` for reactive dependencies.
- Use `.select()` when a widget only depends on a specific property of a larger state.
- Keep provider dependencies focused.
- Avoid watching entire objects when only one property is needed.
- Use `ref.read()` for one-time reads and event handlers when appropriate.
- Avoid unnecessary provider subscriptions.

Example:

```dart
final avatarUrl = ref.watch(
  userProvider.select((user) => user.avatarUrl),
);
```

Only use selective watching when it provides a meaningful reduction in rebuilds.

Do not add unnecessary providers or state abstractions for performance optimization.

## 4. List Optimization

For large or potentially large lists:

- Prefer `ListView.builder`.
- Prefer `ListView.separated` when separators are needed.
- Use stable keys when necessary to preserve item identity.
- Use `itemExtent` or `prototypeItem` when item dimensions are predictable.
- Avoid eagerly building large collections.
- Avoid expensive computations inside `itemBuilder`.
- Reuse existing item widgets.

Example:

```dart
ListView.builder(
  itemCount: items.length,
  itemBuilder: (context, index) {
    final item = items[index];

    return ItemWidget(
      key: ValueKey(item.id),
      item: item,
    );
  },
);
```

Use `itemExtent` only when items have a fixed height.

Do not add unnecessary keys or fixed dimensions when they do not improve the implementation.

## 5. Image Optimization

Optimize image loading and memory usage.

- Use appropriately sized images.
- Avoid loading unnecessarily large images into memory.
- Use image resizing when appropriate.
- Reuse the project's existing image caching solution.
- Provide loading and error states when required.
- Avoid unnecessary image decoding and repeated loading.

Example:

```dart
Image.network(
  url,
  cacheWidth: 400,
  cacheHeight: 400,
);
```

Use `cached_network_image` only when the project already uses it or caching functionality is actually required.

Do not introduce new image packages unnecessarily.

## 6. Heavy Computation & Isolates

Use background Isolates for computationally expensive operations that could block the UI thread.

Potential use cases:

- Large JSON parsing
- Complex data transformations
- CPU-intensive calculations
- Large file processing

Use modern Dart APIs such as `Isolate.run()` when appropriate.

Example:

```dart
final result = await Isolate.run(() {
  return performHeavyComputation();
});
```

### Rules

- Do not use Isolates for simple or lightweight operations.
- Consider the overhead of spawning an Isolate.
- Keep UI-related work on the main isolate.
- Use Isolates only when computation is sufficiently expensive to justify them.
- Prefer the simplest solution for the actual workload.

## 7. Repaint Optimization

Use `RepaintBoundary` when isolating expensive repainting widgets provides a measurable or meaningful benefit.

Potential use cases:

- Complex animations
- Frequently updating visual components
- Custom painters
- Independently repainting sections of the UI

Example:

```dart
RepaintBoundary(
  child: ComplexWidget(),
);
```

### Rules

- Do not wrap every widget in `RepaintBoundary`.
- Avoid unnecessary layers and memory overhead.
- Use profiling tools to identify repaint issues when possible.

## 8. Animation Optimization

Use efficient animation patterns.

- Prefer `AnimatedBuilder` for animations requiring explicit animation controllers.
- Pass static widgets through the `child` parameter when possible.
- Avoid rebuilding expensive static content on every animation frame.
- Keep animation effects smooth and localized.
- Dispose animation controllers correctly.

Example:

```dart
AnimatedBuilder(
  animation: controller,
  child: const ExpensiveWidget(),
  builder: (context, child) {
    return Transform.rotate(
      angle: controller.value * 2 * pi,
      child: child,
    );
  },
);
```

Use implicit animations when they adequately satisfy the requirements.

Do not introduce complex animation infrastructure for simple transitions.

## 9. Memory Management

Prevent memory leaks and unnecessary resource retention.

### StatefulWidget

Dispose resources owned by a widget:

- AnimationController
- TextEditingController
- ScrollController
- FocusNode
- StreamSubscription
- Other disposable resources

Example:

```dart
@override
void dispose() {
  controller.dispose();
  subscription.cancel();
  super.dispose();
}
```

Dispose only resources owned by the widget.

### Riverpod

Use `ref.onDispose()` for provider-owned resources that require cleanup.

Examples:

- Timers
- Stream subscriptions
- Request cancellation tokens
- Controllers created within providers

Example:

```dart
final cancelToken = CancelToken();

ref.onDispose(() {
  cancelToken.cancel();
});
```

### Rules

- Avoid unnecessary long-lived references.
- Cancel subscriptions when no longer needed.
- Prevent duplicate listeners.
- Avoid retaining large objects unnecessarily.
- Follow the lifecycle of the existing architecture.

## 10. Performance Checklist

| Problem | Recommended Approach |
|---|---|
| Unnecessary rebuilds | `const`, localized state, selective `ref.watch` |
| Large lists | Lazy builders, stable keys, predictable item dimensions |
| Large images | Appropriate image dimensions and caching |
| Heavy computation | Background Isolates when justified |
| Animation jank | Localized animations, `AnimatedBuilder`, static child |
| Excessive repainting | Profile and use `RepaintBoundary` selectively |
| Memory leaks | Proper disposal and `ref.onDispose` |
| Slow startup | Profile initialization and defer unnecessary work |
| Excessive API calls | Reuse existing caching and request management |

## 11. Existing Project Workflow

Before optimizing:

1. Inspect the relevant code.
2. Understand the existing architecture and state management.
3. Identify the actual performance issue.
4. Determine whether the proposed optimization is necessary.
5. Make the smallest meaningful change.
6. Run relevant tests and analysis.
7. Verify that functionality remains unchanged.

Do not rewrite entire screens or architecture to solve a small performance issue.

## 12. Strict Code Generation Rules

- Write only the code necessary to fulfill the user's explicit request.
- Do not generate unnecessary, redundant, or speculative code.
- Do not create files, folders, classes, functions, widgets, providers, services, or abstractions unless required.
- Always inspect existing code before creating new implementations.
- Reuse existing utilities, widgets, providers, services, and architecture.
- Do not add functionality that was not requested.
- Do not implement hypothetical future requirements.
- Do not introduce unnecessary dependencies or packages.
- Avoid overengineering and excessive abstraction.
- Do not duplicate existing functionality.
- Keep implementations minimal, clean, readable, and maintainable.
- Modify only the files necessary for the requested task.
- Do not apply optimizations without a reasonable justification.
- Prioritize the simplest correct solution that addresses the actual problem.

## Final Requirement

Performance optimization must improve actual application performance without sacrificing functionality, readability, maintainability, or architectural consistency.

**Never write unnecessary code or perform speculative optimization.**