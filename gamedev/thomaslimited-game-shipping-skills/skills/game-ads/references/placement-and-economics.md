# Placement design and ad economics

## The only equation that matters

```
ARPDAU = impressions per DAU × eCPM / 1000
LTV    = ARPDAU × average lifetime days (a retention function)
```

Raising impressions per DAU raises the first line and lowers the second. Most teams optimize the
first and discover the damage to the second a month later, by which point the cohort is gone.

**Measure every ad change against D1/D7 retention, not against daily revenue.**

## Placement rules

### Rewarded — design the offer, not the ad

Good rewarded offers share a shape: the player already wants something specific, right now, and
the alternative is waiting or losing.

| Good | Why |
|---|---|
| Continue after failing a run | highest intent moment in the game |
| Double the reward on the results screen | the reward is already concrete |
| A hint on a hard level | solves the frustration instead of monetizing it |
| Skip a timer | the player self-selects as impatient |

| Bad | Why |
|---|---|
| Reward for watching with no context ("free coins!") | trains ad-watching as a chore, low conversion |
| Reward that breaks the economy (skip 10 levels) | destroys the progression you are selling |
| Reward gated behind a full-screen takeover | now it is an interstitial wearing a costume |

Always show what will be granted **before** the ad starts, and grant it visibly after.

### Interstitial — cap hard

Baseline to start from and then tune with retention data:

- never in the first session
- never before the player's first meaningful action
- minimum 3 minutes between full-screen ads
- minimum 3 completed levels/runs between interstitials
- never after a loss immediately followed by a rewarded "continue" offer (the player sees two
  ad walls at the worst moment)
- never on app start (this is both a retention disaster and an App Store rejection risk)

### Banner — treat as layout, not as revenue

Banners pay little and cost screen space permanently. If you use them:

- only on menu/low-attention screens
- anchored, with the safe area accounted for, and with the game layout adjusted so nothing sits
  under them
- never adjacent to a button the player taps repeatedly

If the banner forces a layout compromise on the main gameplay screen, delete it. The revenue will
not cover the UX debt.

### App open — the narrow case

Legitimate: the player returns after a long background and sees one ad while the game reloads.
Illegitimate and a rejection risk: an ad on cold start before your own content has ever appeared.
Cap it to once per session and require a real backgrounding.

## Ads plus IAP

The two are not opposites, but they interact:

- **Remove-ads must exist** if the game shows forced formats. It is the most reliable first
  purchase, and it converts players who will never buy content.
- Decide explicitly whether remove-ads also disables **rewarded** offers. Recommendation: keep
  rewarded available (players who paid still want the rewards) but state this clearly on the
  store page and in the purchase description, or you will get "I paid and still see ads" reviews.
- Never show an interstitial to a player who just completed a purchase. Suppress full-screen ads
  for some minutes after any successful purchase.
- Track ARPDAU split by payer status. If ads to payers earn less than the purchases they
  suppress, turn them off for payers.

## Kids' games specifically

Ads in a children's game are a product-level decision, not a placement one. The combination of
Play Families rules, Apple's Kids Category restrictions, non-personalized-only eCPMs and parent
expectations means:

- eCPM is low because personalization is off by policy
- forced formats draw complaints from parents, and complaints draw policy review
- a single inappropriate ad slipping through costs more than a year of the revenue

The defensible model for a kids' game is a **one-time unlock, no ads at all**. If ads must exist,
use only rewarded, only behind the parent-visible part of the app, with `G`-rated content and a
certified SDK.

## Instrumentation to add before launch

Log these with a session id, or you will be unable to diagnose anything later:

- `ad_requested` / `ad_loaded` / `ad_failed(code)` / `ad_shown` / `ad_clicked` / `ad_reward_earned`
- placement name and format on every event
- time since session start and since last full-screen ad
- payer status and remove-ads entitlement

Fill rate = loaded / requested. Show rate = shown / loaded. A low show rate with a healthy fill
rate means you are preloading ads you never display — wasted requests that degrade your eCPM.
