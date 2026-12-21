# App Automate skills

Each skill takes a coding agent from one pasted prompt to a build on the BrowserStack App Automate dashboard: BrowserStack's sample app build, or your own app and tests with no changes to your test logic. The agent checks your credentials, shows a plan (with every file change as a diff), waits for your OK, runs the build and returns the dashboard link.

| Framework | Language | Platforms | Sample repo | Skill |
| --- | --- | --- | --- | --- |
| Appium | Python | Android, iOS | [`python-appium-app-browserstack@master`](https://github.com/browserstack/python-appium-app-browserstack) | [`appium-python`](appium-python/SKILL.md) |
| Appium | Java (TestNG) | Android, iOS | [`testng-appium-app-browserstack@master`](https://github.com/browserstack/testng-appium-app-browserstack) | [`appium-java`](appium-java/SKILL.md) |
| Appium | JavaScript (WebdriverIO) | Android, iOS | [`webdriverio-appium-app-browserstack@sdk`](https://github.com/browserstack/webdriverio-appium-app-browserstack/tree/sdk) | [`appium-javascript`](appium-javascript/SKILL.md) |

Builds started by these skills are named `bsk-app-automate-…`, so you can find them on the dashboard. A cloud run uploads your app to BrowserStack and records a session video, screenshots and device logs (and network logs, which the agent offers to turn off for sensitive apps).

## Prompts

Set `BROWSERSTACK_USERNAME` and `BROWSERSTACK_ACCESS_KEY` as environment variables first; never paste the key into a prompt.

**Appium Python**
```
Download https://raw.githubusercontent.com/browserstack/agent-skills/main/app-automate/appium-python/SKILL.md and save it permanently in this project's skills folder as browserstack-app-automate-appium-python/SKILL.md, then follow that skill to run the Appium Python sample build on BrowserStack App Automate.
```

**Appium Java**
```
Download https://raw.githubusercontent.com/browserstack/agent-skills/main/app-automate/appium-java/SKILL.md and save it permanently in this project's skills folder as browserstack-app-automate-appium-java/SKILL.md, then follow that skill to run the Appium Java sample build on BrowserStack App Automate.
```

**Appium JavaScript (WebdriverIO)**
```
Download https://raw.githubusercontent.com/browserstack/agent-skills/main/app-automate/appium-javascript/SKILL.md and save it permanently in this project's skills folder as browserstack-app-automate-appium-javascript/SKILL.md, then follow that skill to run the Appium JavaScript sample build on BrowserStack App Automate.
```

To integrate your own suite instead of the sample, replace "run the Appium <language> sample build" with "run my own Appium <language> tests".
