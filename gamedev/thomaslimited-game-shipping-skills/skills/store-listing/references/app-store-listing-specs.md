# App Store listing specs

Verified 2026-09-24 against
[App Store Connect screenshot specifications](https://developer.apple.com/help/app-store-connect/reference/screenshot-specifications/).

## Text fields

| Field | Limit | Editable without a review? |
|---|---|---|
| App name | 30 chars | no (version-scoped) |
| Subtitle | 30 chars | no |
| Promotional text | 170 chars | **yes** — the only field you can change any time |
| Keywords | 100 chars total | no |
| Description | 4000 chars | no |
| What's New | 4000 chars | no |

Keyword field rules that waste characters if you get them wrong:

- comma-separated, **no space after the comma** — every space costs one of your 100
- do not repeat words already in the name or subtitle; Apple indexes those separately
- singular only; Apple handles most plural matching
- no competitor brand names (rejection), no "app", no category name that is already implied

Use **promotional text** for anything time-bound (an event, a sale, a new mode) because it does
not need a review.

## Icon

1024 × 1024 px, PNG or JPEG, **no alpha channel, no transparency, no rounded corners**. Apple
applies the mask. Flat, no drop shadow. It must be legible as a 60 px home-screen icon — check at
that size before you commit.

## Screenshots

1–10 per size. `.png`, `.jpg` or `.jpeg`. **No alpha.** If you omit a size, Apple scales down from
a larger one, so in practice you supply the largest of each family.

### iPhone

| Display | Portrait | Landscape | Devices |
|---|---|---|---|
| 6.9" | 1320 × 2868 | 2868 × 1320 | iPhone 16/17/18 Pro Max class |
| 6.5" | 1284 × 2778 or 1242 × 2688 | 2778 × 1284 / 2688 × 1242 | 14 Plus, 13/12 Pro Max, XS Max, XR |
| 6.3" | 1179 × 2556 | 2556 × 1179 | 16 Pro, 15 Pro, 14 Pro, 17 |
| 6.1" | 1170 × 2532 | 2532 × 1170 | 14, 13, 12, X, XS, 16e |
| 5.5" | 1242 × 2208 | 2208 × 1242 | 8 Plus and older |
| 4.7" | 750 × 1334 | 1334 × 750 | 8, SE 2nd/3rd gen |

**Required**: the 6.5" set, *unless* you provide the 6.9" set. Supplying 6.9" alone is the normal
modern choice — everything smaller is scaled from it.

### iPad

**Required if the app runs on iPad.** There is no way around this; an iPad-compatible app without
iPad screenshots cannot be submitted.

| Display | Portrait | Landscape |
|---|---|---|
| 13" | 2064 × 2752 | 2752 × 2064 |
| 12.9" | 2048 × 2732 | 2732 × 2048 |
| 11" | 1488 × 2266 | 2266 × 1488 |
| 10.5" | 1668 × 2224 | 2224 × 1668 |
| 9.7" | 1536 × 2048 | 2048 × 1536 |

### Other platforms

| Platform | Size | Required |
|---|---|---|
| Mac | 1280×800, 1440×900, 2560×1600 or 2880×1800 (16:10) | yes |
| Apple TV | 1920×1080 or 3840×2160 | yes |
| Vision Pro | 3840×2160 | yes |
| Apple Watch | 422×514 down to 312×390 by model | yes |

## App previews (video)

- up to 3 per localization per device size
- 15–30 seconds
- must be captured from the app itself; no fabricated footage, no hands, no device frames
- the poster frame is chosen by you and is what most people actually see

## Age rating, 2026

Apple's system now spans **4+ / 9+ / 13+ / 16+ / 18+**, with additional content questions
(including social-media questions switched on 9 July 2026 and required from September 2026).

The **Declared Age Range API** (iOS/iPadOS/macOS) lets a parent share a child's age range — not a
birth date — with apps that request it. Rollout is jurisdictional: new accounts in Utah from
6 May 2026 and Louisiana from 1 July 2026, and since 24 Feb 2026 Apple blocks 18+ downloads for
unverified users in Brazil, Australia and Singapore. If your app has age-conditional behaviour,
read the declared range rather than asking the user.

## Kids Category

Opting in brings: no behavioural advertising, no third-party analytics without consent, parental
gates on purchases and external links, and a stricter review. It also brings the parents who
browse that category. Decide deliberately — you cannot casually switch it on and keep an ad SDK.

## Review Information

Fill the demo account, notes and contact fields properly. A reviewer blocked by a login, a parent
gate or a paywall with no way through will reject rather than investigate. For a game with a
parent gate, tell them the answer.
