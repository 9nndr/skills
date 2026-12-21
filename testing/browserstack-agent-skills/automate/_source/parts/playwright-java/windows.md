**Java on Windows:** run Gradle as `.\gradlew.bat browserstackTest` (or `gradle browserstackTest`);
Maven as written. Find a desktop Safari row: `Select-String -Path browserstack.yml -Pattern "browserName: *safari" -Context 3,0`.
Current SDK version:
`[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; (Invoke-RestMethod https://repo1.maven.org/maven2/com/browserstack/browserstack-java-sdk/maven-metadata.xml).metadata.versioning.release`.
