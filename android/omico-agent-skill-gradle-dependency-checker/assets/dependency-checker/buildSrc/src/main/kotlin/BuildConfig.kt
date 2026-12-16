import org.gradle.api.Project

object BuildConfig {
    lateinit var kotlinVersion: String
        private set
    lateinit var composeMultiplatformVersion: String
        private set
    lateinit var androidGradlePluginVersion: String
        private set

    fun initialize(project: Project) {
        composeMultiplatformVersion = project.providers.gradleProperty("cmp.version").get()
        kotlinVersion = project.extractKotlinVersion(composeMultiplatformVersion)
        androidGradlePluginVersion = when (kotlinVersion) {
            "2.0.21" -> "8.5.2"
            else -> "8.12.3"
        }
    }
}
