# Design and implementation

## Extract the design

- Inspect the screen and its component source. Map typefaces, weights, line heights, colors, spacing, alignment, icon assets, image crops, corner radii, dividers, safe areas, and system bar treatment. Compare Android and iOS independently when the reference differs.
- For a new screen, start with the content hierarchy. Use realistic copy and data to make density, line breaks, and action placement visible. Reuse semantic tokens. If tokens are missing, introduce the sizes, colors, type styles, and shapes the screen actually shares.

## Research and build

- Look for existing project components, then check Compose and platform APIs and search maintained KMP libraries. Compare their supported targets, input and accessibility behavior, styling options, Kotlin and Compose compatibility, and integration and maintenance cost. Open the documentation for the exact component. For example, evaluate Compose Rich Editor for rich-text editing. [Kotlin Multiplatform library catalog](https://klibs.io/) · [Compose Rich Editor](https://mohamedrejeb.github.io/compose-rich-editor/features/)
- Use themed Material components where their appearance and behavior fit. Use Foundation or custom Compose components for branded controls, with explicit interactive states and accessibility semantics. In a port, move reusable controls to the shared Compose UI package as they are needed. Keep screen-specific layout in the screen. [Custom design systems in Compose](https://developer.android.com/develop/ui/compose/designsystems/custom)
- Check the width available to content, status and navigation bar insets, keyboard overlap, text wrapping, media aspect ratios, and font scaling. Preview realistic loading, empty, error, and populated states where applicable, plus pressed, focused, selected, and disabled controls. [Compose Multiplatform previews](https://kotlinlang.org/docs/multiplatform/compose-previews.html)
