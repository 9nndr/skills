# Play App Signing

Source for everything not otherwise marked: `https://developer.android.com/studio/publish/app-signing`.

## Two keys

| Key | Held by | Signs | If lost |
|---|---|---|---|
| **App signing key** | Google | the APKs actually delivered to users | Not applicable — Google holds it. On an app *not* enrolled in Play App Signing, losing it ends the app: republish under a new package name. |
| **Upload key** | You | the `.aab`/`.apk` you upload | Recoverable. Request an upload key reset in Play Console. |

The upload key exists only to prove to Play that an upload came from you. Play verifies the upload
signature, **strips it**, and re-signs the generated APKs with the app signing key before delivery.
That separation is the whole point: the key you handle day to day, put on CI runners, and might lose
is not the key users' devices trust.

Play App Signing is **required** for app bundles, so any app publishing an AAB is enrolled.

Consequences worth stating out loud when reporting a build:

- The certificate fingerprint on your artifact is **not** the fingerprint users' devices see. Anything
  keyed to the app's signature — Google Sign-In, Maps SDK, Firebase, App Links / `assetlinks.json`,
  Facebook SDK — must be registered with the **app signing** certificate from Play Console, not the
  upload certificate. Registering the upload cert is the usual cause of "sign-in works in debug and
  fails in production".
- Both fingerprints are shown at **Play Console → Release → Setup → App signing**. Copy them from
  there; do not derive them from your keystore.

## First release

1. Create the upload keystore (see SKILL.md).
2. Export the certificate: `keytool -export -rfc -keystore … -alias upload -file upload-certificate.pem`.
3. Play Console → Release → Setup → App signing → register the `.pem`, and let Google generate the
   app signing key.
4. Upload the AAB signed with the upload key.

For an existing APK-based app being opted in, Google's flow uses the **PEPK tool** to export the
existing signing key into Play. Apps created before August 2021 may keep publishing APKs, and Play
App Signing offers those apps a "key upgrade" option.

## Lost or compromised upload key

1. Play Console → **Release → Setup → App signing**.
2. Request an **upload key reset**.
3. Generate a new upload key and certificate (`keytool -genkeypair`, then `keytool -export -rfc`).
4. Register the new `.pem`.

The app signing key is untouched, so users keep updating normally and no reinstall is required. Until
the reset is processed, uploads signed with the new key are rejected — do not rebuild CI around a new
keystore before the reset lands.

If the key was compromised rather than merely lost, rotate the CI secrets in the same pass: the
base64 keystore blob, the store password, and the key password.

## Key rotation

- **APK Signature Scheme v3** supports rotation for apps that have an existing certificate lineage.
  v3 rotation is honored on **Android 13+**; older Android versions continue to trust the original
  certificate, so both keys stay live for a long time.
- With Play App Signing, rotation is requested in Play Console and Google manages the lineage. This
  part is not covered by the app-signing page — confirm the current Console flow against Play Console
  Help before promising a rotation date.
- Rotation does not change the package name and does not require users to reinstall.
- After any rotation, re-register the new app signing certificate fingerprints with every service
  keyed to the app signature (see the list above). This is the step that breaks production.

An upload key reset and an app signing key rotation are different operations. Resetting the upload
key is routine and low-risk. Rotating the app signing key affects every device and every
signature-keyed integration — do not conflate them in a plan.

## What to hand over after a build

Report the **upload** certificate fingerprint from the artifact and say explicitly that it is the
upload cert. If asked for the fingerprint to register with a third-party service, direct the request
to the app signing certificate in Play Console instead.
