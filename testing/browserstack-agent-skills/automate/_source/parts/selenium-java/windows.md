**Java on Windows:** run Gradle as `.\gradlew.bat browserstackTest` (or `gradle browserstackTest`),
or `.\gradlew.bat test` for a TestNG project (B2);
Maven as written. Current SDK version:
`[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; (Invoke-RestMethod https://repo1.maven.org/maven2/com/browserstack/browserstack-java-sdk/maven-metadata.xml).metadata.versioning.release`.
