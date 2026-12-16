buildscript {
    repositories {
        mavenCentral()
        google()
    }
    dependencies {
        BuildConfig.initialize(project)
        classpath(kotlin("gradle-plugin", BuildConfig.kotlinVersion))
        classpath("com.android.tools.build:gradle:${BuildConfig.androidGradlePluginVersion}")
    }
}
