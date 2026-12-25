# Flutter Skills for Gemini

A curated, open-source collection of **16 production-ready custom skills** and architectural rules for **Google Gemini** to build, refactor, debug, and maintain modern **Flutter** applications.

Enforces **Feature-First Clean Architecture**, **Riverpod 3.x Stable**, **GoRouter**, **Dio**, **Material 3**, and **non-generic modern UI craft**.

---

## Included Skills (16)

| Skill | Description |
|---|---|
| [`flutter-project-architecture`](./flutter-project-architecture/SKILL.md) | Feature-First Clean Architecture blueprint, folder structure, DI, and entry points. |
| [`flutter-clean-ui`](./flutter-clean-ui/SKILL.md) | Composable widgets, responsive layouts, design tokens, and modern anti-generic UI rules. |
| [`flutter-theming-design`](./flutter-theming-design/SKILL.md) | Material 3 `ColorScheme.fromSeed`, light/dark themes, `ThemeExtension`, and clean component styling. |
| [`flutter-animations`](./flutter-animations/SKILL.md) | Implicit/explicit animations, modern micro-interactions, motion curves, Hero, and reduced motion. |
| [`flutter-riverpod-rules`](./flutter-riverpod-rules/SKILL.md) | Riverpod 3.x Stable guidelines for `Notifier`, `AsyncNotifier`, `AsyncValue`, and selective rebuilds. |
| [`flutter-routing-navigation`](./flutter-routing-navigation/SKILL.md) | Centralized GoRouter setup, type-safe routes, auth guards, `StatefulShellRoute`, and deep linking. |
| [`flutter-dio-networking`](./flutter-dio-networking/SKILL.md) | Centralized Dio client, models/entities, repository pattern, interceptors, and error handling. |
| [`flutter-auth-security`](./flutter-auth-security/SKILL.md) | Secure JWT storage, Dio `QueuedInterceptor` token refresh, `envied`, biometrics, and obfuscation. |
| [`flutter-local-storage`](./flutter-local-storage/SKILL.md) | `SharedPreferencesAsync`, `flutter_secure_storage`, Hive CE, Drift, and offline caching rules. |
| [`flutter-forms-validation`](./flutter-forms-validation/SKILL.md) | Controller/FocusNode lifecycle, composable validators, server-side errors, and multi-step forms. |
| [`flutter-localization-a11y`](./flutter-localization-a11y/SKILL.md) | ARB localization (`intl`), dynamic locale switching, RTL layouts, and WCAG accessibility. |
| [`flutter-performance-optimization`](./flutter-performance-optimization/SKILL.md) | Profiling, rebuild isolation, list/image optimization, Isolates, and memory management. |
| [`flutter-testing-strategies`](./flutter-testing-strategies/SKILL.md) | Unit, widget, Riverpod provider, integration, golden tests, and Mocktail best practices. |
| [`flutter-flavors-cicd`](./flutter-flavors-cicd/SKILL.md) | `dev`/`staging`/`prod` flavors, `--dart-define-from-file`, GitHub Actions CI, and store releases. |
| [`flutter-platform-channels`](./flutter-platform-channels/SKILL.md) | Type-safe Pigeon interop, `MethodChannel`, `EventChannel`, native threading (Kotlin/Swift). |
| [`flutter-error-troubleshooter`](./flutter-error-troubleshooter/SKILL.md) | Structured root-cause diagnosis and fixes for Flutter, Dart, Gradle, and Android Studio errors. |

---

## How to Use

### Option 1: Use with Gemini Skills / Custom Agents
1. Clone or download this repository:
   ```bash
   git clone https://github.com/https:/github.com/khannipu-bd/flutter-skills.git
   ```
2. Copy the skill directories into your IDE or agent skills location:
   - **Android Studio (Windows)**: `C:\Users\<username>\.android-studio\skills\`
   - **Android Studio (Mac/Linux)**: `~/.android-studio/skills/`

### Option 2: Copy-Paste into Prompts
Copy the content of any specific `SKILL.md` file into your Gemini chat or system instructions whenever starting a relevant Flutter task.

---

## License

This repository is licensed under the **[MIT License](./LICENSE)**. Free for personal and commercial use.
