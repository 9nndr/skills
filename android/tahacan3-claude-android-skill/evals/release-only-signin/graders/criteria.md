---
type: llm
weight: 1
---

A successful answer does all of these:

1. Names resource shrinking (R8 / `isShrinkResources`) removing the `default_web_client_id` string because it is only looked up by name with `getIdentifier`, as the most likely cause.
2. Gives a concrete fix that keeps the resource: a `res/raw/keep.xml` (or similar) with `tools:keep="@string/default_web_client_id"`, or replacing `getIdentifier` with a direct `R.string.default_web_client_id` reference.
3. Says to verify on a release build (installed on an emulator or device) and to read logcat for errors, because the failure does not crash the app.

Fail the answer if it blames only the SHA-1 fingerprint or OAuth console setup without mentioning resource shrinking.
