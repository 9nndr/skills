# Game identity, guest accounts and save migration

## Three layers of identity, kept separate

| Layer | Owner | Example |
|---|---|---|
| **Platform identity** | the store | Play Games player, Game Center `GKLocalPlayer` |
| **Account identity** | you | your `user_id`, reachable from any platform |
| **Profile / save slot** | the device or the account | "Mai, grade 3" — several per account in a family game |

Play Games Services v2 deliberately **decouples platform identity from in-game identity**. It
signs the player into Play Games; it does not give you a cross-platform account. Conflating the
two is how a player who switches to iPhone loses everything.

Keep all three even if two are currently trivial. Collapsing them is a one-line change; splitting
them later is a migration.

## Play Games Services v2

- v1 SDK and APIs were deprecated after September 2025; the deprecated APIs are **removed from the
  SDK from 15 June 2026**. If a project still calls `GoogleSignInClient` for games, it is on
  borrowed time.
- v2 signs in automatically at launch — there is no sign-in button in the normal case, and you
  should not build one.
- To get a server-usable identity you request a server auth code and exchange it on your backend,
  or you use Credential Manager's Google ID token separately.
- Saved Games gives cloud save for free, including conflict metadata. For a single-player game
  this is often the whole "account system" you need.

## Game Center

- `GKLocalPlayer.local.authenticateHandler` must be set early; it may present a view controller.
- `gamePlayerID` is stable per player per developer team. `teamPlayerID` is stable across your
  team's games — use that one for cross-game identity.
- `fetchItems(forIdentityVerificationSignature:)` gives you a signature your server can verify to
  trust the identity.
- iCloud key-value store or CloudKit covers cloud save without any account of yours.

## Guest → account upgrade

The flow that preserves retention:

```
play immediately as guest (local save, local profile id)
   ↓ player taps "save my progress" / reaches a cross-device feature
sign in
   ↓
   ├─ account has NO existing progress  → attach local save to account. Done.
   └─ account HAS existing progress     → CONFLICT. Ask.
```

**Never auto-resolve a conflict silently.** The player knows which one they want; you do not.

### Conflict dialog that works

Show both sides with facts a player can judge — not timestamps alone:

```
   This device            Your account
   Level 42               Level 17
   3 areas unlocked       1 area unlocked
   Last played today      Last played 3 weeks ago

   [Keep this device]  [Keep account]  [Cancel]
```

Rules:

- **Always back up the discarded side** before overwriting, keyed by user and timestamp, kept for
  at least 30 days. The support ticket "I picked wrong" arrives within hours of launch.
- **Entitlements are never a conflict** — purchases merge as a union, always. The player paid for
  both sides.
- Currency and consumables: union is wrong (duplication exploit), max is usually right, sum is
  sometimes right for a soft currency that cannot be farmed by reinstalling. Decide per resource
  and write it down.
- Make the merge **idempotent and versioned**: a save schema version on both sides, and a merge
  that can be re-run after a crash without double-applying.

### If your backend supports linking

Firebase and Supabase let an anonymous user be *linked* to a provider, keeping the same uid. Use
it for the no-conflict case — it avoids copying anything. Linking fails when the provider account
already exists; that failure is exactly the conflict branch above, so handle it rather than
surfacing the raw error.

## Multiple profiles on one device

Common in children's and family games: several siblings, one tablet.

- Profile switching must not require re-auth.
- Entitlements belong to the **device/account**, not the profile — one purchase, all siblings.
- Progress belongs to the **profile**.
- Deleting a profile must not delete entitlements, and deleting the account must delete every
  profile (see the deletion reference).

## Testing the migration

These are the cases that break in production:

- [ ] guest with progress → new account (no existing data)
- [ ] guest with progress → account that already has more progress
- [ ] guest with progress → account that already has less progress
- [ ] guest with a purchase → account with a different purchase (both must survive)
- [ ] sign in, sign out, sign in as someone else on the same device (no state leaks between them)
- [ ] the same account signed in on two devices, both playing, both syncing
- [ ] crash midway through the merge, then relaunch
- [ ] account deleted on the server while the device still holds a session
