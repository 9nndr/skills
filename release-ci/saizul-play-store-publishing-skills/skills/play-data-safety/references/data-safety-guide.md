# Data safety, privacy policy and account deletion guide

Summary of Play's Data safety definitions at the time of writing; read the current Play Console
Help Center article "Provide information for Google Play's Data safety section".

## Key definitions

- **Collected**: data transmitted off the device by your app or an SDK in it (to you or a third
  party). On-device processing only is not collection.
- **Shared**: data transferred to a third party. Not sharing: transfers to a service provider
  acting on your behalf, transfers the user explicitly initiates (sharing a photo to another app),
  legal requests, and fully anonymised data.
- **Ephemeral**: processed in memory only for that request and not stored.
- **Required vs optional**: optional only if the user can use the app without providing it.

## Data type categories

Location (approximate, precise) · Personal info (name, email, user IDs, address, phone, race and
ethnicity, political or religious beliefs, sexual orientation, other) · Financial info (payment
info, purchase history, credit score, other) · Health and fitness · Messages (emails, SMS/MMS,
other in-app messages) · Photos and videos · Audio · Files and docs · Calendar · Contacts ·
App activity (app interactions, in-app search history, installed apps, other user-generated
content, other actions) · Web browsing · App info and performance (crash logs, diagnostics,
other) · Device or other IDs.

## Purposes

App functionality · Analytics · Developer communications · Advertising or marketing · Fraud
prevention, security and compliance · Personalization · Account management.

## Common SDK notes

- Firebase Analytics: app interactions, device or other IDs; approximate location from IP.
- Crashlytics: crash logs, diagnostics, installation IDs.
- AdMob: device or other IDs (advertising ID), app interactions, diagnostics, approximate
  location; shared for advertising. Declare `com.google.android.gms.permission.AD_ID` when
  targeting Android 13+ and using the advertising ID.
- Payment gateways (bKash, Nagad, SSLCommerz, Stripe): read the provider's own disclosure. If the
  user pays in a web view or the provider's app, the gateway collects the card or wallet data.

Always check each SDK's published Data safety guidance; versions and settings change the answer.

## Account deletion requirement

If the app lets users create an account:
1. **In-app**: a clear path (for example Settings > Account > Delete account) that starts deletion.
2. **Web**: a public URL, entered in Play Console, where a user can request deletion without the
   app. It must name the app or developer as on Play, list the steps, say what data is deleted,
   what is kept and for how long.
3. Deleting the account deletes its data (or anonymises it). Temporary deactivation alone does not
   meet the requirement.

Web page outline:
```text
Delete your <App> account
1. Open <App> > Settings > Delete account, or email support@example.com from your registered address
   with the subject "Delete my account".
2. We confirm within 7 days and delete your profile, entries and uploaded files within 30 days.
3. We keep payment records for <N> years where tax law requires it.
```

## Privacy policy outline

1. Who we are (developer name exactly as on Play, contact email, address if organization)
2. What data we collect and why (match the Data safety form, including SDKs)
3. Third parties and SDKs (name them: Firebase, AdMob, ...), with links to their policies
4. Retention and deletion (link to the deletion page)
5. Security measures
6. Children (if the app is not for children, say so; if it is, Families policy applies)
7. Your rights and how to exercise them; changes to this policy; effective date

Host it on a public HTTPS page (not a PDF, not a Google Doc that requires sign-in, not geo-blocked).
