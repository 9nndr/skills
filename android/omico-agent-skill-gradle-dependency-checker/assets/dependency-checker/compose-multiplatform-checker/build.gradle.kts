plugins {
    kotlin("multiplatform")
    id("com.android.library")
}

kotlin {
    androidTarget()

    jvm()

    sourceSets {
        commonMain {
            dependencies {
                implementation("org.jetbrains.compose.foundation:foundation:${BuildConfig.composeMultiplatformVersion}")
            }
        }
    }
}

android {
    namespace = "dev.omico.cmpchecker"
    compileSdk = 36
}
