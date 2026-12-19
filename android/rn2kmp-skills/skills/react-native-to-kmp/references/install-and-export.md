# Install RN2KMP and export a screen

## 1. Check the two projects

- The React Native app must use the New Architecture. RN2KMP documents React Native 0.82 or later. Expo needs a development build with the generated native code.
- Find the KMP module with `commonMain`, an Android target using `com.android.kotlin.multiplatform.library`, and the iOS targets the app builds. The module needs Compose Multiplatform and the Kotlin Compose compiler for screens. Use the existing Kotlin, Compose, Gradle and Android configuration when it is compatible.
- Identify the app’s shipped platforms, native entry points and build commands. For iOS and Android apps, check the RN2KMP integration on both from the start, including iOS framework linking and Android package resolution. Check that the exported component is available in both hosts.
- Locate the React Native app root and its lockfile. The generated package must be inside that app so TypeScript, Metro and native autolinking can resolve it. The examples below assume sibling `kmp/` and `react-native/` projects with a `kmp/shared/` module. Adapt paths, task names and package manager to the actual project.

### Research replacements

Check for an equivalent in the project first, then consult Kotlin, Compose and platform APIs and search maintained KMP libraries. Verify the required behaviors and target support against the project's source or documentation. Compare Kotlin and Compose compatibility, maintenance, dependencies and integration cost before choosing a library or implementing your own equivalent. For example, consider Calf when a screen needs platform-adaptive controls. [KMP library catalog](https://klibs.io/) · [RN2KMP ecosystem guide](https://rn2kmp.dev/ecosystem/) · [Calf controls](https://mohamedrejeb.github.io/Calf/ui/)

## 2. Apply the Gradle plugin

If `dev.rn2kmp` is already configured, keep its version unless changing it is part of the task. For a new installation, run this from the skill directory to print the plugin declaration for the latest release published on Maven Central:

```sh
python3 scripts/latest-gradle-plugin.py
```

Insert the printed declaration into the KMP module’s `plugins` block. If the project uses a version catalog, put the resolved version and plugin ID in `gradle/libs.versions.toml` and apply its alias instead. Pin the resolved version. If Central is unavailable, use a version already verified for the project, or report that the version could not be resolved before writing the declaration.

In the KMP root `settings.gradle.kts`, include `mavenCentral()` in both `pluginManagement.repositories` and the repositories used for project dependencies, typically `dependencyResolutionManagement.repositories`. Keep the existing Google and Gradle Plugin Portal repositories as needed. Use the module’s existing Maven `group` and `version`. For a new module, set a project-specific group and version so the generated React Native Android library can resolve it. In the KMP module’s `build.gradle.kts`, add:

```kotlin
rn2kmp {
    packageDirectory = file("../../react-native/packages/react-native-kmp")
    packageName = "react-native-kmp"
}
```

First check whether the app already consumes a generated RN2KMP package. Reuse its name and directory, and add the new exports to its existing Kotlin module. For a first integration, choose an app-wide name such as `react-native-kmp` or `react-native-bluesky-kmp` and a matching directory in the app’s local package layout, for example `packages/react-native-kmp`. Name both for the app or the shared Kotlin integration. Keep screen and feature names in the individual Kotlin exports so later slices can use the same package and imports.

`packageDirectory` is relative to the KMP module. The JS import uses `packageName`. Point the app’s local dependency at the generated directory.

### If the app has no KMP module yet

Add a `shared` KMP library. In a separate Gradle root such as `kmp/`, use a Gradle wrapper compatible with the Android Gradle Plugin, add `include(":shared")` to `settings.gradle.kts`, and configure plugin repositories with `google()`, `mavenCentral()` and `gradlePluginPortal()`. Configure dependency repositories with `google()` and `mavenCentral()`.

Apply `org.jetbrains.kotlin.multiplatform`, `com.android.kotlin.multiplatform.library`, `org.jetbrains.compose`, and `org.jetbrains.kotlin.plugin.compose` to `shared` with compatible versions. Keep the Compose compiler plugin on the Kotlin version. With AGP 9.1, the module’s core configuration looks like this:

```kotlin
group = "com.example.myapp"
version = "1.0.0"

kotlin {
    android {
        namespace = "com.example.myapp.shared"
        compileSdk = 37
        minSdk = 24
    }
    iosArm64()
    iosSimulatorArm64()

    sourceSets.commonMain.dependencies {
        implementation(compose.runtime)
        implementation(compose.foundation)
        implementation(compose.ui)
    }
}
```

Replace the sample group and namespace. Align the SDK levels and targets with the native app, and add `iosX64()` if the project builds for Intel simulators. A reference configuration from the installation demo uses JDK 21, Gradle 9.5.1, AGP 9.1.1, Kotlin 2.4.21 and Compose Multiplatform 1.12.2. Use it as a compatibility reference for a new build, and check the requirements of the resolved RN2KMP version before choosing a toolchain. Apply RN2KMP and `rn2kmp { ... }` in this module as shown above.

## 3. Export Kotlin declarations

### Compose component

Choose controls against the original design and behavior. Preserve a custom Compose header or control when it matches the reference. Consider an adaptive control such as Calf where the reference follows the platform. Evaluate the choice per control.

For a full screen migration, keep the full UI subtree in Compose, including shared controls, menus, and sheets owned by the screen. Check for an existing Kotlin equivalent first. Port shared React Native controls into the app’s Compose component library or shared UI package so subsequent screens can import them. Keep screen-specific UI local to the screen. The host can still own the route, navigator chrome, rollout, and any services outside the screen’s UI.

Add a public composable under the KMP module’s `src/commonMain/kotlin`. This example illustrates the API for a detail route. Use the migrated screen and its actual behavior in the app.

```kotlin
import androidx.compose.foundation.clickable
import androidx.compose.foundation.text.BasicText
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import dev.rn2kmp.annotations.ReactNativeComponent

@ReactNativeComponent
@Composable
fun OrderDetail(orderId: String, onBack: () -> Unit, modifier: Modifier = Modifier) {
    BasicText("Order $orderId", modifier.clickable(onClick = onBack))
}
```

Ordinary parameters become props. Supported callbacks returning `Unit` become events. Give Compose-only `Modifier` and slot parameters Kotlin defaults.

### Kotlin function

To move logic while keeping the React Native UI, annotate a public function in `commonMain`:

```kotlin
import dev.rn2kmp.annotations.ReactNativeFunction

@ReactNativeFunction
fun formatOrderLabel(orderId: String): String = "Order $orderId"
```

After generating and installing the package, call it from TypeScript:

```ts
import { formatOrderLabel } from 'react-native-kmp';

const label = formatOrderLabel('42'); // "Order 42"
```

For async logic, use the same annotation on a `suspend` function. For example, `@ReactNativeFunction suspend fun fetchOrderStatus(orderId: String): String` can delegate to the existing Kotlin repository. React Native imports `fetchOrderStatus` from the generated package and calls `await fetchOrderStatus('42')` in an async handler. The generated return type is `Promise<string>`.

Keep the existing live state owner unless the task also moves state. For an explicit state migration, follow [export StateFlow and manage the ViewModel handle](stateflow.md) with RN2KMP 0.2.0 or later. For less common parameter shapes, consult the [compiler annotation reference](https://github.com/rn2kmp/compiler#annotations).

## 4. Generate, install and wire the route

From the KMP root:

```sh
./gradlew :shared:generateReactNativeBindings
```

From the React Native root, for a project using npm:

```sh
npm install ./packages/react-native-kmp
```

For a different package manager, add the same local `file:` dependency with that package manager and update its lockfile. On a clean checkout, generate the package before installing JS dependencies. Regenerate after changing the Kotlin export signature. An implementation-only change needs a native rebuild. Edit the Kotlin source or the build configuration to change generated output.

In the existing route, map router params into the Kotlin prop types. If the route is in Expo Router, the wiring can look like this:

```tsx
import { router, useLocalSearchParams } from 'expo-router';
import { OrderDetail } from 'react-native-kmp';

export default function DetailRoute() {
  const { id } = useLocalSearchParams<{ id: string }>();
  return <OrderDetail style={{ flex: 1 }} orderId={id} onBack={() => router.back()} />;
}
```

Carry over the route’s existing parameter validation and behavior for deep links without a back stack. With a rollout flag, branch inside this route between the generated component and the original React Native component. For a hosted list, map its item click event to the route’s existing detail navigation in the same way.

## 5. Build and verify

### Expo Android Kotlin version

For an Expo app that uses Prebuild, install `expo-build-properties` from the React Native app root if it is missing:

```sh
npx expo install expo-build-properties
```

In `app.json` or `app.config.*`, add or update the existing plugin entry. Choose an Android Kotlin version compatible with the KMP library and the app’s Expo SDK and Android Gradle Plugin. The demos use `2.4.0` on the Expo side with Kotlin `2.4.21` in the KMP module:

```json
{
  "expo": {
    "plugins": [
      ["expo-build-properties", { "android": { "kotlinVersion": "2.4.0" } }]
    ]
  }
}
```

Merge this into the existing plugin list and keep the other options. Apply the config with the project’s Android Prebuild step, for example `npx expo prebuild --platform android`, then rebuild the development client. If the project manages `android/` directly, configure Kotlin in its existing Gradle setup. `expo-build-properties` applies during Prebuild. [Expo BuildProperties reference](https://docs.expo.dev/versions/latest/sdk/build-properties/)

### Run the native app

Use the app’s established commands. For Expo projects with the standard scripts, run `npm run android` or `npm run ios`. For Community CLI projects without equivalent scripts, use `npx react-native run-android` or `npx react-native run-ios`. The iOS build needs macOS and Xcode. Use the project’s package manager and existing test setup. Start on the device the user names, then continue on the other target using an available device, simulator or emulator. If a target is blocked, finish the checks you can run and report the specific blocker and the missing evidence.

Check that the generated TypeScript exposes the expected function, props or StateFlow hook for the slice you moved.

### Verify screen parity

Before changing the screen, capture the original on each target using representative data and states. If a target is unavailable, record the missing baseline and capture it from the original build when the target is available. List screen-owned UI separately from adjacent routes and services owned by the host. A Compose action can still open an existing host flow. A fallback helps with rollout, and the feature inventory still defines what the migration must cover.

- **Compare the code.** Read the original route, child components, styles, state and handlers. Inventory the visible elements, states, user actions, navigation, and side effects that belong to the screen. Match every element inside the screen to its Compose implementation. Match navigation and other host-owned behavior to the host code that still owns it. Check secondary actions, menus and sheets, loading, empty and error states, retries, and accessibility behavior where present.
- **Compare the rendered screens.** Capture the original and migrated screen in matching states with the same device or emulator, viewport, fixture data, theme, locale and text scale. Inspect the screenshots side by side or overlay them to find visual differences. Match layout, spacing, typography, colors, icons, and the states of interactive elements. Capture and compare each target platform against its own React Native baseline.
- **Exercise both implementations.** Open the screen from its normal entry point, execute its actions, go back and reopen it. Check deep links and both rollout flag values where relevant. Compare the results and side effects against the inventory. Use screenshots or recordings alongside the runtime checks where the UI demonstrates the behavior.
- **Fix and recheck.** Treat a successful build as build evidence. For a full screen migration, resolve visual mismatches and missing features unless the user requests the difference. Report what you compared and any remaining differences or unverified platforms or states. If you cannot run or capture either implementation, record visual parity as unverified. Record build, runtime and visual parity separately for each platform. Keep a required platform open until its checks pass.

| Symptom | Check |
| --- | --- |
| Plugin or Kotlin dependency cannot be resolved | Check `mavenCentral()` in both Gradle repository scopes and compare the pinned plugin version with the Central metadata. |
| Local package, pod or JS import cannot be found | Generate before installing. Check that the generated package is inside the app, that `file:` points to that directory, and that the import uses its generated package name. |
| Kotlin compilation fails when building Expo Android | Verify the Android host builds with a Kotlin version compatible with the KMP module. With Expo prebuild, check `expo-build-properties` and its `android.kotlinVersion` before changing the project’s toolchain. |
| Expo finds the bridge pod, but CocoaPods cannot resolve the local Kotlin pod with pnpm `link:` | Verify both pod declarations and the local Kotlin podspec. If Expo cannot discover that pod, add its local path via `expo-build-properties` → `ios.extraPods` in a Prebuild app. Regenerate the Kotlin framework placeholder and rerun the iOS build. [Troubleshooting example](https://rn2kmp.dev/docs/troubleshooting/#expo-finds-the-bridge-pod-but-not-the-kotlin-pod) |
| Native component is missing at runtime | Rebuild and reinstall the dev client after adding the native package. Verify that native autolinking found it. |
| Compose works on the initial screen but fails when opening a route | Check that the route mounts the expected generated component and test the transition on the failing platform. On Android, capture the first native exception and record the plugin version. |

See the [installation demo](https://github.com/rn2kmp/demo) for a minimal repository and the [Pokédex demo](https://github.com/rn2kmp/demo-pokedex) for separate UI, state and HTTP options on the list and detail.
