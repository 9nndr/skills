# Optional Google sign-in (Credential Manager)

Adds a "Sign in with Google" block to the settings screen. The app keeps working without an account; signing in is an
extra (backup, sync, a paid plan). The call to Google sits behind an interface, so the screen, the ViewModel and the
tests never touch Google. Background, the server side and account deletion: `references/auth-sync-and-backend.md`.

## 1. Dependencies

```toml
# libs.versions.toml (stable versions on Google Maven, Dec 2026)
credentials = "1.6.0"
googleid = "1.2.1"
androidx-credentials = { group = "androidx.credentials", name = "credentials", version.ref = "credentials" }
androidx-credentials-play-services-auth = { group = "androidx.credentials", name = "credentials-play-services-auth", version.ref = "credentials" }
google-googleid = { group = "com.google.android.libraries.identity.googleid", name = "googleid", version.ref = "googleid" }
```

Add all three as `implementation(...)`.

## 2. Configuration you must do yourself

1. In Firebase or Google Cloud, create an OAuth client of type **Web** and use its id as `webClientId`. An Android client id
   does not work here.
2. Add the SHA-1 of every signing key that will run the app (debug, upload, and Play app signing) to the project.
3. Put the id in a string resource, referenced directly from code so resource shrinking keeps it:

```xml
<!-- res/values/auth.xml -->
<string name="google_web_client_id" translatable="false">REPLACE_WITH_WEB_CLIENT_ID</string>
```

## 3. Contract and Google implementation

```kotlin
package com.example.app.data

import android.content.Context
import kotlinx.coroutines.flow.Flow

data class Account(val name: String)

sealed interface SignInResult {
    data class Success(val account: Account) : SignInResult
    /** The user closed the sheet. Not an error: show nothing. */
    data object Cancelled : SignInResult
    /** No Google account on the device. */
    data object NoAccount : SignInResult
    data object Failed : SignInResult
}

/**
 * The app works without an account; this only adds one. [Context] must be an Activity for the sign-in sheet, and is
 * used only during the call, never stored.
 */
interface AccountRepository {
    val account: Flow<Account?>
    suspend fun signIn(context: Context): SignInResult
    suspend fun signOut(context: Context)
}
```

```kotlin
package com.example.app.data

import android.content.Context
import androidx.credentials.ClearCredentialStateRequest
import androidx.credentials.CredentialManager
import androidx.credentials.CustomCredential
import androidx.credentials.GetCredentialRequest
import androidx.credentials.exceptions.GetCredentialCancellationException
import androidx.credentials.exceptions.GetCredentialException
import androidx.credentials.exceptions.NoCredentialException
import com.google.android.libraries.identity.googleid.GetSignInWithGoogleOption
import com.google.android.libraries.identity.googleid.GoogleIdTokenCredential
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map

/** [webClientId] is the **web** OAuth client id from Google Cloud / Firebase, not the Android one. */
class GoogleAccountRepository(
    private val settings: Settings,
    private val webClientId: String,
) : AccountRepository {

    override val account: Flow<Account?> = settings.accountName.map { name -> name?.let(::Account) }

    override suspend fun signIn(context: Context): SignInResult = try {
        val request = GetCredentialRequest.Builder()
            .addCredentialOption(GetSignInWithGoogleOption.Builder(webClientId).build())
            .build()
        val credential = CredentialManager.create(context).getCredential(context, request).credential
        if (credential is CustomCredential && credential.type == GoogleIdTokenCredential.TYPE_GOOGLE_ID_TOKEN_CREDENTIAL) {
            val google = GoogleIdTokenCredential.createFrom(credential.data)
            // google.idToken proves who the user is only to a server that verifies it (signature, audience, expiry).
            // Send it to your backend or Firebase here; never trust it on the phone alone.
            val name = google.displayName ?: google.id
            settings.setAccountName(name)
            SignInResult.Success(Account(name))
        } else {
            SignInResult.Failed
        }
    } catch (e: GetCredentialCancellationException) {
        SignInResult.Cancelled
    } catch (e: NoCredentialException) {
        SignInResult.NoAccount
    } catch (e: GetCredentialException) {
        SignInResult.Failed
    }

    override suspend fun signOut(context: Context) {
        settings.setAccountName(null)
        // Forget the chosen account too, so the next sign-in asks again.
        runCatching { CredentialManager.create(context).clearCredentialState(ClearCredentialStateRequest()) }
    }
}
```

Settings stores only the display name (`accountName` flow and `setAccountName(name: String?)` next to the theme
key, like the onboarding flag in `onboarding.md`). Do not store the ID token: it is for a server to verify.

Create it in the app container: `val accounts: AccountRepository by lazy { GoogleAccountRepository(settings,
appContext.getString(R.string.google_web_client_id)) }`.

## 4. ViewModel and the settings block

```kotlin
package com.example.app.ui.account

import android.content.Context
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.lifecycle.viewmodel.initializer
import androidx.lifecycle.viewmodel.viewModelFactory
import com.example.app.R
import com.example.app.data.Account
import com.example.app.data.AccountRepository
import com.example.app.data.SignInResult
import com.example.app.ui.container
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

enum class SignInProblem { NO_ACCOUNT, FAILED }

data class AccountState(val account: Account? = null, val busy: Boolean = false, val problem: SignInProblem? = null)

class AccountViewModel(private val repository: AccountRepository) : ViewModel() {
    private data class Transient(val busy: Boolean = false, val problem: SignInProblem? = null)

    private val transient = MutableStateFlow(Transient())

    val state: StateFlow<AccountState> = combine(repository.account, transient) { account, t ->
        AccountState(account, t.busy, t.problem)
    }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), AccountState())

    fun signIn(context: Context) {
        if (transient.value.busy) return   // a double tap must not open two sheets
        transient.value = Transient(busy = true)
        viewModelScope.launch {
            val problem = when (repository.signIn(context)) {
                is SignInResult.Success, SignInResult.Cancelled -> null   // cancelling is a choice, not an error
                SignInResult.NoAccount -> SignInProblem.NO_ACCOUNT
                SignInResult.Failed -> SignInProblem.FAILED
            }
            transient.update { Transient(busy = false, problem = problem) }
        }
    }

    fun signOut(context: Context) {
        viewModelScope.launch { repository.signOut(context) }
    }

    companion object {
        val Factory = viewModelFactory {
            initializer { AccountViewModel(container().accounts) }
        }
    }
}

/** Optional account block for the settings screen: the app keeps working without it. */
@Composable
fun AccountSection(viewModel: AccountViewModel = viewModel(factory = AccountViewModel.Factory)) {
    val state by viewModel.state.collectAsStateWithLifecycle()
    // In a Compose screen this is the Activity; the sign-in sheet needs one.
    val context = LocalContext.current
    AccountContent(state, onSignIn = { viewModel.signIn(context) }, onSignOut = { viewModel.signOut(context) })
}

@Composable
fun AccountContent(state: AccountState, onSignIn: () -> Unit, onSignOut: () -> Unit) {
    Column(Modifier.padding(horizontal = 16.dp, vertical = 8.dp)) {
        Text(
            stringResource(R.string.account_title),
            style = MaterialTheme.typography.titleSmall,
            color = MaterialTheme.colorScheme.primary,
            modifier = Modifier.padding(bottom = 8.dp),
        )
        if (state.account != null) {
            Text(stringResource(R.string.account_signed_in_as, state.account.name), style = MaterialTheme.typography.bodyLarge)
            TextButton(onClick = onSignOut) { Text(stringResource(R.string.account_sign_out)) }
        } else {
            // Said before the tap: what signing in is for, and that it is optional.
            Text(
                stringResource(R.string.account_explain),
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(bottom = 8.dp),
            )
            OutlinedButton(onClick = onSignIn, enabled = !state.busy) { Text(stringResource(R.string.account_sign_in_google)) }
            state.problem?.let { problem ->
                Text(
                    stringResource(if (problem == SignInProblem.NO_ACCOUNT) R.string.account_error_no_account else R.string.account_error_failed),
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.error,
                    modifier = Modifier.padding(top = 8.dp),
                )
            }
        }
    }
}
```

Put `AccountSection()` at the top of the settings screen's column. Strings (one folder per language): `account_title`,
`account_explain` ("Optional. Sign in to back up and sync your items. Without an account everything stays on this
phone."), `account_sign_in_google`, `account_sign_out`, `account_signed_in_as` (`%1$s`), `account_error_no_account`,
`account_error_failed`.

## Tests

The sheet cannot run in a unit test, so a fake repository checks the rules around it:

```kotlin
package com.example.app.ui.account

import android.app.Application
import android.content.Context
import androidx.test.core.app.ApplicationProvider
import com.example.app.data.Account
import com.example.app.data.AccountRepository
import com.example.app.data.SignInResult
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.launch
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.test.UnconfinedTestDispatcher
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.setMain
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

/** A fake repository stands in for Google: the sheet cannot run in a unit test, the rules around it can. */
private class FakeAccounts(var next: SignInResult) : AccountRepository {
    val current = MutableStateFlow<Account?>(null)
    override val account: Flow<Account?> = current
    var calls = 0

    override suspend fun signIn(context: Context): SignInResult {
        calls++
        (next as? SignInResult.Success)?.let { current.value = it.account }
        return next
    }

    override suspend fun signOut(context: Context) { current.value = null }
}

@OptIn(ExperimentalCoroutinesApi::class)
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35], application = Application::class)
class AccountViewModelTest {
    private val context: Context get() = ApplicationProvider.getApplicationContext()

    @Before fun setUp() = Dispatchers.setMain(UnconfinedTestDispatcher())
    @After fun tearDown() = Dispatchers.resetMain()

    /** `state` is built with WhileSubscribed, so something must collect it for the value to follow the repository. */
    private fun viewModel(fake: FakeAccounts) = AccountViewModel(fake)

    @Test
    fun `success signs in and shows the name`() {
        val fake = FakeAccounts(SignInResult.Success(Account("Sam")))
        val vm = viewModel(fake)
        val job = CoroutineScope(Dispatchers.Main).launchCollect(vm)
        vm.signIn(context)
        assertEquals("Sam", vm.state.value.account?.name)
        assertNull(vm.state.value.problem)
        job.cancel()
    }

    @Test
    fun `cancelling shows no error`() {
        val fake = FakeAccounts(SignInResult.Cancelled)
        val vm = viewModel(fake)
        val job = CoroutineScope(Dispatchers.Main).launchCollect(vm)
        vm.signIn(context)
        assertNull(vm.state.value.problem)
        assertEquals(false, vm.state.value.busy)
        job.cancel()
    }

    @Test
    fun `no account and failures show their own message`() {
        val fake = FakeAccounts(SignInResult.NoAccount)
        val vm = viewModel(fake)
        val job = CoroutineScope(Dispatchers.Main).launchCollect(vm)
        vm.signIn(context)
        assertEquals(SignInProblem.NO_ACCOUNT, vm.state.value.problem)
        fake.next = SignInResult.Failed
        vm.signIn(context)
        assertEquals(SignInProblem.FAILED, vm.state.value.problem)
        job.cancel()
    }

    @Test
    fun `sign out clears the account`() {
        val fake = FakeAccounts(SignInResult.Success(Account("Sam")))
        val vm = viewModel(fake)
        val job = CoroutineScope(Dispatchers.Main).launchCollect(vm)
        vm.signIn(context)
        vm.signOut(context)
        assertNull(vm.state.value.account)
        job.cancel()
    }
}

private fun CoroutineScope.launchCollect(vm: AccountViewModel) =
    this.launch { vm.state.collect { } }
```

## What was checked on the emulator

Debug build on an API 37 emulator with a Google account on it:

- The settings screen shows the explanation and the button; tapping it opens Google's "Choose an account" sheet
  naming the app.
- Pressing Back on the sheet (cancel) shows no error and the button is enabled again.
- The unit tests above pass, and the release build with R8 passes.

**Not tried:** choosing an account and receiving a token (needs a real web client id and the signing key's SHA-1 in
the project), the error messages on a device with no account, sign-out against Google, and the server-side
verification. Test those on a real project before shipping.

## Pitfalls

- **Context.** The sheet needs an Activity. Pass `LocalContext.current` from the composable into the suspend call and
  never keep it in the ViewModel or the repository.
- **Cancel is not an error.** The three exceptions mean different things: cancelled (say nothing), no Google account
  (tell the user how to add one), anything else (a short retry message).
- **Never trust the token on the phone.** Verify the signature, audience (your web client id) and expiry on a server,
  or hand it to Firebase Auth. "Signed in" shown from a stored name is a display, not a permission.
- **Release builds.** Look the client id up directly (`R.string...`). Looking it up by name at runtime lets the
  resource shrinker delete it, and sign-in then fails only in release.
- **Play policy.** An app that lets people create an account must offer account deletion inside the app and on a web
  page, and the Data safety form must list what the account stores (`references/policy-and-compliance.md`).
- **Do not block the first run behind sign-in.** Show the explanation before the tap and keep "continue without an
  account" as the default path.
