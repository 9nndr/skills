# Security and privacy

## Secrets

- Never commit: keystores, service-account JSON, `.env` / `.dev.vars`, API keys for paid services. Keep
  `google-services.json` out of public repos (its API key is restricted, but it identifies the project).
- Never put a paid-service key in the app. Anything in the APK can be extracted.
- If a key reached a public repo, its history or a shipped APK, **rotate** it (create new, deploy, revoke old). Moving
  it to the server only stops the next leak.
- Restrict Google Cloud API keys by Android app (package + SHA-1) and by API once the release fingerprint is known.
- Never print or reuse secrets you come across while working; mask them (`sk_l…9fQa`).

## Scanners

| Tool | Command | Finds |
| --- | --- | --- |
| gitleaks (8.x) | `gitleaks git --redact .` (whole history), `gitleaks git --pre-commit --redact .` (uncommitted changes), `gitleaks git --staged --redact .` (staged), `gitleaks dir --redact <path>` (files, e.g. an unpacked APK) | Secrets |
| osv-scanner | `osv-scanner scan source -r .` (npm lockfiles directly; for Gradle generate a lockfile or feed the dependency list) | Known vulnerable dependency versions |
| semgrep | `semgrep --config p/kotlin --config p/security-audit --metrics=off` | Risky code patterns |

Treat every hit as a lead: confirm it is reachable before calling it a finding. Fix a vulnerable transitive
dependency with a Gradle constraint (`project-setup.md`).

## Automatic backup

Android backs app data up to the user's Google account and copies it during device-to-device transfer. Decide what
goes:

- Include the database and personal settings; **exclude** sessions, tokens, sync cursors, cached cloud data and the
  list of scheduled alarms (a restored phone should start signed out and re-sync).
- For sensitive data (health), back up to the cloud only when it can be end-to-end encrypted:

  ```xml
  <!-- res/xml/data_extraction_rules.xml (Android 12+) -->
  <data-extraction-rules>
      <cloud-backup disableIfNoEncryptionCapabilities="true">
          <include domain="database" path="app.db" />
          <include domain="database" path="app.db-wal" />
          <include domain="database" path="app.db-shm" />
          <include domain="sharedpref" path="settings.xml" />
      </cloud-backup>
      <device-transfer>
          <!-- same includes; D2D transfers are not sent to a server and keep working -->
      </device-transfer>
  </data-extraction-rules>
  ```

  ```xml
  <!-- res/xml/backup_rules.xml (Android 11 and lower) -->
  <full-backup-content>
      <include domain="database" path="app.db" requireFlags="clientSideEncryption" />
      <!-- ... -->
  </full-backup-content>
  ```

  `requireFlags` works from Android 9; per Android's docs these conditions stop backups on older versions. Whether a
  device-to-device transfer on Android 9-11 also needs the flag is not documented, so test before promising it.
  End-to-end encryption is usually available only when the user has a screen lock.
- Reference both files from the manifest (`android:dataExtractionRules`, `android:fullBackupContent`) and describe the
  behaviour in the privacy policy.

## Firestore security rules

- Each user reads and writes only their own path (`request.auth.uid == userId`).
- Whitelist fields (`request.resource.data.keys().hasOnly([...])`), check types and string lengths, constrain document
  ids.
- Enforce last-writer-wins with timestamps (`auth-sync-and-backend.md`).
- Rules cannot cap document count or total storage per user; App Check and monitoring are the remaining tools.
- Test rules against the emulator with both the app's real documents (all must pass) and hand-written attacks (all
  must fail). The Firestore emulator misbehaves under a Turkish JVM locale: start it with
  `-Duser.language=en -Duser.country=US`.
- Shared data between two users (a team) is written by the server, not by clients, so clients cannot forge
  membership.

## Manifest hygiene

- Every component that does not need outside access: `android:exported="false"`.
- Exported receivers verify the action in `onReceive`.
- App Links use `android:autoVerify="true"` and a matching `assetlinks.json` on the domain.
- No cleartext traffic.
- Request only permissions you use, and only when needed.

## Privacy by design

- No analytics, ads or tracking SDKs unless the product needs them: each one grows the data safety form and the
  privacy policy.
- Send aggregates instead of raw records to third parties (e.g. an AI model), never free-text notes unless the user
  explicitly chose to.
- Store consent with time and text version; bump the version when what you send changes, and ask again.
- Retention: say how long server-side data lives and delete it automatically.
- The privacy policy, the data safety answers and the code must change together. When a new collection or field goes
  to the cloud, update all three in the same change.
