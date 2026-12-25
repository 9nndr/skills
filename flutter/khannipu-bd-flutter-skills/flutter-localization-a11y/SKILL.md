---
name: flutter-localization-a11y
description: >
  Use this skill when implementing internationalization (i10n), localization (l10n) with ARB files,
  dynamic locale switching, RTL layout support, and accessibility (a11y) standards including
  Semantics, touch targets, dynamic font scaling, and screen reader support in Flutter apps.
---

# Flutter Localization (l10n) & Accessibility (a11y) — Development Skill

## Purpose

This skill defines the mandatory standards and best practices for internationalizing, localizing, and building accessible Flutter applications using **`flutter_localizations`**, **`intl` (ARB files)**, **Riverpod 3.x**, and **Material 3**.

Follow these instructions whenever declaring user-facing strings, adding new languages, supporting Right-to-Left (RTL) locales, building accessible UI components, or supporting screen readers.

---

## 1. Localization Setup (`l10n.yaml` & ARB Files)

Centralize all user-facing strings in ARB files under `lib/l10n/`.

```text
lib/
├── l10n/
│   ├── app_en.arb           # Default English template
│   ├── app_es.arb           # Spanish translation
│   └── app_ar.arb           # Arabic translation (RTL)
│
└── core/
    └── localization/
        ├── l10n_extension.dart # BuildContext extension helper
        └── locale_provider.dart # Riverpod locale state notifier
```

### `l10n.yaml` Configuration

Place `l10n.yaml` in the project root directory:

```yaml
arb-dir: lib/l10n
template-arb-file: app_en.arb
output-localization-file: app_localizations.dart
nullable-getter: false
```

### ARB Translation Files Syntax

#### `lib/l10n/app_en.arb`

```json
{
  "@@locale": "en",
  "appTitle": "My Flutter App",
  "@appTitle": {
    "description": "The main title of the application"
  },
  "welcomeUser": "Welcome back, {name}!",
  "@welcomeUser": {
    "description": "Greeting message with user name",
    "placeholders": {
      "name": {
        "type": "String",
        "example": "Jane"
      }
    }
  },
  "itemCount": "{count, plural, =0{No items available} =1{1 item available} other{{count} items available}}",
  "@itemCount": {
    "description": "Pluralized item count message",
    "placeholders": {
      "count": {
        "type": "num",
        "format": "compact"
      }
    }
  },
  "totalPrice": "Total: {amount}",
  "@totalPrice": {
    "description": "Formatted total price with currency",
    "placeholders": {
      "amount": {
        "type": "double",
        "format": "currency",
        "optionalParameters": {
          "symbol": "$"
        }
      }
    }
  }
}
```

#### `lib/l10n/app_ar.arb` (Arabic - RTL)

```json
{
  "@@locale": "ar",
  "appTitle": "تطبيقي في فلاتر",
  "welcomeUser": "مرحباً بعودتك، {name}!",
  "itemCount": "{count, plural, =0{لا توجد عناصر} =1{عنصر واحد} =2{عنصران} few{{count} عناصر} many{{count} عنصراً} other{{count} عنصر}}",
  "totalPrice": "الإجمالي: {amount}"
}
```

### BuildContext Localization Extension (`l10n_extension.dart`)

```dart
import 'package:flutter/material.dart';
import 'package:flutter_gen/gen_l10n/app_localizations.dart';

extension LocalizedBuildContext on BuildContext {
  /// Convenient shortcut to access AppLocalizations
  AppLocalizations get l10n => AppLocalizations.of(this);
}
```

---

## 2. Dynamic Locale Switching & Persistence (Riverpod 3.x)

Manage language preferences centrally using Riverpod and persist user selection across app restarts.

### Locale Notifier Provider (`locale_provider.dart`)

```dart
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:shared_preferences/shared_preferences.dart';

final localeNotifierProvider =
    NotifierProvider<LocaleNotifier, Locale>(LocaleNotifier.new);

class LocaleNotifier extends Notifier<Locale> {
  static const _localeStorageKey = 'selected_user_locale';
  final _asyncStorage = SharedPreferencesAsync();

  @override
  Locale build() {
    _loadSavedLocale();
    return const Locale('en'); // Default initial locale
  }

  Future<void> _loadSavedLocale() async {
    final languageCode = await _asyncStorage.getString(_localeStorageKey);
    if (languageCode != null && languageCode.isNotEmpty) {
      state = Locale(languageCode);
    }
  }

  Future<void> setLocale(Locale newLocale) async {
    if (state == newLocale) return;
    state = newLocale;
    await _asyncStorage.setString(_localeStorageKey, newLocale.languageCode);
  }
}
```

### Registering Localizations in `main.dart`

```dart
import 'package:flutter/material.dart';
import 'package:flutter_gen/gen_l10n/app_localizations.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'core/localization/locale_provider.dart';

class MyApp extends ConsumerWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final currentLocale = ref.watch(localeNotifierProvider);

    return MaterialApp(
      locale: currentLocale,
      supportedLocales: AppLocalizations.supportedLocales,
      localizationsDelegates: AppLocalizations.localizationsDelegates,
      home: const HomeScreen(),
    );
  }
}
```

---

## 3. Strict Zero-Hardcoded-Strings Policy

### Rule

**NEVER** hardcode user-facing text strings directly in Flutter UI widgets. All visible labels, titles, error messages, button captions, and tooltips must originate from `AppLocalizations`.

```dart
// ❌ PROHIBITED (Hardcoded String)
Text('Welcome back, Jane!')

// ❌ PROHIBITED (Hardcoded Button Label)
ElevatedButton(
  onPressed: _submit,
  child: const Text('Submit'),
)

// ✅ REQUIRED (Localized String via Extension)
Text(context.l10n.welcomeUser('Jane'))

// ✅ REQUIRED (Localized Button Label)
ElevatedButton(
  onPressed: _submit,
  child: Text(context.l10n.submit),
)
```

> **EXCEPTIONS**: Technical error codes, non-translated brand names, internal debug log messages, or third-party SDK parameters that are never displayed to users.

---

## 4. Right-to-Left (RTL) Layout Support

When supporting languages like Arabic (`ar`), Hebrew (`he`), or Urdu (`ur`), layouts must automatically adjust for bidirectional reading order.

### Directional Layout Rules

1. **Padding & Margins**: Use `EdgeInsetsDirectional` instead of `EdgeInsets`.
2. **Alignments**: Use `AlignmentDirectional` instead of `Alignment`.
3. **Positioned**: Use `Positioned.directional` instead of `Positioned(left: ..., right: ...)`.
4. **Adaptive Icons**: Use `Icons.adaptive.arrow_forward` or mirror back/forward navigation arrows based on `Directionality.of(context)`.

```dart
// ❌ PROHIBITED (Non-directional padding & alignment breaks RTL)
Container(
  margin: const EdgeInsets.only(left: 16.0, right: 8.0),
  alignment: Alignment.topLeft,
  child: const Icon(Icons.arrow_forward),
)

// ✅ REQUIRED (RTL-compliant directional layout)
Container(
  margin: const EdgeInsetsDirectional.only(start: 16.0, end: 8.0),
  alignment: AlignmentDirectional.topStart,
  child: Icon(Icons.adaptive.arrow_forward),
)
```

---

## 5. Accessibility (a11y) Standards

Ensure all screens are usable by people with vision impairments, motor limitations, or relying on screen readers (TalkBack / VoiceOver).

### 1. `Semantics` & `MergeSemantics`

Wrap custom interactive components or icon buttons with `Semantics` labels and hints.

```dart
// Custom Icon Button with clear Screen Reader description
Semantics(
  label: context.l10n.deleteItem,
  hint: context.l10n.deleteItemHint,
  button: true,
  enabled: true,
  child: InkWell(
    onTap: _onDelete,
    child: const Icon(Icons.delete_outline),
  ),
)

// Merge multiple text elements into a single coherent screen reader focus block
MergeSemantics(
  child: Column(
    crossAxisAlignment: CrossAlignment.start,
    children: [
      Text(context.l10n.orderTitle),
      Text(context.l10n.orderStatus),
    ],
  ),
)
```

### 2. Minimum Touch Target Size (48x48 dp)

All clickable buttons, switches, icons, and checkboxes must meet the **48x48 dp** minimum interactive touch target requirement.

```dart
// ❌ PROHIBITED (Small touch target: 24x24 dp)
GestureDetector(
  onTap: _onTap,
  child: const Icon(Icons.close, size: 24),
)

// ✅ REQUIRED (Enforced 48x48 dp touch target size)
IconButton(
  constraints: const BoxConstraints(
    minWidth: kMinInteractiveDimension,  // 48.0 dp
    minHeight: kMinInteractiveDimension, // 48.0 dp
  ),
  onPressed: _onTap,
  icon: const Icon(Icons.close, size: 24),
  tooltip: context.l10n.close,
)
```

### 3. Dynamic Text Scaling & Overflow Prevention

Users may increase system text font scale settings up to 200%. Ensure text containers scroll or wrap without breaking layout or causing red overflow errors.

```dart
// ❌ PROHIBITED (Fixed height container clips large accessible fonts)
Container(
  height: 50,
  child: Text(context.l10n.longDescription),
)

// ✅ REQUIRED (Flexible/Scrollable container supporting dynamic text scale)
SingleChildScrollView(
  child: Padding(
    padding: const EdgeInsets.all(16.0),
    child: Text(
      context.l10n.longDescription,
      maxLines: 3,
      overflow: TextOverflow.ellipsis,
    ),
  ),
)
```

### 4. Color Contrast Compliance (WCAG AA)

Ensure text and interactive icons maintain at least a **4.5:1** contrast ratio against backgrounds. Use Material 3 theme color schemes (`colorScheme.onSurface`, `colorScheme.primaryContainer`).

---

## 6. Anti-Patterns & Prohibited Code

| Anti-Pattern | Severity | Why it's Forbidden | Required Solution |
|---|---|---|---|
| **Hardcoded UI Strings** (`Text('Submit')`) | 🔴 CRITICAL | Prevents localization and breaks multi-language support. | Always use `context.l10n.stringKey`. |
| **Using `EdgeInsets.only(left: ...)`** | 🟠 HIGH | Breaks layout directionality in RTL languages like Arabic. | Use `EdgeInsetsDirectional.only(start: ...)`. |
| **Interactive Touch Targets < 48x48 dp** | 🟠 HIGH | Difficult for users with motor impairments or large thumbs. | Use `kMinInteractiveDimension` constraints or `IconButton`. |
| **Fixed Height Boxes around Text** | 🟠 HIGH | Causes red layout overflow boxes when system text font is enlarged. | Use `Flexible`, `SingleChildScrollView`, or `maxLines`. |
| **Missing `Semantics` on Custom Buttons** | 🟡 MEDIUM | Screen readers cannot announce purpose of icon-only custom taps. | Wrap custom widgets in `Semantics(button: true, label: ...)`. |
| **Hardcoded Non-Adaptive Direction Icons** | 🟡 MEDIUM | Pointing left arrow in RTL means forward instead of back. | Use `Icons.adaptive.arrow_forward` or direction-aware icons. |

---

## 7. Mandatory Agent Workflow

Before generating or modifying UI widgets:

1. **Check ARB Files**: Add required strings to `app_en.arb` and translation files before using them in code.
2. **Enforce `context.l10n`**: Verify zero hardcoded user-visible text strings exist in widgets.
3. **Audit Directional Layouts**: Replace all `EdgeInsets`, `Alignment`, and `Positioned` references with `EdgeInsetsDirectional`, `AlignmentDirectional`, and `Positioned.directional`.
4. **Verify Touch Target Constraints**: Ensure all clickable components meet `kMinInteractiveDimension` (48x48 dp).
5. **Check Screen Reader Accessibility**: Wrap icon buttons and composite card rows in `Semantics` or `MergeSemantics`.
6. **Verify Text Scaling**: Ensure text containers do not use fixed height constraints.
7. **Run Flutter Analysis**: Execute `flutter analyze` to confirm zero linting or localization errors.

---

## 8. Final Verification Checklist

- [ ] All user-facing strings defined in `lib/l10n/app_en.arb` and accessed via `context.l10n`.
- [ ] `l10n.yaml` created and configured in project root.
- [ ] Dynamic locale switching supported via Riverpod `localeNotifierProvider`.
- [ ] Zero hardcoded user-visible strings in UI code.
- [ ] All padding, margins, alignment, and positioning use directional APIs (`EdgeInsetsDirectional`).
- [ ] Adaptive navigation icons (`Icons.adaptive`) used for directional arrows.
- [ ] All interactive elements satisfy 48x48 dp minimum touch target requirements.
- [ ] Icon buttons and custom taps include explicit `Semantics` labels and tooltips.
- [ ] Layouts scroll or expand gracefully when system text scale factor increases.
