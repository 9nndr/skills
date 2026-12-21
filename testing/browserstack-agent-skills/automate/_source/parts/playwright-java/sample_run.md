```bash
mvn compile
mvn test -P sample-test
```

The `sample-test` profile attaches the BrowserStack Java SDK as a `-javaagent` and runs
`SampleTest` (adds a product to the cart on bstackdemo.com and checks the cart) with JUnit 5 on
every platform in `browserstack.yml` (desktop Chrome, Firefox and WebKit), in parallel. Don't add
`-q`; if the output is long, read the `Tests run:` and `BUILD` lines. Warnings about the deprecated
`LATEST` versions in the sample's `pom.xml`, the SDK's "Both Selenium and Playwright detected"
warning, Maven's platform-encoding and `source value 8 is obsolete` warnings, and
`[ERROR] Surefire is going to kill self fork JVM` (can print once per fork; adds about 30 s) are
harmless. The sample test catches its own exceptions, so an `Exception: …` line in
the output means a step of the sample failed, even when the sessions show `passed`: report it as in
"When sessions failed".

When you read the sample's `browserstack.yml` for the plan, look for a `browserName: Safari` on a
desktop (`os:`) row. If there is one, list the change to `playwright-webkit` with
`browserVersion: latest` in the plan, and make it after cloning, before running (find it with
`grep -niB3 "browserName: *safari" browserstack.yml`); `safari` stays only on real iPhone rows.
