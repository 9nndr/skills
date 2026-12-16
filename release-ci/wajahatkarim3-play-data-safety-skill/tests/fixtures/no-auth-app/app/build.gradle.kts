// Fixture: a template app that ships auth + Firebase libraries with auth turned off and no
// google-services.json. Read by tests/run.sh with --no-gradle; never built.
plugins {
    id("com.android.application")
}

dependencies {
    implementation("com.google.firebase:firebase-auth:23.2.1")
    implementation("com.google.firebase:firebase-analytics:22.5.0")
    implementation("com.posthog:posthog-android:3.20.0")
    implementation("com.revenuecat.purchases:purchases:9.6.0")
}
