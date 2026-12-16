---
runs: 3
max_turns: 12
allowed_tools: [Read, Glob, Grep, Skill]
---

My Android app (Kotlin, Jetpack Compose) uses Google sign-in through Credential Manager. It works in the debug build. In the release build, tapping "Continue with Google" does nothing: no crash, no dialog. Relevant code:

```kotlin
// app/build.gradle.kts
buildTypes {
    release {
        isMinifyEnabled = true
        isShrinkResources = true
        proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
    }
}
```

```kotlin
// SignIn.kt
val id = context.resources.getIdentifier("default_web_client_id", "string", context.packageName)
val webClientId = context.getString(id)
val option = GetGoogleIdOption.Builder().setServerClientId(webClientId).build()
```

What is the most likely cause, how do I fix it, and how should I check the fix? Answer in under 250 words.
