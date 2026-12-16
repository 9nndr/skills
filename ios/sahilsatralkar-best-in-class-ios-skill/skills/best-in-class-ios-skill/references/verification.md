# Reproduce a user-visible problem in Xcode

Pick an observable result before choosing a tool. “The requested note opens once in the receiving window” is testable. “Deep links are configured” only describes setup.

## Select the build that owns the behavior

1. Identify the workspace or project used by the team, the scheme, the app or extension target, its minimum OS, and the run destination. Check whether the app actually embeds the extension and whether its entry point registers the feature. A Swift file in the project navigator can compile without its widget ever appearing in the gallery.
2. Inspect both target configuration and build products. Xcode may generate keys from build settings or merge a source plist. Check the built app or extension's Info.plist for document types, activation rules, scene configuration, and purpose strings. For a signed capability, check the entitlements in the signed product as well as the target's source.
3. Reuse an existing scheme or test configuration for the scenario. Select language and region independently. Launch arguments can override defaults for a process, and environment variables can supply an explicit fixture choice. Keep test entitlements, dummy data, and entitlement simulations in test or debug configuration. Verify actual purchases with StoreKit testing. [Customizing build schemes](https://developer.apple.com/documentation/xcode/customizing-the-build-schemes-for-a-project) · [Testing localizations](https://developer.apple.com/documentation/xcode/testing-localizations-when-running-your-app)

If it works only when launched by Xcode, inspect the scheme's **Run** action for a time-zone override, seeded data, or an invocation URL. A `-key value` defaults override can shadow a saved preference for that launch. An environment value comes from `ProcessInfo.processInfo.environment`. Launch from the Home Screen to test without those scheme inputs. Reproduce a timing issue with the **Profile** action's intended configuration and record which diagnostics were enabled.

## Trace a target boundary

| Symptom | Where to look | End-to-end check |
| --- | --- | --- |
| A second widget previews correctly but is missing in the gallery | Follow the widget source into the extension’s compiled sources or synchronized group, then check that the active `WidgetBundle` returns it with a distinct configuration `kind` and supports the intended family. If every widget in the extension is missing, inspect the containing app for the embedded extension. | Install and launch the containing app once. Find and add the specific widget from the intended gallery. For an interactive widget, run its action with the app closed. [Creating a widget extension](https://developer.apple.com/documentation/widgetkit/creating-a-widget-extension) |
| Running an App Clip scheme opens the wrong content | Confirm the scheme points to the current Clip target. Set `_XCAppClipURL` in its Run environment. Parse the expected host, path and **named** query parameter, including an unknown ID. | Reverse the order of two query parameters. Both URLs should select the same record. Then use a Local Experience on hardware to check the invocation card. [Testing App Clips](https://developer.apple.com/documentation/appclip/testing-the-launch-experience-of-your-app-clip) |
| A share extension displays a SwiftUI form but leaves its host waiting | When embedding its `UIHostingController` in UIKit, call `addChild`, insert and constrain the child's view, then call `didMove(toParent:)`. Pass Done and Cancel handlers from the owning controller into the form. On success, call `completeRequest(returningItems:completionHandler:)` after committing the work. For cancellation or an unrecoverable input error, call `cancelRequest(withError:)`. Guard against repeated taps or a late load callback finishing twice. | Open from a real host, complete the operation, open it again, and cancel. Each attempt should return to the host once. For an action that promises changed content, inspect the returned item in the host. [UIKit containment](https://developer.apple.com/documentation/uikit/creating-a-custom-container-view-controller) · [Extension context](https://developer.apple.com/documentation/foundation/nsextensioncontext) |
| A link or shortcut works from a warm app but opens the wrong screen after relaunch | Inspect both the receiving scene's connection options and its live callbacks. Resolve the destination through the scene's actual root container. If a fresh explicit route and saved navigation both exist, give the requested destination precedence when valid. Clear a deferred action after consuming it. | Start with a restored detail for item A, open a link to B, then background and foreground the same scene. Expect B to open once, in the receiving window. |

## Use a repeatable stimulus

First list available destinations and select the intended simulator by UDID. Use the app’s actual registered route, bundle identifier, and test fixture. These shell examples use variables supplied by the tester.

```sh
xcrun simctl list devices booted
xcrun simctl openurl "$device_udid" "$test_url"
xcrun simctl push "$device_udid" "$bundle_id" "$payload_path"
xcrun simctl io "$device_udid" screenshot "$screenshot_path"
```

Run an external route with the app closed and again while a different record is visible. Assert the selected record and scene each time. A simulated push exercises payload handling. Delivery through APNs and interaction from the notification UI need their own observations when they are part of the request. A screenshot can establish layout. Save a recording or a short sequence of observations when the bug is a lost selection, missed tap, or interrupted transition.

Use the read-only forms below to distinguish a malformed property list from a valid file with an incorrect value. Compare the resolved value against the behavior and the target that consumes it.

```sh
plutil -lint "$built_info_plist"
plutil -p "$built_info_plist"
```

For a widget, share, or action extension, point `extension_info_plist` at the built `.appex/Info.plist` and compare its declared extension point with the intended surface. This targeted extraction also fails if the key is missing.

```sh
plutil -extract NSExtension.NSExtensionPointIdentifier raw -expect string "$extension_info_plist"
```

## Measure under matching conditions

- **Slow first use.** Identify the launch action and first usable control. Keep the device, build configuration, account, and initial data constant. Use a release-like profile for timing, then change one cause and repeat. Compare cold launches with cold launches, and report warm-cache runs separately.
- **A large memory increase.** Use the same image set, target size, and scroll path in both runs. Export memory graphs at the same point before and after the change. Run `vmmap -summary "$graph_path"` on each. Compare physical footprint, peak, and the relevant dirty-memory regions, such as image buffers. A large reserved virtual address range alone does not establish a leak. If the buffers survive leaving the screen, use Allocations or the Memory Graph Debugger to find their owner. [Reducing memory use](https://developer.apple.com/documentation/xcode/reducing-your-app-s-memory-use)
- **A preview that passes while the app fails.** Drive the preview and the real entry point with the same kind of data. For a UIKit screen that depends on its navigation bar or toolbar, preview it inside its normal container. Update the existing controller when a representable's inputs change. For fixture images and JSON, check the target's `DEVELOPMENT_ASSET_PATHS` and archive settings. Inspect the distribution product for a required resource and for an identifiable fixture that should be absent. Exercise production loading code on that build. [Xcode build settings](https://developer.apple.com/documentation/xcode/build-settings-reference)

Record the build, destination, starting state, stimulus, and observed outcome closely enough for someone else to reproduce the result. Choose hardware for questions that depend on physical feedback, live camera capture, or real device-to-device behavior. In a read-only review, give precise reproduction steps and identify them as proposed checks.
