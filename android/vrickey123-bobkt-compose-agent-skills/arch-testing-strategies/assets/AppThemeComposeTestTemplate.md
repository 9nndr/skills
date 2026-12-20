```kotlin
package com.example.fooapp.core.design_system.theme

import androidx.compose.material3.ColorScheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.assertSame
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/**
 * Layer 4: Instrumented Compose UI Test (src/androidTest) for [AppTheme].
 *
 * Invariants:
 * - Execution Directory: src/androidTest/kotlin/
 * - Test Runner: @RunWith(AndroidJUnit4::class) with [createComposeRule].
 * - Instrumentation Runner: Gradle `testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"`.
 * - Focus: Verifies that [AppTheme] supplies [DarkColorScheme] or [LightColorScheme]
 *   via [MaterialTheme.colorScheme] based on the `darkTheme` parameter.
 */
@RunWith(AndroidJUnit4::class)
class AppThemeComposeTest {

    @get:Rule
    val composeTestRule = createComposeRule()

    @Test
    fun appTheme_whenDarkThemeTrue_usesDarkColorScheme() {
        var actualColorScheme: ColorScheme? = null

        composeTestRule.setContent {
            AppTheme(darkTheme = true) {
                actualColorScheme = MaterialTheme.colorScheme
            }
        }

        // Wait for composition to complete before inspecting the captured ColorScheme.
        composeTestRule.waitForIdle()
        assertSame(DarkColorScheme, actualColorScheme)
    }

    @Test
    fun appTheme_whenDarkThemeFalse_usesLightColorScheme() {
        var actualColorScheme: ColorScheme? = null

        composeTestRule.setContent {
            AppTheme(darkTheme = false) {
                actualColorScheme = MaterialTheme.colorScheme
            }
        }

        // Wait for composition to complete before inspecting the captured ColorScheme.
        composeTestRule.waitForIdle()
        assertSame(LightColorScheme, actualColorScheme)
    }
}
```
