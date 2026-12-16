# Game Shipping Skills

Five agent skills covering the parts of a mobile game that are not the game: money, identity, and
the two app stores.

Extracted from a shipped Godot 4 title on Google Play (children's education game, one-time
purchase unlocks, no ads, Families policy) and generalized. The patterns are engine-neutral; the
worked code examples are GDScript with porting notes for Unity, Flutter and React Native.

| Skill | Use it for |
|---|---|
| **game-iap** | Play Billing and StoreKit 2, entitlements that work offline, restore and refunds, receipt validation, sandbox testing |
| **game-ads** | AdMob and mediation, format and placement design, UMP consent, ATT, COPPA and the Play Families ads policy |
| **app-auth** | SSO (Apple, Google Credential Manager, passkeys) and manual sign-up, Play Games v2 and Game Center, guest→account migration, mandatory account deletion |
| **store-listing** | listing text and ASO, exact asset pixel specs for both stores, automated screenshot pipelines, age ratings and privacy declarations |
| **store-release** | keystores and Play App Signing, AAB and IPA builds, tracks and TestFlight, staged rollout, CI automation, rejection recovery |

Each skill is a `SKILL.md` that an agent loads for routing and decisions, plus `references/` files
it opens only when the task needs that depth.

## Install

**Any agent, via the skills CLI:**

```bash
npx skills add thomaslimited/game-shipping-skills
# one skill only:
npx skills add thomaslimited/game-shipping-skills --skill game-iap
```

**Claude Code, as a plugin:**

```
/plugin marketplace add thomaslimited/game-shipping-skills
/plugin install game-shipping-kit@game-shipping-skills
```

Both read the same `skills/<name>/SKILL.md` layout, so the repository serves either path with one
copy of the content.

## Scope

These skills carry **decisions and policy**, not SDK tutorials. They tell an agent which product
choice to make, which API is current, which rule causes a rejection, and which failure mode has no
test — and they defer to the vendor documentation for signatures that change monthly.

Store specifications, policy dates and SDK version requirements were verified on **2026-09-24**.
Each file names its sources. Platform rules move; re-check the linked page before a launch rather
than trusting a table in a repository.

## What is deliberately not here

- Engine, rendering and gameplay code — out of scope
- Web payment processors (Stripe, Paddle and similar). Both stores require their own IAP for
  digital content, so those belong to a web-commerce skill, not this one
- Live-ops, user acquisition and ad-network buying
- Backend infrastructure beyond the parts that receive purchase and identity callbacks

## Contributing

Keep the split: `SKILL.md` holds routing, decisions and the rules that bite; `references/` holds
the depth. If a fact has a date or a version number attached, cite the source and update the
`specs-verified` field in the frontmatter when you re-check it.

## License

MIT
