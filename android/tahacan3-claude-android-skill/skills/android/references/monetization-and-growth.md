# Making money and finding users

How an app pays for itself and how people find it on Play. The code side of payments is in
`billing-and-subscriptions.md`, the rules in `policy-and-compliance.md`. Numbers below were checked in December 2026
and change often: confirm fees on the Play Console Help page "Service fees" and tax rules in the payments profile
before quoting them to the user. Tax and company questions go to an accountant.

## Pick the model before the code

| Model | Fits when | Watch out for |
| --- | --- | --- |
| Free, no money | Hobby, portfolio, a tool for a small group | Server costs still exist: keep it offline-first or cap use |
| Paid up front | A tool people know they want; no server | Few installs; a free app can never become paid later |
| One-time unlock (free + Pro) | Most small utilities: core free, extras paid | Decide what is free early; taking features away later angers users |
| Subscription | Ongoing value or ongoing costs (sync, AI, content) | Users expect new value every month; churn; a server to verify purchases |
| Ads | Many casual users, short sessions | Hurts experience and ratings; consent screens in the EU; Families rules for kids |
| Ads + "remove ads" purchase | Casual apps with a loyal minority | Both sets of rules apply |

Rules of thumb:

- Anything that costs money per use (AI calls, SMS, storage) needs income per user or a hard cap; never a free
  unlimited tier backed by a paid API.
- Free trials raise conversion for subscriptions; ask for payment details at the start (Play handles it) and remind
  before the trial ends.
- Price for the country: Play converts a base price into local prices, but check the large markets by hand
  (Turkey, India, Brazil often need lower prices than a straight conversion).

## What Play takes (December 2026)

After the March 2026 settlement with Epic Games, Google announced a new fee structure, rolling out by region: the US,
UK and EEA by 30 June 2026, Australia by 30 September 2026, Japan and Korea by 31 December 2026, the rest of the
world by 30 September 2027. As announced:

- Recurring subscriptions: 10% service fee.
- Other in-app purchases: 20% for new installs; lower rates in some programs (Apps Experience Program, Play Games
  Level Up).
- A separate billing fee (5% in the US, UK and EEA) when the purchase goes through Play Billing; other billing
  options exist in some regions.
- Reports disagree on the rate for a developer's first USD 1 million a year. Read the current table before quoting.

Until the new structure reaches a country, the older fees apply there (15% for subscriptions and for the first
USD 1 million of other sales, under the earlier program). When in doubt, model the price with the higher fee.

## Tax and payouts

- **Payments profile.** Selling anything needs a payments (merchant) profile with legal name, address, bank
  account and tax information. Personal accounts sell under the developer's own name, shown to buyers.
- **Sales tax.** In many countries (including the EU) Google sets, collects and pays VAT or GST itself and pays out
  the rest. Elsewhere the developer must set tax rates in the payments profile and keep them current. Check the
  "Manage sales tax" page for each launch country.
- **Withholding tax.** Some countries withhold tax from the developer's earnings; the only way to avoid it there is
  not to distribute in that country.
- **Income tax.** Payouts are income in the developer's own country (sole trader, company, or exemption rules).
  Ask an accountant before the first payout, not after.

## Getting found: the store listing

The listing is the app's only ad for most installs. Write it for a stranger who has never heard of the app.

- **Title** (30 characters): the name plus the main job when the name alone does not say it ("Tally: habit
  tracker"). No "best", "free" or emoji; Play rejects them.
- **Short description** (80 characters): one plain promise. **Full description**: what it does, for whom, the three
  main features, what is free and what is paid, the privacy stance. Use the words users search for, naturally;
  keyword stuffing is against policy.
- **Icon**: one simple shape, readable at 48 px, no text.
- **Screenshots**: the first two decide most installs. Real screens with one short caption each, the main benefit
  first. Show the app in the user's language for each translated listing.
- **Feature graphic and video** are optional; a short video helps for apps that are hard to explain.
- **Translations**: translate the listing for each launch language even before the app itself is translated.

### Testing the listing

Play Console > Grow > Store presence:

- **Store listing experiments**: A/B test the icon, screenshots and texts; up to two variants per experiment.
  Measure retained first-time installers, not just installs. Test one change at a time; experiments stop after
  six months.
- **Custom store listings**: a different listing per country, for pre-registration, or for an ad campaign, each
  with its own URL.

## After launch: keeping users

- **Ratings.** Ask with the In-App Review API at a happy moment (after a task succeeds), never after an error or at
  first launch, and never ask only happy users or reward ratings (both against policy). Reply to reviews; a reply
  often turns a one-star into an update.
- **Android vitals.** High crash or ANR rates lower visibility; keep them under Play's bad-behaviour thresholds
  (`performance-and-stability.md`).
- **Retention before acquisition.** Look at day 1 and day 7 retention in Play Console before spending on ads; ads
  for an app people leave only buy uninstalls.
- **Subscriptions.** Watch churn, failed renewals (grace period and account hold) and win-back offers
  (`billing-and-subscriptions.md`).
- **Updates.** A regular update with a clear "What's new" text keeps the listing fresh and brings lapsed users back.
