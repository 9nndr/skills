# Rejection map and appeal templates

| Policy area (email wording) | Where to look | Typical fix |
| --- | --- | --- |
| Metadata, Misleading claims, Store listing | Title, short and full description, screenshots, icon, all languages | Remove ranking/price/promo words, testimonials, unrelated keywords; show real UI |
| User Data, Data safety | Data safety form vs SDKs and app behaviour, privacy policy | Re-run the Data safety mapping; update policy; add account deletion |
| Permissions (SMS, location, all files, photo/video, packages) | Merged manifest of every active release on every track | Remove with tools:node="remove" or submit the declaration with a video |
| Deceptive behaviour | App does not do what the listing says; hidden features; fake system UI | Align listing with functionality; remove misleading UI |
| Impersonation, Intellectual property | App name, icon, brand names, logos, content | Rename; remove third-party marks or attach written permission |
| Broken functionality, Minimum functionality | Crashes on review device, login wall without test account, webview-only app | Fix crashes; provide test credentials in App access; add real native value |
| Ads policy | Interstitials at launch or exit, ads covering content, accidental clicks | Follow ad placement rules; frequency caps |
| Financial services, Personal loans | Declaration form, licences, loan terms in listing | Organization account, licence documents, APR and repayment terms |
| Families / Target audience | Target age, ads SDKs, data from children | Correct target audience; certified ad SDKs only; no ID collection from children |
| Target API level | targetSdkVersion in build | Raise to the required level; test behaviour changes |
| Account deletion | No in-app or web deletion path | Add both and enter the URL in Data safety |

Also remember: a policy issue can come from an old release still active in an internal, closed
or open testing track. Replace or deactivate those releases too.

## Reviewer note (after fixing)

```text
Hello Google Play team,

Thank you for the review. For version <code> we fixed the issue reported under <policy>:
- <change 1, where it can be seen>
- <change 2>
Older releases on <track> were replaced. Test login (if needed): provided in App content > App access.

Regards,
<developer name>
```

## Appeal (when the finding is wrong)

```text
Policy: <policy name>   App: <package name>   Version: <code>

We believe this decision was made in error. <One sentence on what the app does.>
The finding says <quote>. In our app, <fact>. You can verify this by <steps>, see <video or
screenshot link>. <Documents attached, e.g. trademark permission dated ...>

We are happy to make further changes if needed.
```

Rules: one appeal per decision, no copy-paste of the policy back at the reviewer, no threats or
emotional language, no invented documents. If a suspension involves payments or identity,
answer exactly what is asked and keep copies of everything sent.
