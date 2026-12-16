import org.gradle.api.Project
import org.gradle.api.artifacts.result.ResolvedArtifactResult
import org.gradle.kotlin.dsl.getArtifacts
import org.gradle.kotlin.dsl.withArtifacts
import org.gradle.maven.MavenModule
import org.gradle.maven.MavenPomArtifact
import org.w3c.dom.Element
import org.w3c.dom.Node
import java.io.File
import javax.xml.parsers.DocumentBuilderFactory

internal fun Project.extractKotlinVersion(composeMultiplatformVersion: String): String =
    dependencies.createArtifactResolutionQuery()
        .forModule("org.jetbrains.compose.foundation", "foundation", composeMultiplatformVersion)
        .withArtifacts(MavenModule::class, MavenPomArtifact::class)
        .execute()
        .resolvedComponents
        .first()
        .getArtifacts(MavenPomArtifact::class)
        .filterIsInstance<ResolvedArtifactResult>()
        .first()
        .file
        .let(::extractKotlinVersion)

private fun extractKotlinVersion(pomFile: File): String {
    val factory = DocumentBuilderFactory.newInstance()
    val builder = factory.newDocumentBuilder()
    val document = builder.parse(pomFile)
    document.documentElement.normalize()

    val root = document.documentElement

    fun getTextContent(node: Node?): String? {
        return node?.textContent?.trim()?.takeIf { it.isNotEmpty() }
    }

    fun getElementText(parent: Element, tagName: String): String? {
        val elements = parent.getElementsByTagName(tagName)
        return if (elements.length > 0) getTextContent(elements.item(0)) else null
    }

    val dependencyManagement = root.getElementsByTagName("dependencyManagement").item(0) as? Element
    if (dependencyManagement != null) {
        val dependencies = dependencyManagement.getElementsByTagName("dependency")
        for (index in 0 until dependencies.length) {
            val dependency = dependencies.item(index) as? Element ?: continue
            val groupId = getElementText(dependency, "groupId")
            val artifactId = getElementText(dependency, "artifactId")
            if (groupId == "org.jetbrains.kotlin" && artifactId == "kotlin-stdlib") {
                val version = getElementText(dependency, "version")
                if (version != null) return version
            }
        }
    }

//    error("Kotlin version not found in POM file. File path: ${pomFile.absolutePath}")
    return "2.0.21"
}
