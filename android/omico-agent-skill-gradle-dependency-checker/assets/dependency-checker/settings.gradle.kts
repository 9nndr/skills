rootProject.name = "dependency-checker"

dependencyResolutionManagement {
    @Suppress("UnstableApiUsage")
    repositories {
        mavenCentral()
        google()
    }
}

include(":compose-multiplatform-checker")
