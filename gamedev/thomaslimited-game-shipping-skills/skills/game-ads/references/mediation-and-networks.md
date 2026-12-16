# Mediation and ad networks

## When mediation pays for itself

Mediation exists to make networks compete for each impression. That only helps if there is enough
inventory for competition to matter.

| Daily impressions | Recommendation |
|---|---|
| < ~50k | AdMob alone. Extra SDKs add size, crashes, consent surface and review risk for a few percent. |
| 50k – 500k | Mediation with bidding, 3–5 networks. Expect a real lift. |
| > 500k | Mediation plus a dedicated UA/monetization person. The tooling stops being the bottleneck. |

## Platforms

| Platform | Notes |
|---|---|
| **AdMob mediation** | Simplest if you are already on AdMob. Bidding plus waterfall. Fine for most games. |
| **AppLovin MAX** | The common choice at scale. Strong bidding, good reporting, free. Heavier SDK footprint. |
| **Unity LevelPlay (ironSource)** | Natural for Unity games; LevelPlay and Unity Ads are one stack now. |
| **Liftoff / Vungle, Chartboost, Mintegral** | Usually demand sources inside a mediation stack rather than the stack itself. |

Do not run two mediation platforms at once. It is a recurring idea and it always produces
double-counted impressions and unexplainable revenue.

## Bidding vs waterfall

- **Waterfall**: networks are tried in a fixed order by historical eCPM. Simple, but stale — a
  network willing to pay more today still sits below one with a better average.
- **Bidding (in-app header bidding)**: networks bid in real time per impression. Higher yield,
  less manual tuning, and the default recommendation.

Practical stance: put every network that supports bidding into the bidding layer, and keep a short
waterfall underneath only for networks that do not. Resist the urge to hand-tune twenty waterfall
tiers; the effort/return is poor and the configuration rots.

## What actually moves revenue

Ranked by observed impact, highest first:

1. **Format mix.** Adding rewarded to a banner-only game typically dwarfs any mediation tuning.
2. **Placement and frequency.** See `placement-and-economics.md`.
3. **Consent rate.** Non-personalized ads pay a fraction of personalized. A better consent
   message legitimately raises revenue — a *dark-patterned* one gets you removed.
4. **Geo mix.** Determined by user acquisition, not by the SDK. Tier-1 eCPMs can be 10–20× tier-3.
5. **Mediation configuration.** Real, but last on this list. People do it first.

## Integration hygiene

- **Wrap the SDK.** One `AdService` with `isReady`, `load`, `show(onEarned)`. Every call site goes
  through it. Swapping mediation later then touches one file instead of forty.
- **Version-pin adapters** and update them together with the mediation SDK. Mismatched adapter and
  network SDK versions are the top crash source in this area.
- **Each added network is a privacy declaration change.** New SDK → re-check the data-safety form,
  the privacy policy's third-party list, and (for a kids' app) whether it is on Google's
  self-certified list at that version.
- **Check the size cost.** Five adapters plus five network SDKs can add 10–20 MB to the download,
  which measurably reduces install conversion in emerging markets.
- **Test with each network's test mode**, not just AdMob's. A waterfall that has never served a
  real Vungle ad in development will fail in production in a way you cannot reproduce.

## Reporting sanity checks

Impressions in your analytics should be within a few percent of the network dashboards. Persistent
gaps mean:

- ads shown but not counted (your event fires on `load` instead of `onAdShowed`)
- ads counted but not shown (impression logged on request)
- a network dropped from the waterfall silently due to a broken adapter

Reconcile once a week for the first month. After that, alert on a >10% day-over-day divergence.
