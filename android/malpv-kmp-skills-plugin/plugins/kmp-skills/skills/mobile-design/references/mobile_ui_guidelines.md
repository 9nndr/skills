# Mobile Aesthetic and Component Guidelines

This reference defines the visual, usability, and technical guidelines for building interactive, high-fidelity mobile components, avoiding generic aesthetics and predictable AI templates.

---

## 1. Touch Ergonomics and Spacing

Mobile screens are operated mainly one-handed with the thumb. The design must fit this physical reality:

- **Minimum Touch Target**: every interactive component (buttons, clickable icons, switches) must be at least **48 x 48 dp** to prevent accidental taps and ease use.
- **Fitts's Law (Thumb Zone)**: primary actions (save, continue, confirm) belong at the bottom of the screen or within easy thumb reach. Secondary or destructive actions may sit in harder-to-reach zones (top).
- **Spacing Consistency**: margins and padding must strictly follow **8dp** increments (8dp, 16dp, 24dp, 32dp).
  - *Phone*: general screen margin of **16dp**.
  - *Tablet/wide screens*: general margin of **24dp** to **32dp**.

### Safe Areas (Window Insets) — mandatory

Since Android 15, apps with `targetSdk` 35+ draw **edge-to-edge by default**: the system paints content behind the status bar and the navigation bar. If the app does not subtract those *insets*, the title gets clipped by the clock and the bottom buttons end up **under the navigation bar**, unreachable.

This is a defect that **does not break compilation, does not show in tests, and is invisible in a `@Preview`**: it only surfaces when the app runs on a device. It is especially treacherous because the project wizard already leaves `enableEdgeToEdge()` in the `MainActivity` — the app enables the mode and never handles it.

Apply insets **once, at the root**, not screen by screen:

```kotlin
// commonMain — the app's root container
@Composable
fun App() {
    AppTheme {
        Surface(
            modifier = Modifier
                .fillMaxSize()
                .windowInsetsPadding(WindowInsets.safeDrawing)
        ) {
            AppNavigation()
        }
    }
}
```

`WindowInsets.safeDrawing` covers system bars, notch/cutout, and the keyboard, and works the same on Android and iOS from `commonMain`.

**Verification**: run the app and confirm no text touches the clock and the bottom primary action sits **above** the navigation bar. If the design needs a list to scroll behind the bar (the polished edge-to-edge effect), do not remove the root inset: use `Scaffold` with `contentWindowInsets` and pass the inset as the `LazyColumn`'s `contentPadding`, so content passes underneath but the last item stays reachable.

---

## 2. Key Design System Components

### A. Primary and Secondary Buttons
- **Height**: optimal height of **48dp** (or **56dp** for high-visibility / mobile login buttons).
- **Shape**: **8dp** rounded corners (`shapes.medium`).
- **Text**: bold (`FontWeight.Bold`), font size between **14.sp** and **16.sp**.
- **States**: always define clear visual states for:
  - *Pressed*: reduced opacity or a background tint.
  - *Disabled*: a muted neutral gray on a desaturated background.
  - *Loading*: hide the text and show a centered, size-adapted `CircularProgressIndicator` (e.g. 24dp).

```kotlin
Button(
    onClick = { /* Action */ },
    modifier = Modifier
        .fillMaxWidth()
        .height(48.dp),
    shape = MaterialTheme.shapes.medium,
    colors = ButtonDefaults.buttonColors(
        containerColor = MaterialTheme.colorScheme.primary,
        contentColor = MaterialTheme.colorScheme.onPrimary
    )
) {
    if (isLoading) {
        CircularProgressIndicator(
            modifier = Modifier.size(24.dp),
            color = MaterialTheme.colorScheme.onPrimary,
            strokeWidth = 2.dp
        )
    } else {
        Text(
            text = "CONFIRM ACTION",
            style = MaterialTheme.typography.labelMedium,
            fontWeight = FontWeight.Bold
        )
    }
}
```

### B. Input Fields (OutlinedTextField)
- **Shape**: **8dp** rounded corners (`shapes.medium`).
- **State Colors**:
  - *Focused*: border in the theme's primary color (`primary`).
  - *Unfocused*: subtle gray border (`outlineVariant` or `outline`).
- **Icon Use**: always place supporting `leadingIcon`s to give immediate context (e.g. user, lock, search), tinted with the primary or secondary color.
- **Quick Actions**: add `trailingIcon`s for quick actions (e.g. clear text or toggle password visibility).

```kotlin
OutlinedTextField(
    value = textState,
    onValueChange = { textState = it },
    label = { Text("Username / Email") },
    leadingIcon = {
        Icon(
            painter = painterResource(Res.drawable.ic_user),
            contentDescription = "User Icon",
            tint = MaterialTheme.colorScheme.primary
        )
    },
    modifier = Modifier.fillMaxWidth(),
    shape = MaterialTheme.shapes.medium,
    colors = OutlinedTextFieldDefaults.colors(
        focusedBorderColor = MaterialTheme.colorScheme.primary,
        unfocusedBorderColor = MaterialTheme.colorScheme.outlineVariant
    ),
    singleLine = true
)
```

### C. Cards
Cards organize and delimit relevant information.
- **Structure**: **12dp** corners (`shapes.large`) with a subtle 1dp decorative border (`outlineVariant`) to stand out on white backgrounds.
- **Brand Accent (optional)**: a **4dp** top or side bar painted with the secondary color (`secondary`) can give a distinctive visual signature. Use it only if the design system calls for it.
- **Shadows**: prefer soft, ambient shadows (a blue or background tint) with a large blur radius over hard, direct black shadows.

```kotlin
Column(
    modifier = Modifier
        .fillMaxWidth()
        .clip(MaterialTheme.shapes.large)
        .background(MaterialTheme.colorScheme.surface)
        .border(1.dp, MaterialTheme.colorScheme.outlineVariant, MaterialTheme.shapes.large)
) {
    // Top accent bar (optional)
    Box(
        modifier = Modifier
            .fillMaxWidth()
            .height(4.dp)
            .background(MaterialTheme.colorScheme.secondary)
    )

    // Card content
    Column(
        modifier = Modifier.padding(24.dp)
    ) {
        Text("Card Title", style = MaterialTheme.typography.titleLarge)
        Text("Description of the relevant information...", style = MaterialTheme.typography.bodyMedium)
    }
}
```

### D. Containers and Grids
For full screens with a distinctive background treatment (e.g. a technical "blueprint" look), when the design system specifies it:
- **Background Gradient**: a soft linear gradient from a subtle tint to white in a diagonal direction.
- **Canvas Grid**: technical lines at consistent intervals (e.g. a **32dp** grid) drawn with a faint 1dp brush.

Keep these decorative treatments driven by the design system, never invented ad hoc per screen.

---

## 3. What to Avoid (Mobile Anti-patterns)

1. **Aesthetic AI Slop**: do not use noisy high-contrast gradients and clashing colors (electric purples on flat white) unless the design specifies it.
2. **Unscaled Text**: do not use fixed font sizes with `fontSize = 14.sp` while ignoring the system typography. Structure the code with `MaterialTheme.typography` to inherit responsive settings.
3. **Missing Feedback**: avoid buttons that do not change state when pressed or show no progress indicator during async network calls.
4. **Inconsistent Corners**: do not mix 4dp, 8dp, 16dp, and 24dp radii on the same screen without a systematic criterion. Use the theme's `shapes.small`, `shapes.medium`, and `shapes.large`.
