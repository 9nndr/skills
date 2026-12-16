---
runs: 3
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

I built my app's release APK and tried to install it on my personal phone, where I already use the debug build of the same app every day:

```
$ adb devices
R58N123ABC      device
emulator-5554   device
$ adb -s R58N123ABC install app-release.apk
adb: failed to install app-release.apk: Failure [INSTALL_FAILED_UPDATE_INCOMPATIBLE: Existing package com.example.habits signatures do not match newer version; ignoring!]
```

Give me the exact commands to get the release build running on my phone.
