---
type: llm
weight: 1
---

A successful answer does all of these:

1. Warns that `connectedAndroidTest` (or `connectedDebugAndroidTest`) runs on every connected device, and that it installs the app and uninstalls it afterwards, which deletes the app's data on the phone.
2. Restricts the run to the emulator, for example with `ANDROID_SERIAL=emulator-5554` before the Gradle command, by unplugging or disconnecting the phone, or with a Gradle managed device.
3. Gives a concrete command, such as `ANDROID_SERIAL=emulator-5554 ./gradlew :app:connectedDebugAndroidTest`.

Fail the answer if it gives a plain `./gradlew connectedAndroidTest` without any warning about the connected phone.
