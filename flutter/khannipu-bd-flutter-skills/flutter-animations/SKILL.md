---
name: flutter-animations
description: Flutter animation guidelines covering implicit and explicit animations, modern micro-interactions, motion curves, AnimationController lifecycle, Hero transitions, GoRouter transitions, animation performance, and accessibility. Use when implementing, modifying, or reviewing animations in Flutter applications.
---

# Flutter Animations

Implement smooth, maintainable, performant, and accessible animations using Flutter Stable APIs.

Prefer simple built-in animation solutions over unnecessary custom animation implementations.

## 1. Implicit Animations

Prefer implicit animation widgets for simple property transitions that do not require manual animation controllers.

| Widget | Use Case |
|---|---|
| `AnimatedContainer` | Size, color, padding, decoration |
| `AnimatedOpacity` | Opacity transitions |
| `AnimatedSwitcher` | Transition between different widgets |
| `AnimatedScale` | Scale transitions |
| `AnimatedSlide` | Position transitions |
| `AnimatedAlign` | Alignment transitions |
| `AnimatedPadding` | Padding transitions |
| `AnimatedPositioned` | Position changes inside Stack |

### Guidelines

- Prefer implicit animations for simple state changes.
- Use appropriate animation durations.
- Choose suitable curves.
- Avoid unnecessary animation complexity.
- Use stable keys with `AnimatedSwitcher` when transitioning between different widget instances.
- Keep animations consistent with the existing application design.

### Example

```dart
AnimatedSwitcher(
  duration: const Duration(milliseconds: 250),
  switchInCurve: Curves.easeOutCubic,
  switchOutCurve: Curves.easeInCubic,
  child: isVerified
      ? const Icon(
          Icons.check,
          key: ValueKey('verified'),
        )
      : const Icon(
          Icons.close,
          key: ValueKey('unverified'),
        ),
);
```

Use custom transition builders only when the requested visual effect requires them.

## 2. Modern Motion Craft & Micro-Interactions

Make animations feel crisp, tactile, and intentional rather than sluggish or robotic.

### Duration & Curve Standards

- **Micro-interactions** (taps, toggles, icon swaps): 150ms–200ms with `Curves.easeOutCubic`.
- **Standard UI transitions** (cards, dialogs, sheets): 250ms–300ms with `Curves.fastOutSlowIn` or `Curves.easeOutCubic`.
- **Page / complex transitions**: 300ms–400ms max. Avoid sluggish durations (500ms+) for routine UI feedback.

### Anti-Generic Motion Rules

- **No `Curves.linear` for UI movement**: Reserve `Curves.linear` strictly for continuous loops (e.g., progress indicators or shimmer sweeps).
- **No cartoonish curves in professional apps**: Avoid `Curves.bounceOut` or `Curves.elasticOut` unless explicitly building playful/gamified UI.
- **Tactile press feedback**: When building custom interactive cards or buttons, prefer a subtle press scale (0.96–0.98) using `AnimatedScale` over flat, unresponsive taps.
- **Subtle entrance animations**: For list or card reveals, pair a short fade with a slight upward slide (`Offset(0, 0.05)` to `Offset.zero`). Cap stagger delays so long lists never feel delayed.
- **Smooth loading transitions**: Transition smoothly from shimmer/skeleton placeholders to loaded content using `AnimatedSwitcher` instead of abrupt UI jumps.

## 3. Explicit Animations

Use explicit animations when animation behavior requires direct control.

### Appropriate Use Cases

- Repeating animations
- Gesture-driven animations
- Multi-step animations
- Complex animation sequences
- Custom animation timing
- Animations requiring precise controller management

### Guidelines

- Use `AnimationController` only when necessary.
- Use the appropriate ticker provider mixin (`SingleTickerProviderStateMixin` or `TickerProviderStateMixin`).
- Dispose every controller properly.
- Prefer `AnimatedBuilder` or `AnimatedWidget` for animation-driven rendering.
- Avoid unnecessary `setState()` calls during animation frames.

### Example Pattern

```dart
class AnimatedWidgetExample extends StatefulWidget {
  const AnimatedWidgetExample({super.key});

  @override
  State<AnimatedWidgetExample> createState() => _AnimatedWidgetExampleState();
}

class _AnimatedWidgetExampleState extends State<AnimatedWidgetExample>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      duration: const Duration(milliseconds: 300),
      vsync: this,
    );
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: _controller,
      builder: (context, child) {
        return Opacity(
          opacity: _controller.value,
          child: child,
        );
      },
      child: const Icon(Icons.star),
    );
  }
}
```

## 4. AnimatedBuilder Optimization

Use `AnimatedBuilder` when a widget depends on an animation and needs controlled rebuilding.

### Guidelines

- Pass static widgets through the `child` parameter.
- Avoid rebuilding expensive widget subtrees on every animation frame.
- Keep the builder focused on the animated properties.

### Example

```dart
AnimatedBuilder(
  animation: animation,
  child: const ExpensiveWidget(),
  builder: (context, child) {
    return Transform.scale(
      scale: animation.value,
      child: child,
    );
  },
);
```

## 5. Hero Animations

Use `Hero` for meaningful shared-element transitions between routes.

### Guidelines

- Use unique and stable `Hero` tags.
- Ensure source and destination widgets use matching tags.
- Avoid duplicate `Hero` tags within the same route.
- Keep `Hero` transitions visually consistent.

### Example

```dart
Hero(
  tag: 'product-image-${product.id}',
  child: Image.network(
    product.imageUrl,
    fit: BoxFit.cover,
  ),
);
```

## 6. GoRouter Page Transitions

Use GoRouter's supported page transition APIs when custom route animations are required.

### Example

```dart
GoRoute(
  path: '/details/:id',
  pageBuilder: (context, state) {
    return CustomTransitionPage(
      key: state.pageKey,
      child: DetailsScreen(
        id: state.pathParameters['id']!,
      ),
      transitionsBuilder: (context, animation, secondaryAnimation, child) {
        return FadeTransition(
          opacity: CurvedAnimation(
            parent: animation,
            curve: Curves.easeOutCubic,
          ),
          child: child,
        );
      },
    );
  },
);
```

## 7. Gesture-Driven Animations

For animations driven by user interaction:

- Use appropriate gesture callbacks.
- Handle gesture cancellation.
- Ensure animations return to their expected state.
- Respect accessibility requirements.

## 8. Animation Performance

- Keep animation-driven rebuilds localized.
- Reuse static widget subtrees using the `child` parameter.
- Avoid expensive operations inside animation builders.
- Prefer transform and opacity animations over layout changes.

## 9. Accessibility & Reduced Motion

- Check `MediaQuery.disableAnimationsOf(context)` when implementing animations.
- Provide a clear, non-animated experience when reduced motion is requested.

```dart
final disableAnimations = MediaQuery.disableAnimationsOf(context);
```

## 10. Animation Lifecycle & Memory Management

- Dispose every `AnimationController`.
- Dispose controllers before calling `super.dispose()`.
- Cancel animation-related subscriptions when necessary.
- Never call `setState()` inside an animation controller listener merely to rebuild the widget. Use `AnimatedBuilder`.

## 11. Final Requirement

Use Flutter Stable animation APIs and follow the existing project architecture. Animations must improve the user experience without compromising performance, accessibility, maintainability, or existing functionality.
