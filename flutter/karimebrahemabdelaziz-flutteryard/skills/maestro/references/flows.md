# Maestro flows for Flutter — reference

Verified against Maestro 2.6.x. Use the MCP `cheat_sheet` tool for exact syntax rather than recalling it.

## Command inventory

```
addMedia            assertNoDefectsWithAI  assertNotVisible   assertScreenshot
assertTrue          assertVisible          assertWithAI       back
clearKeychain       clearState             copyTextFrom       doubleTapOn
eraseText           evalScript             extendedWaitUntil  extractTextWithAI
hideKeyboard        inputText              killApp            launchApp
longPressOn         openLink               pasteText          pressKey
repeat              retry                  runFlow            runScript
scroll              scrollUntilVisible     setAirplaneMode    setClipboard
setLocation         setOrientation         setPermissions     startRecording
stopApp             stopRecording          swipe              takeScreenshot
tapOn               toggleAirplaneMode     travel             waitForAnimationToEnd
```

The four that matter most for motion verification: **`waitForAnimationToEnd`**, **`startRecording`**,
**`takeScreenshot`**, **`assertScreenshot`**.

## Skeleton: verify an animated interaction

```yaml
appId: com.example.myapp
---
- launchApp:
    clearState: true

- startRecording: build/maestro/checkout_sheet

# Reach the state under test
- tapOn:
    id: "cart_open_button"
- waitForAnimationToEnd

# Beat 1 — before
- takeScreenshot: build/maestro/sheet_closed

# Trigger the motion
- swipe:
    from:
      id: "cart_sheet_handle"
    direction: UP

- waitForAnimationToEnd

# Beat 2 — after
- takeScreenshot: build/maestro/sheet_open

# Assert the OUTCOME, not that something moved
- assertVisible:
    id: "checkout_submit_button"
- assertNotVisible:
    id: "cart_sheet_handle"

- stopRecording
```

## Selectors, best to worst

1. `id:` — the `Semantics(identifier:)` you set deliberately. Stable across copy and locale changes.
2. `text:` — fine for assertions on user-visible copy; **breaks under localisation**. Never use it as
   the primary selector in a project that ships more than one locale.
3. `point:` / coordinates — last resort. Breaks on every device size. If you need coordinates, the
   widget is missing semantics; fix that instead.

```yaml
- tapOn:
    id: "product_card_0"
- assertVisible:
    text: "Added to cart"
- tapOn:
    below:
      id: "section_header"
    index: 2
```

## Waiting

Maestro auto-waits for the screen to settle, so most flows need no explicit waits.

```yaml
- waitForAnimationToEnd                    # settle before a screenshot beat
- waitForAnimationToEnd:
    timeout: 5000
- extendedWaitUntil:
    visible:
      id: "order_confirmation"
    timeout: 20000                         # network-bound, not animation-bound
```

Never insert blind sleeps to "make it pass" — that hides the race instead of fixing it.

## Visual regression

```yaml
- assertScreenshot: baselines/sheet_open
```

Complements goldens rather than replacing them: goldens catch widget-level rendering in isolation,
`assertScreenshot` catches full-screen composition on a real device — status bar, safe areas, system
font scaling, platform chrome.

Baselines are device- and OS-specific. Pin the device in CI or they will thrash.

## Reusable subflows

```yaml
# .maestro/subflows/login.yaml
appId: com.example.myapp
---
- tapOn: { id: "email_field" }
- inputText: ${EMAIL}
- tapOn: { id: "submit" }
- extendedWaitUntil:
    visible: { id: "home_screen" }
    timeout: 15000
```

```yaml
- runFlow:
    file: subflows/login.yaml
    env:
      EMAIL: "test@example.com"
```

## Layout

```
.maestro/
├── config.yaml
├── subflows/
│   ├── login.yaml
│   └── seed_cart.yaml
├── checkout_sheet.yaml
└── baselines/
    └── sheet_open.png
```

Save a flow once it's green. The verification you did by hand becomes a regression test at no extra
cost — that is the main reason to author flows rather than tapping through the viewer.

## Flutter gotchas

- **No semantics, no element.** `Key`/`ValueKey` are invisible to Maestro. Add `Semantics(identifier:)`.
- **Debug mode lies about motion.** Verify in `--profile`.
- **First-run shader jank** is real in profile/release and absent in debug. A stutter that only
  happens once is a shader issue, not a curve issue.
- **`clearState: true`** at flow start, or yesterday's app state will make today's flow flaky.
- **RTL is a separate run.** Locale-switch and re-run; mirrored layouts break independently.
