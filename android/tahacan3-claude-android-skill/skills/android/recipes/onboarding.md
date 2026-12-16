# Welcome screens (onboarding)

A short first-run flow: two to four pages, "Skip" on every page but the last, and a button that finishes. It is shown
once; the answer is stored in DataStore. Add it only if the app needs explaining (a new idea, a permission the user
should understand first). An app whose main screen explains itself with a good empty state does not need one.

Rules that make it worth having:

- Each page says something the user cannot guess from the main screen. Three pages at most for most apps.
- Always skippable, never blocks sign-in or payment before the user has seen the app.
- Do not ask for permissions on the pages. Ask at the moment the feature is used, with a reason (`references/permissions.md`).
- It is not a place for the privacy policy or a consent banner; those have their own rules (`references/policy-and-compliance.md`).

## 1. Remember that it was seen

```kotlin
// data/Settings.kt: next to the theme key
private object Keys {
    val theme = stringPreferencesKey("theme")
    val onboarded = booleanPreferencesKey("onboarded")
}

/** False until the welcome flow was finished or skipped once. */
val onboardingDone: Flow<Boolean> = store.data
    .catch { if (it is IOException) emit(emptyPreferences()) else throw it }
    .map { prefs -> prefs[Keys.onboarded] ?: false }
    .distinctUntilChanged()

suspend fun setOnboardingDone() {
    store.edit { it[Keys.onboarded] = true }
}
```

Import `androidx.datastore.preferences.core.booleanPreferencesKey`.

## 2. The screen

`ui/onboarding/OnboardingScreen.kt`: stateless, a `HorizontalPager`, dots, "Skip", and "Next" that becomes
"Get started" on the last page.

```kotlin
package com.example.app.ui.onboarding

import androidx.annotation.StringRes
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.pager.HorizontalPager
import androidx.compose.foundation.pager.rememberPagerState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.outlined.Edit
import androidx.compose.material.icons.outlined.Notifications
import androidx.compose.material.icons.outlined.Search
import androidx.compose.material3.Button
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import com.example.app.R
import kotlinx.coroutines.launch

/** One page of the welcome flow. Keep it to a few pages: each one must say something the user cannot guess. */
data class OnboardingPage(val icon: ImageVector, @StringRes val title: Int, @StringRes val body: Int)

val DefaultOnboardingPages = listOf(
    OnboardingPage(Icons.Outlined.Edit, R.string.onboarding_1_title, R.string.onboarding_1_body),
    OnboardingPage(Icons.Outlined.Search, R.string.onboarding_2_title, R.string.onboarding_2_body),
    OnboardingPage(Icons.Outlined.Notifications, R.string.onboarding_3_title, R.string.onboarding_3_body),
)

/** Stateless: [onFinish] runs for "Skip" and for the last page's button. The caller stores that it was seen. */
@Composable
fun OnboardingScreen(onFinish: () -> Unit, pages: List<OnboardingPage> = DefaultOnboardingPages) {
    val pager = rememberPagerState { pages.size }
    val scope = rememberCoroutineScope()
    val last = pager.currentPage == pages.lastIndex

    Scaffold { padding ->
        Column(Modifier.fillMaxSize().padding(padding)) {
            Row(Modifier.fillMaxWidth().height(56.dp).padding(horizontal = 8.dp), horizontalArrangement = Arrangement.End, verticalAlignment = Alignment.CenterVertically) {
                // Gone on the last page, not just transparent: an invisible button is still announced by TalkBack.
                if (!last) TextButton(onClick = onFinish) { Text(stringResource(R.string.onboarding_skip)) }
            }
            HorizontalPager(pager, Modifier.weight(1f).fillMaxWidth()) { index ->
                PageContent(pages[index])
            }
            val position = stringResource(R.string.onboarding_position, pager.currentPage + 1, pages.size)
            Row(
                Modifier.fillMaxWidth().padding(vertical = 16.dp).semantics { contentDescription = position },
                horizontalArrangement = Arrangement.Center,
            ) {
                repeat(pages.size) { index ->
                    val color = if (index == pager.currentPage) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.outlineVariant
                    Box(Modifier.padding(horizontal = 4.dp).size(8.dp).background(color, CircleShape))
                }
            }
            Box(Modifier.fillMaxWidth().padding(horizontal = 24.dp, vertical = 16.dp), contentAlignment = Alignment.Center) {
                Button(
                    onClick = { if (last) onFinish() else scope.launch { pager.animateScrollToPage(pager.currentPage + 1) } },
                    modifier = Modifier.widthIn(max = 480.dp).fillMaxWidth(),
                ) {
                    Text(stringResource(if (last) R.string.onboarding_start else R.string.onboarding_next))
                }
            }
        }
    }
}

@Composable
private fun PageContent(page: OnboardingPage) {
    // Centered when it fits, scrollable when it does not (landscape, large text): nothing is cut off.
    BoxWithConstraints(Modifier.fillMaxSize()) {
    Column(
        Modifier.verticalScroll(rememberScrollState()).heightIn(min = maxHeight).fillMaxWidth().padding(horizontal = 32.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center,
    ) {
        Icon(page.icon, contentDescription = null, modifier = Modifier.size(96.dp), tint = MaterialTheme.colorScheme.primary)
        Spacer(Modifier.height(32.dp))
        Text(stringResource(page.title), style = MaterialTheme.typography.headlineSmall, textAlign = TextAlign.Center)
        Spacer(Modifier.height(12.dp))
        Text(
            stringResource(page.body),
            style = MaterialTheme.typography.bodyLarge,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
            textAlign = TextAlign.Center,
            modifier = Modifier.widthIn(max = 480.dp),
        )
    }
    }
}
```

Strings (one folder per language, see `add-a-language.md`):

```xml
<string name="onboarding_1_title">Write things down</string>
<string name="onboarding_1_body">Add an item in a few taps. Everything stays on your phone.</string>
<!-- ... pages 2 and 3 the same way -->
<string name="onboarding_skip">Skip</string>
<string name="onboarding_next">Next</string>
<string name="onboarding_start">Get started</string>
<string name="onboarding_position">Page %1$d of %2$d</string>
```

## 3. Show it before the app

In `MainActivity`, next to the theme state, wait for both answers before drawing anything (no flash of the wrong
screen), then choose:

```kotlin
val onboardingDone by settings.onboardingDone.collectAsStateWithLifecycle(initialValue = null)
val scope = rememberCoroutineScope()
val seen = onboardingDone ?: return@setContent
// ...
AppTheme(darkTheme = dark) {
    if (seen) AppNavHost() else OnboardingScreen(onFinish = { scope.launch { settings.setOnboardingDone() } })
}
```

It is not a navigation route on purpose: the system Back button on the welcome screen leaves the app instead of
landing on a half-built back stack, and after "Get started" there is nothing to pop.

## Tests

```kotlin
package com.example.app.ui.onboarding

import android.app.Application
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import com.example.app.ui.theme.AppTheme
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode

@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [35], application = Application::class)
class OnboardingScreenTest {
    @get:Rule
    val compose = createComposeRule()

    @Test
    fun `next walks through the pages and the last button finishes`() {
        var finished = 0
        compose.setContent { AppTheme(darkTheme = false) { OnboardingScreen(onFinish = { finished++ }) } }

        compose.onNodeWithText("Write things down").assertIsDisplayed()
        compose.onNodeWithText("Next").performClick()
        compose.waitUntil(5_000) { compose.onAllNodesWithText("Find them fast").fetchSemanticsNodes().isNotEmpty() }
        compose.onNodeWithText("Next").performClick()
        compose.waitUntil(5_000) { compose.onAllNodesWithText("Stay on track").fetchSemanticsNodes().isNotEmpty() }
        compose.onNodeWithText("Skip").assertDoesNotExist()
        compose.onNodeWithText("Get started").performClick()
        assertEquals(1, finished)
    }

    @Test
    fun `skip finishes at once`() {
        var finished = 0
        compose.setContent { AppTheme(darkTheme = false) { OnboardingScreen(onFinish = { finished++ }) } }
        compose.onNodeWithText("Skip").performClick()
        assertEquals(1, finished)
    }
}
```

A plain unit test covers the stored flag: false at first, true after `setOnboardingDone()` (use
`PreferenceDataStoreFactory.create(scope = backgroundScope) { folder.newFile("s.preferences_pb") }`).

## Pitfalls

- **Existing users.** On an update, everyone who already has data sees the welcome flow once. If that is wrong, set
  the flag when the first launch finds existing items, or key the flag to a version (`onboarded_v2`) when you add pages.
- A page swipe is animated; in tests wait with `waitUntil` for the next page's text instead of asserting right after
  the click.
- "Skip" must really be gone on the last page (not transparent): an invisible button is still read by TalkBack.
- Landscape with large text leaves little height: each page scrolls (`verticalScroll` inside `BoxWithConstraints`) instead of
  cutting the body text off. Without it the text was clipped at 2.0x font scale in landscape.
- Cap the text width (480 dp here) so tablets do not stretch lines across the screen.
- Illustrations: the vector icons above are a placeholder. Real art should be vector or WebP and still pass the
  contrast and size checks in `references/design.md`.

## Check on the emulator

Fresh install shows page 1; "Next" twice reaches "Get started" with no "Skip"; finishing shows the list; killing and
reopening the app goes straight to the list. `adb shell pm clear <package>` brings the welcome flow back. Swipe
between pages, then rotate to landscape with `adb shell settings put system font_scale 2.0`: the page and the dots keep their position
and the page text can be scrolled into view. Reset with `font_scale 1.0` and `user_rotation 0`.
