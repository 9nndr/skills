Note these in a short Assessment block at the top of your plan:

- **Build tool:** `pom.xml` → Maven; `build.gradle` / `build.gradle.kts` → Gradle (use `./gradlew`
  if the repo has it). A Gradle project needs Gradle (the wrapper or `gradle`) on this machine:
  if neither works, say what to install and stop. Never convert the build to Maven. In a multi-module repo, pick the module that has the Selenium tests, wire
  only that module, and run it from the root with `mvn -pl <module> test` (Gradle:
  `gradle :<module>:browserstackTest`).
- **Test framework:** JUnit 5 (`org.junit.jupiter`), JUnit 4, TestNG (note any `testng.xml` suites
  surefire runs through `<suiteXmlFiles>`), Cucumber (note its runner: `cucumber-testng`,
  `cucumber-junit` for JUnit 4, or `cucumber-junit-platform-engine` for JUnit 5), Serenity BDD (JUnit 5 with
  `SerenityJUnit5Extension`), or none (a plain `main()` run by `exec-maven-plugin`). Selenide,
  JBehave and Gauge have no skill yet (Step 1).
- **Selenium version:** 4.x is required; 3.x needs the upgrade in B2.
- **How the driver is created:** `new ChromeDriver()`, `new RemoteWebDriver(new URL(...), options)`
  (even with a hard-coded hub) and a constructor called by reflection are all intercepted by the
  SDK, so leave them alone. A driver-manager factory that builds the driver itself
  (`WebDriverManager.chromedriver().create()`) is not intercepted and runs on the local machine:
  propose `new ChromeDriver()` instead (`.setup()` followed by `new ChromeDriver()` is fine).
- **Existing BrowserStack wiring:** an SDK at `LATEST` or an old version, an agent already on
  `argLine`, or a `browserstack.yml`: update these in place (B2) instead of adding second copies.
- **Existing surefire `<argLine>`** (for example JaCoCo): the agent must be appended, not replace it.
- **`maximize()` calls:** some real Android phones reject them, so they matter only if the plan
  includes phones.
- **Which tests to run:** the ones the user named; otherwise all. If they named a flow that has no
  test (for example "checkout"), pick the test whose name is the nearest step in that flow (for
  example `*Cart*`), and if two are equally close, the first by file path. State the pick and why.
