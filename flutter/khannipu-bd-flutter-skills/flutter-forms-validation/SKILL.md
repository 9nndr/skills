---
name: flutter-forms-validation
description: >
  Use this skill when creating, refactoring, validating, or reviewing forms, input fields,
  and multi-step forms in Flutter apps using Material 3 and Riverpod 3.x. Enforces clean controller
  lifecycle management, composable validators, optimal keyboard and focus UX, server-side
  validation mapping, multi-step form state management, and form anti-patterns to avoid.
---

# Flutter Forms & Input Validation — Development Skill

## Purpose

This skill defines the mandatory standards and best practices for creating forms, validating user inputs, managing controller lifecycles, handling server-side field errors, and orchestrating multi-step form state in Flutter applications using **Material 3** and **Riverpod 3.x**.

Follow these instructions whenever implementing login screens, registration flows, checkout steppers, search filters, or complex data entry screens.

---

## 1. Controller & Form Lifecycle Management

Improper instantiation or disposal of `TextEditingController`, `FocusNode`, or `GlobalKey<FormState>` causes memory leaks, focus bugs, and unwanted widget rebuilds.

### Rules

1. **Stateful Lifetime**: Always instantiate controllers and focus nodes in `initState()`.
2. **Mandatory Disposal**: Always dispose of every `TextEditingController` and `FocusNode` in `dispose()`.
3. **Form Key Persistence**: Declare `final _formKey = GlobalKey<FormState>()` as a final instance variable in the `State` class. Never instantiate `GlobalKey<FormState>` inside a widget's `build()` method.

### Standard Form Template (`ConsumerStatefulWidget`)

```dart
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

class RegistrationForm extends ConsumerStatefulWidget {
  const RegistrationForm({super.key});

  @override
  ConsumerState<RegistrationForm> createState() => _RegistrationFormState();
}

class _RegistrationFormState extends ConsumerState<RegistrationForm> {
  final _formKey = GlobalKey<FormState>();

  late final TextEditingController _emailController;
  late final TextEditingController _passwordController;

  late final FocusNode _emailFocusNode;
  late final FocusNode _passwordFocusNode;

  bool _submittedOnce = false;

  @override
  void initState() {
    super.initState();
    _emailController = TextEditingController();
    _passwordController = TextEditingController();

    _emailFocusNode = FocusNode();
    _passwordFocusNode = FocusNode();
  }

  @override
  void dispose() {
    _emailController.dispose();
    _passwordController.dispose();

    _emailFocusNode.dispose();
    _passwordFocusNode.dispose();
    super.dispose();
  }

  void _submit() {
    setState(() => _submittedOnce = true);

    if (_formKey.currentState?.validate() ?? false) {
      // Process submission
    }
  }

  @override
  Widget build(BuildContext context) {
    return Form(
      key: _formKey,
      autovalidateMode: _submittedOnce
          ? AutovalidateMode.onUserInteraction
          : AutovalidateMode.disabled,
      child: Column(
        children: [
          TextFormField(
            controller: _emailController,
            focusNode: _emailFocusNode,
            textInputAction: TextInputAction.next,
            onFieldSubmitted: (_) {
              FocusScope.of(context).requestFocus(_passwordFocusNode);
            },
          ),
          TextFormField(
            controller: _passwordController,
            focusNode: _passwordFocusNode,
            textInputAction: TextInputAction.done,
            onFieldSubmitted: (_) => _submit(),
          ),
        ],
      ),
    );
  }
}
```

---

## 2. Reusable & Composable Validators (`AppValidators`)

Never inline complex validation regexes or duplicate validation logic across widgets. Centralize validation rules in `AppValidators`.

### Validator Utility Class (`app_validators.dart`)

```dart
typedef FormValidator = String? Function(String? value);

abstract class AppValidators {
  /// Chain multiple validators sequentially. Returns the first error message encountered.
  static FormValidator combine(List<FormValidator> validators) {
    return (value) {
      for (final validator in validators) {
        final error = validator(value);
        if (error != null) return error;
      }
      return null;
    };
  }

  /// Checks if value is not null or empty.
  static FormValidator required([String message = 'This field is required']) {
    return (value) {
      if (value == null || value.trim().isEmpty) {
        return message;
      }
      return null;
    };
  }

  /// Validates standard email address formats.
  static FormValidator email([String message = 'Enter a valid email address']) {
    final emailRegex = RegExp(r'^[\w-\.]+@([\w-]+\.)+[\w-]{2,4}$');
    return (value) {
      if (value == null || value.isEmpty) return null; // Let required() handle empty check
      if (!emailRegex.hasMatch(value.trim())) {
        return message;
      }
      return null;
    };
  }

  /// Validates password strength (length, uppercase, digit, special character).
  static FormValidator passwordStrength({
    int minLength = 8,
    String? message,
  }) {
    return (value) {
      if (value == null || value.isEmpty) return null;
      if (value.length < minLength) {
        return 'Password must be at least $minLength characters long';
      }
      if (!value.contains(RegExp(r'[A-Z]'))) {
        return 'Password must contain at least one uppercase letter';
      }
      if (!value.contains(RegExp(r'[0-9]'))) {
        return 'Password must contain at least one number';
      }
      if (!value.contains(RegExp(r'[!@#$%^&*(),.?":{}|<>]'))) {
        return 'Password must contain at least one special character';
      }
      return null;
    };
  }

  /// Validates matching confirmation passwords.
  static FormValidator matchPassword(
    String Function() getOriginalPassword, [
    String message = 'Passwords do not match',
  ]) {
    return (value) {
      if (value == null || value.isEmpty) return null;
      if (value != getOriginalPassword()) {
        return message;
      }
      return null;
    };
  }

  /// Validates phone number formats.
  static FormValidator phone([String message = 'Enter a valid phone number']) {
    final phoneRegex = RegExp(r'^\+?[0-9]{7,15}$');
    return (value) {
      if (value == null || value.isEmpty) return null;
      if (!phoneRegex.hasMatch(value.replaceAll(RegExp(r'[\s\-\(\)]'), ''))) {
        return message;
      }
      return null;
    };
  }
}
```

### Usage in Widgets

```dart
TextFormField(
  controller: _passwordController,
  obscureText: true,
  decoration: const InputDecoration(labelText: 'Password'),
  validator: AppValidators.combine([
    AppValidators.required('Password is required'),
    AppValidators.passwordStrength(),
  ]),
);

TextFormField(
  controller: _confirmPasswordController,
  obscureText: true,
  decoration: const InputDecoration(labelText: 'Confirm Password'),
  validator: AppValidators.combine([
    AppValidators.required('Please confirm your password'),
    AppValidators.matchPassword(() => _passwordController.text),
  ]),
);
```

---

## 3. Form UX Best Practices

### Keyboard & Focus UX

1. **Dismiss Keyboard on Tap Outside**: Wrap parent screen or scaffold body with `TapRegion` or `GestureDetector` that calls `FocusScope.of(context).unfocus()`.
2. **Text Input Actions**: Use `TextInputAction.next` for intermediate fields and `TextInputAction.done` for the final field.
3. **Autovalidate Mode**: Set `AutovalidateMode.disabled` initially. Enable `AutovalidateMode.onUserInteraction` only after the user attempts the first submission.

### Loading & Submit Button States

Always disable submit buttons while async submission is in progress (`onPressed: isLoading ? null : _submit`).

### Material 3 Form Implementation Example

```dart
class LoginFormScreen extends ConsumerStatefulWidget {
  const LoginFormScreen({super.key});

  @override
  ConsumerState<LoginFormScreen> createState() => _LoginFormScreenState();
}

class _LoginFormScreenState extends ConsumerState<LoginFormScreen> {
  final _formKey = GlobalKey<FormState>();
  late final TextEditingController _emailController;
  late final TextEditingController _passwordController;
  late final FocusNode _passwordFocusNode;

  bool _submittedOnce = false;

  @override
  void initState() {
    super.initState();
    _emailController = TextEditingController();
    _passwordController = TextEditingController();
    _passwordFocusNode = FocusNode();
  }

  @override
  void dispose() {
    _emailController.dispose();
    _passwordController.dispose();
    _passwordFocusNode.dispose();
    super.dispose();
  }

  void _handleSubmit() {
    setState(() => _submittedOnce = true);

    if (_formKey.currentState?.validate() ?? false) {
      FocusScope.of(context).unfocus(); // Dismiss keyboard
      // Trigger login action via Riverpod provider
    }
  }

  @override
  Widget build(BuildContext context) {
    final isLoading = ref.watch(loginControllerProvider).isLoading;

    return TapRegion(
      onTapOutside: (_) => FocusScope.of(context).unfocus(),
      child: Scaffold(
        appBar: AppBar(title: const Text('Sign In')),
        body: SingleChildScrollView(
          padding: const EdgeInsets.all(24.0),
          child: Form(
            key: _formKey,
            autovalidateMode: _submittedOnce
                ? AutovalidateMode.onUserInteraction
                : AutovalidateMode.disabled,
            child: Column(
              crossAxisAlignment: CrossAlignment.stretch,
              children: [
                TextFormField(
                  controller: _emailController,
                  keyboardType: TextInputType.emailAddress,
                  textInputAction: TextInputAction.next,
                  decoration: const InputDecoration(
                    labelText: 'Email Address',
                    prefixIcon: Icon(Icons.email_outlined),
                  ),
                  validator: AppValidators.combine([
                    AppValidators.required(),
                    AppValidators.email(),
                  ]),
                  onFieldSubmitted: (_) {
                    FocusScope.of(context).requestFocus(_passwordFocusNode);
                  },
                ),
                const SizedBox(height: 16),
                TextFormField(
                  controller: _passwordController,
                  focusNode: _passwordFocusNode,
                  obscureText: true,
                  textInputAction: TextInputAction.done,
                  decoration: const InputDecoration(
                    labelText: 'Password',
                    prefixIcon: Icon(Icons.lock_outlined),
                  ),
                  validator: AppValidators.required(),
                  onFieldSubmitted: (_) => isLoading ? null : _handleSubmit(),
                ),
                const SizedBox(height: 24),
                FilledButton(
                  onPressed: isLoading ? null : _handleSubmit,
                  child: isLoading
                      ? const SizedBox.square(
                          dimension: 20,
                          child: CircularProgressIndicator(strokeWidth: 2),
                        )
                      : const Text('Sign In'),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
```

---

## 4. Handling Server-Side Field Validation Errors

When backend APIs return `422 Unprocessable Entity` with field-specific error messages (e.g. `{"email": ["Email is already registered"]}`), pass errors down to the UI dynamically using Material 3 `forceErrorText`.

### Server Error Model & State

```dart
class FormFieldState {
  const FormFieldState({
    this.fieldErrors = const {},
    this.generalError,
  });

  final Map<String, String> fieldErrors;
  final String? generalError;

  String? getErrorFor(String fieldName) => fieldErrors[fieldName];
}
```

### Displaying Server Errors in `TextFormField`

```dart
class ServerValidatedForm extends ConsumerWidget {
  const ServerValidatedForm({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final formState = ref.watch(formControllerProvider);

    return Column(
      children: [
        if (formState.generalError != null)
          Card(
            color: Theme.of(context).colorScheme.errorContainer,
            child: Padding(
              padding: const EdgeInsets.all(12.0),
              child: Text(
                formState.generalError!,
                style: TextStyle(
                  color: Theme.of(context).colorScheme.onErrorContainer,
                ),
              ),
            ),
          ),
        TextFormField(
          decoration: InputDecoration(
            labelText: 'Email',
            // Display server-side field error if present
            forceErrorText: formState.getErrorFor('email'),
          ),
          onChanged: (_) {
            // Clear server error for field when user edits input
            ref.read(formControllerProvider.notifier).clearFieldError('email');
          },
        ),
      ],
    );
  }
}
```

---

## 5. Multi-Step Form State Management (Riverpod 3.x `Notifier`)

For multi-step steppers, wizards, or onboarding forms, manage state centrally with an immutable state model and Riverpod `Notifier`.

### 1. Multi-Step State Model (`checkout_form_state.dart`)

```dart
class CheckoutFormState {
  const CheckoutFormState({
    this.currentStep = 0,
    this.fullName = '',
    this.shippingAddress = '',
    this.cardNumber = '',
    this.isSubmitting = false,
  });

  final int currentStep;
  final String fullName;
  final String shippingAddress;
  final String cardNumber;
  final bool isSubmitting;

  CheckoutFormState copyWith({
    int? currentStep,
    String? fullName,
    String? shippingAddress,
    String? cardNumber,
    bool? isSubmitting,
  }) {
    return CheckoutFormState(
      currentStep: currentStep ?? this.currentStep,
      fullName: fullName ?? this.fullName,
      shippingAddress: shippingAddress ?? this.shippingAddress,
      cardNumber: cardNumber ?? this.cardNumber,
      isSubmitting: isSubmitting ?? this.isSubmitting,
    );
  }
}
```

### 2. Multi-Step Notifier (`checkout_form_notifier.dart`)

```dart
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'checkout_form_state.dart';

final checkoutFormNotifierProvider =
    NotifierProvider<CheckoutFormNotifier, CheckoutFormState>(
  CheckoutFormNotifier.new,
);

class CheckoutFormNotifier extends Notifier<CheckoutFormState> {
  @override
  CheckoutFormState build() => const CheckoutFormState();

  void setStep(int step) {
    state = state.copyWith(currentStep: step);
  }

  void nextStep() {
    state = state.copyWith(currentStep: state.currentStep + 1);
  }

  void previousStep() {
    if (state.currentStep > 0) {
      state = state.copyWith(currentStep: state.currentStep - 1);
    }
  }

  void savePersonalInfo({required String fullName}) {
    state = state.copyWith(fullName: fullName);
  }

  void saveShippingAddress({required String address}) {
    state = state.copyWith(shippingAddress: address);
  }

  Future<void> submitOrder() async {
    state = state.copyWith(isSubmitting: true);
    try {
      // Execute API repository call
      await Future<void>.delayed(const Duration(seconds: 2));
    } finally {
      state = state.copyWith(isSubmitting: false);
    }
  }
}
```

### 3. Multi-Step Stepper Widget

```dart
class CheckoutStepperScreen extends ConsumerWidget {
  const CheckoutStepperScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final state = ref.watch(checkoutFormNotifierProvider);
    final notifier = ref.read(checkoutFormNotifierProvider.notifier);

    return Scaffold(
      appBar: AppBar(title: const Text('Checkout Stepper')),
      body: Stepper(
        currentStep: state.currentStep,
        onStepContinue: () {
          if (state.currentStep < 2) {
            notifier.nextStep();
          } else {
            notifier.submitOrder();
          }
        },
        onStepCancel: notifier.previousStep,
        steps: [
          Step(
            title: const Text('Personal Details'),
            isActive: state.currentStep >= 0,
            content: TextFormField(
              initialValue: state.fullName,
              decoration: const InputDecoration(labelText: 'Full Name'),
              onChanged: (val) => notifier.savePersonalInfo(fullName: val),
            ),
          ),
          Step(
            title: const Text('Shipping Address'),
            isActive: state.currentStep >= 1,
            content: TextFormField(
              initialValue: state.shippingAddress,
              decoration: const InputDecoration(labelText: 'Address'),
              onChanged: (val) => notifier.saveShippingAddress(address: val),
            ),
          ),
          Step(
            title: const Text('Confirmation'),
            isActive: state.currentStep >= 2,
            content: Text('Submit order for ${state.fullName}?'),
          ),
        ],
      ),
    );
  }
}
```

---

## 6. Form Anti-Patterns & Prohibited Code

| Anti-Pattern | Why it's Harmful | Required Correct Approach |
|---|---|---|
| **Not Disposing Controllers/FocusNodes** | Causes memory leaks, widget crashes, and stray listeners. | Always call `.dispose()` inside `State.dispose()`. |
| **Instantiating `GlobalKey<FormState>` inside `build()`** | Re-creates key on every frame, clearing validation state. | Declare `final _formKey = GlobalKey<FormState>()` as a state field. |
| **Inlining Validation Regexes in Widgets** | Code duplication and unmaintainable validation logic. | Use centralized `AppValidators` utility functions. |
| **Enabling `AutovalidateMode.always` by default** | Shows red error text before the user even finishes typing. | Use `AutovalidateMode.disabled` initially; enable `onUserInteraction` post-submit. |
| **Leaving Keyboard Open on Screen Transition** | Keyboard obscures next screen UI or causes overflow errors. | Call `FocusScope.of(context).unfocus()` before submission/navigation. |
| **Mutating Multi-Step State Directly** | Breaks Riverpod reactivity and breaks undo/redo state tracking. | Use immutable state objects with `copyWith()`. |
| **Hardcoding Error Messages in Widgets** | Prevents localization (l10n) and clean theme styling. | Use validator function parameters or localized string helpers. |

---

## 7. Mandatory Agent Form Workflow

Before implementing or editing forms in a project:

1. **Verify State Container**: Determine if form is single-screen (`StatefulWidget`) or multi-step (`Riverpod Notifier`).
2. **Setup Controllers**: Declare controllers and focus nodes in `State`, initialize in `initState()`, dispose in `dispose()`.
3. **Use Centralized Validators**: Implement or re-use functions from `AppValidators`.
4. **Configure Keyboard UX**: Set `keyboardType`, `textInputAction`, and `onFieldSubmitted` callbacks for smooth field-to-field focus progression.
5. **Handle Keyboard Dismissal**: Wrap form layouts in `TapRegion` or `GestureDetector` to unfocus on tap outside.
6. **Wire Server Error Handling**: Bind `forceErrorText` or state error mappings to clear on user edit (`onChanged`).
7. **Run Static Analysis**: Execute `flutter analyze` to verify zero memory leak warnings or syntax issues.

---

## 8. Final Form Verification Checklist

- [ ] Every `TextEditingController` and `FocusNode` has a corresponding `.dispose()` call.
- [ ] `GlobalKey<FormState>` declared as `final` outside the `build()` method.
- [ ] Validators extracted into composable functions (`AppValidators.combine`).
- [ ] Form autovalidation disabled until first submit attempt (`AutovalidateMode.onUserInteraction`).
- [ ] Next/Done keyboard actions (`TextInputAction`) advance focus node or submit form.
- [ ] Keyboard unfocused automatically on tap outside or form submit.
- [ ] Submit button disabled while asynchronous submission is loading.
- [ ] Server-side field errors cleared when user edits field.
- [ ] Multi-step form state managed cleanly via immutable Riverpod `Notifier`.
