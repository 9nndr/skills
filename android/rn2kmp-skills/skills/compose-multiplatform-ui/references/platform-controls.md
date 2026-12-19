# Platform controls

Make the decision per control. A screen can combine a custom Compose header with a system-style alert or picker. The Bluesky post detail port keeps its branded header in Compose to match the original. [Bluesky migration demo](https://github.com/rn2kmp/demo-bluesky)

For alerts, pickers, switches, and tab bars, consider Calf when its platform behavior matches the design. Check the current library compatibility table and the installation guide, including iOS framework export requirements where applicable. [Calf compatibility](https://github.com/MohamedRejeb/Calf#compatibility) · [Calf UI integration](https://mohamedrejeb.github.io/Calf/ui/)

| Need | Calf option and what to verify |
| --- | --- |
| Confirmation alert | `AdaptiveAlertDialog` uses UIKit’s `UIAlertController` on iOS and a Material dialog on Android. Check button roles, dismissal, and focus. [Alert dialog](https://mohamedrejeb.github.io/Calf/ui/adaptive-alert-dialog/) |
| Bottom sheet | `AdaptiveBottomSheet` maps its partial and expanded states to medium and large system detents on iOS. Check drag, dismissal, and whether focus returns to the opener. [Bottom sheet](https://mohamedrejeb.github.io/Calf/ui/adaptive-bottom-sheet/) |
| Compact date selection | `AdaptiveCompactDatePicker` uses `UIDatePicker` on iOS. Check locale, date bounds, and the OS requirement of the specific picker variant. [Picker documentation](https://mohamedrejeb.github.io/Calf/ui/) |
| Platform-styled switch | `AdaptiveSwitch` offers Material on Android and a Compose-rendered iOS appearance, including Liquid Glass styling on supported iOS versions. Check labels, on/off semantics, and touch targets. [Switch](https://mohamedrejeb.github.io/Calf/ui/adaptive-switch/) |
| Tab bar owned by Compose | `AdaptiveNavigationBar` documents Material 3 on Android and `UITabBar` on iOS, with an experimental opt-in. Check selection and callbacks. In an RN2KMP port, keep the host’s existing tabs and route ownership unless the migration explicitly includes them. [Navigation bar](https://mohamedrejeb.github.io/Calf/ui/adaptive-navigation-bar/) |

## Match the navigation host

- **One screen inside React Native.** Start with controls the screen owns, such as a sheet, menu, or picker. The existing React Native router owns app-level tabs, back, and deep links. RN2KMP hosts the screen in a generated `ComposeUIViewController` on iOS. Treat a controller replacement as a host integration change and verify it through the real route. [RN2KMP navigation guide](https://rn2kmp.dev/migration/navigation/)
- **Compose owns navigation and already has a router.** Consider Calf 1.0’s `AdaptiveBarHostUIViewController` with `AdaptiveScaffold` when you control the iOS app entry point. It lets UIKit host the bars through transitions while the existing Compose router owns the stack. [Calf 1.0 release notes](https://github.com/MohamedRejeb/Calf/releases/tag/v1.0.0#calf-ui)
- **Compose owns navigation and uses Navigation 3.** Consider the experimental `calf-navigation` API if the design needs UIKit push and swipe back, a stack per tab, or a native iPad list-detail view. Check the current opt-in and target versions before adopting it. [Calf navigation](https://mohamedrejeb.github.io/Calf/navigation/)

Use focused UIKit or SwiftUI interop on iOS, or the appropriate Android API, when the design requires a platform control the shared UI does not provide. Test gesture handling, scrolling, focus, dismissal, and screen-reader behavior inside the actual host screen. [UIKit integration](https://kotlinlang.org/docs/multiplatform/compose-uikit-integration.html) · [SwiftUI integration](https://kotlinlang.org/docs/multiplatform/compose-swiftui-integration.html) · [Touch interoperability](https://kotlinlang.org/docs/multiplatform/compose-ios-touch.html) · [iOS accessibility](https://kotlinlang.org/docs/multiplatform/compose-ios-accessibility.html)
