# Reference implementation

Extracted from a shipped Godot 4 game (a paid-unlock children's maths game on Google Play). The
GDScript is the worked example; the structure transfers directly to Unity, Flutter and React
Native — see [Porting](#porting) at the end.

## The interface

```gdscript
class_name StoreBackend
extends RefCounted
## Interface for payment providers. Results arrive through signals because real
## stores answer asynchronously.

## sku, success, error ("" on success; "cancelled" when the user backs out)
signal purchase_finished(sku: String, success: bool, error: String)
## COMPLETE list of owned SKUs reported by the store (restore / startup sync).
signal purchases_synced(skus: PackedStringArray)
## Store-side sync failed (offline etc.); cached entitlements stay untouched.
signal sync_failed(error: String)
## sku -> localized price string from the store.
signal prices_loaded(prices: Dictionary)
## The store became usable (or stopped being usable) for purchases.
signal availability_changed(available: bool)

func backend_name() -> String: return "none"
func is_available() -> bool: return false
func start() -> void: pass
func purchase(sku: String) -> void:
    purchase_finished.emit(sku, false, "unavailable")
func restore() -> void:
    sync_failed.emit("unavailable")
```

The base class is not abstract on purpose: it *is* the null backend. Desktop and web release
builds use it unchanged and simply sell nothing.

## Backend selection

```gdscript
func _ready() -> void:
    entitlements = Entitlements.new(SaveService.owned_skus())
    if GooglePlayBillingBackend.is_supported():
        use_backend(GooglePlayBillingBackend.new())
    elif OS.is_debug_build():
        var fake := FakeStoreBackend.new()
        fake.owned = entitlements.owned.duplicate()
        use_backend(fake)
    else:
        use_backend(StoreBackend.new())   # release desktop/web sells nothing
```

Debug builds getting the fake backend is what makes the paywall clickable during development and
during automated screenshot capture.

## The service

```gdscript
var backend: StoreBackend
var entitlements := Entitlements.new()
var prices := {}
## SKUs bought after the pending sync was requested; a late sync must keep them.
var _granted_since_sync: PackedStringArray = []


func purchase(sku: String) -> void:
    if entitlements.is_covered(sku):
        purchase_result.emit(sku, false, "already_owned")
        return
    backend.purchase(sku)


func _on_purchase_finished(sku: String, success: bool, error: String) -> void:
    if success and Entitlements.is_known_sku(sku):
        entitlements.add(sku)
        if not _granted_since_sync.has(sku):
            _granted_since_sync.append(sku)
        SaveService.set_owned_skus(entitlements.owned)
        entitlements_changed.emit()
    purchase_result.emit(sku, success, error)


## The store is the source of truth when reachable (this is how refunds arrive).
func _on_synced(skus: PackedStringArray) -> void:
    var known := PackedStringArray()
    for s in skus:
        if Entitlements.is_known_sku(s):
            known.append(s)
    # A purchase that completed while this sync was in flight is missing from it.
    for s in _granted_since_sync:
        if not known.has(s):
            known.append(s)
    _granted_since_sync = PackedStringArray()
    var changed := known != entitlements.owned
    entitlements = Entitlements.new(known)
    if changed:
        SaveService.set_owned_skus(known)
        entitlements_changed.emit()
    restore_result.emit(true)


func _on_sync_failed(_error: String) -> void:
    # Offline: keep cached entitlements. Never downgrade a paying player.
    restore_result.emit(false)
```

Four details worth copying exactly:

1. **`is_covered` before `purchase`** — a bundle owner tapping a sub-product must not be charged.
2. **Unknown SKUs are filtered out** on sync. A product you removed from the catalog but the
   store still reports must not crash the entitlement model.
3. **`_granted_since_sync`** — the race described in the main skill. Purchase completes at t=1,
   a sync requested at t=0 answers at t=2 without it, player loses the purchase.
4. **`changed` check before saving** — sync runs at every launch; without it you rewrite the save
   file on every boot.

## Price fallback

```gdscript
## Store price, or the home-market list price while the store has not answered.
## Other players see no price until the store does — their currency is unknown offline.
func price_label(sku: String) -> String:
    if prices.has(sku):
        return prices[sku]
    if not NumberFormat.is_vi():
        return ""
    return "%s ₫" % NumberFormat.int_label(int(Entitlements.product(sku).get("price_vnd", 0)))
```

## The fake backend

```gdscript
class_name FakeStoreBackend
extends StoreBackend

var owned: PackedStringArray = []
var available := true
var fail_next := ""        # set to an error string to simulate a failure
var offline := false

func is_available() -> bool: return available

func start() -> void:
    availability_changed.emit(available)
    restore()
    prices_loaded.emit(_fake_prices())

func purchase(sku: String) -> void:
    if fail_next != "":
        var e := fail_next
        fail_next = ""
        purchase_finished.emit(sku, false, e)
        return
    if not owned.has(sku):
        owned.append(sku)
    purchase_finished.emit(sku, true, "")

func restore() -> void:
    if offline:
        sync_failed.emit("offline")
        return
    purchases_synced.emit(owned)
```

Tests you get from this, all runnable in CI:

| Test | Setup | Expected |
|---|---|---|
| Offline keeps content | own X, `offline = true`, `restore()` | X still owned |
| Refund removes content | own X, remove from `owned`, `restore()` | X gone, save updated |
| Race keeps purchase | `restore()` then `purchase(Y)` then emit stale sync without Y | Y still owned |
| Bundle covers parts | own bundle, `purchase(part)` | `already_owned`, store never called |
| Cancel is not an error state | `fail_next = "cancelled"` | no entitlement, no error dialog |
| Unknown SKU ignored | sync returns `"ghost"` | filtered, no crash |

## Porting

| Concept | Godot | Unity | Flutter | React Native |
|---|---|---|---|---|
| Async result | signal | `event` / `UnityEvent` | `Stream` | event emitter |
| Play Billing bridge | `GodotGooglePlayBilling` plugin | Unity IAP / `Google.Play.Billing` | `in_app_purchase` | `react-native-iap` |
| StoreKit bridge | iOS plugin | Unity IAP | `in_app_purchase` | `react-native-iap` |
| Local entitlement cache | save file | `PlayerPrefs` (weak) or file | `shared_preferences` / file | MMKV / file |

The interface, the four-state offline table and the fake backend are identical everywhere. Only
the bridge class changes. If a plugin's API forces you to restructure the service, wrap the plugin
instead of bending the service.
