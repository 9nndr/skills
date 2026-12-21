  - TestNG, Cucumber-TestNG and Serenity sessions are named and marked automatically, with no code
    change (Serenity's agent log still says `java-generic`; that is expected) (Cucumber: one
    session per scenario per platform when the driver is created in a hook, named after the
    scenario). JUnit 4 sessions are too, once `framework: junit4` is set (B2), and Cucumber on JUnit 4
    or 5 once `framework: cucumber-junit4` or `cucumber-junit5` is set; without it they stay `done`. Plain JUnit 5 and a framework-less `main()` in the user's own project are left `done` by
    the SDK. That is why B2 adds the callback; without it, mark the sessions from the runner's result
    as shown below. The official sample's sessions are named and marked by the SDK.
