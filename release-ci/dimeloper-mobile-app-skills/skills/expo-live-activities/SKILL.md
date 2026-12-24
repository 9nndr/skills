---
name: expo-live-activities
description: Build iOS Live Activities, home-screen widgets and an Apple Watch app with complications for an Expo app, and keep them correct across processes and devices. Covers choosing between expo-widgets and @bacons/apple-targets with a local Expo module, the ActivityKit lifecycle (start in the foreground before slow work, one activity per record, push tokens, push-to-start on another person's phone straight through APNs, replacing an activity before iOS ends it at 8 hours, ending with a final state), actions on labelled LiveActivityIntent buttons, system timer styles, App Group storage shared with widgets, widget timelines that tick without reloads, and WatchConnectivity channels with a native delegate. Use when adding or debugging a Live Activity, a widget, a Watch app or complication in an Expo or React Native app, or when an activity stacks, sticks, never starts, or shows stale data.
---

# Live Activities, widgets and Watch from Expo

The JavaScript side of an Expo app is the easy half. A Live Activity, a widget
and a Watch complication each run in another process, on the system's
schedule, often while your JS is not running at all. Every rule below comes
from a bug where something looked fine in the app and was wrong on the Lock
Screen, the home screen or the wrist.

The example throughout is BabyTrack+, a baby tracker whose "Asleep now" Live
Activity runs on both parents' phones, with home-screen widgets and a Watch
app that logs entries.

## 0. Pick the route

| Need | Route |
| --- | --- |
| Display-only widgets and a Live Activity, layout in React | [`expo-widgets`](https://docs.expo.dev/versions/latest/sdk/widgets/): Expo UI components rendered as SwiftUI, no native code, a development build required. It starts, updates and ends Live Activities from JS and exposes push and push-to-start tokens. |
| Buttons that change data from the Lock Screen, a widget reading a shared database, a Watch app, complications, custom native sync | [`@bacons/apple-targets`](https://github.com/EvanBacon/expo-apple-targets) for the extension targets, written in Swift, plus a small local Expo module that gives JS the ActivityKit calls. |

Read `expo-widgets`' current docs before choosing: it is new and moving.
BabyTrack+ uses the second route because its Live Activity has an App Intent
button, its widgets read the app's SQLite file, and it has a Watch app. The
rest of this skill assumes that route, but sections 2 and 3 apply to both.

## 1. Project layout with `@bacons/apple-targets`

```
targets/
  _shared/                 # linked into the app and every target
    ActivityAttributes.swift
    WokeUpIntent.swift     # a LiveActivityIntent: compiled into app and widget
    SharedDB.swift
  widget/                  # type "widget": home-screen widgets and the Live Activity UI
    expo-target.config.js
  watch/                   # type "watch": the Watch app
  watch-widget/            # type "watch-widget": complications
modules/
  live-activity/           # local Expo module: start, renew, end, tokens
    expo-module.config.json
    index.ts
    ios/LiveActivityModule.swift
```

- Each folder under `targets/` has an `expo-target.config.js`; the plugin
  links it into the Xcode project on `npx expo prebuild --clean`. Re-run
  prebuild after changing a target config or `app.json`, and after adding,
  renaming or removing a file in `_shared`.
- `targets/_shared/` is linked into every target, and a `_shared/` folder
  inside one target links into that target and the app. App Intents used by
  a widget or a Live Activity button belong there: iOS runs a
  `LiveActivityIntent` in the app's process, and the widget needs the type to
  build the button.
- Put the App Group in `app.json` (`ios.entitlements` →
  `com.apple.security.application-groups`, conventionally
  `group.<bundle-id>`); targets that can use App Groups mirror it, and a
  target config can set it explicitly.
- Add `NSSupportsLiveActivities: true` under `ios.infoPlist`, and the push
  entitlement if the server will send ActivityKit pushes.
- **The `ActivityAttributes` type must match everywhere it is compiled**:
  ActivityKit pairs the app's activities with the widget's UI by that type,
  and the server's push payload uses the same keys. A local Expo module is a
  separate pod and cannot see the app target's `_shared` files, so it keeps
  its own copy. Keep the copies identical and add a test that fails when they
  drift (BabyTrack+ compares the two files in Jest).
- Never edit the generated `ios/` folder by hand; it is rewritten on every
  prebuild.

## 2. The Live Activity lifecycle

```mermaid
sequenceDiagram
    participant A as Parent A's phone
    participant S as Your server
    participant APNs
    participant B as Parent B's phone
    A->>A: save the sleep, then Activity.request (foreground only)
    A->>S: activity update token (pushTokenUpdates)
    B->>S: push-to-start token (pushToStartTokenUpdates, iOS 17.2+)
    S->>APNs: event "start" with attributes, content-state, alert
    APNs->>B: iOS starts the activity and wakes the app
    B->>S: new activity's update token, start no longer pending
    S->>APNs: event "update" to every update token (start time edited)
    Note over A,B: about 7 h 50 min after each activity started
    S->>APNs: push-to-start a replacement, then "end" the old token
    A->>A: open app renews its own copy the same way
    B->>B: "Woke up" button, tap twice: LiveActivityIntent ends it
    S->>APNs: event "end" with final state and dismissal-date
```

### Start it before any slow work

An app can start an activity only while it is in the foreground (ending and
updating also work from the background, and a `LiveActivityIntent` can start
one). A user who taps Save and locks the phone leaves you a few seconds. Call
`Activity.request` as soon as the record it shows is saved, before network
calls, WatchConnectivity or analytics. In BabyTrack+ the request ran after a
Watch message that took about 30 s to fail when the Watch was out of reach,
by which time the app was in the background, and no activity appeared, with
no error.

### One activity per record

Key every activity by the record it shows (an `entryId` attribute). A second
start for the same record returns the existing activity. A new record ends
whatever is still on the Lock Screen first, so cards never stack.

### Report tokens, and expect them to change

Observe `pushTokenUpdates` on every activity, including ones a push started,
through `Activity.activityUpdates`, and `pushToStartTokenUpdates` for the
app. Send each token to your server with the record id. The token is not
available right after `request`, and it can change during the activity's
life: replace the old one on the server when a new one arrives.

### Push-to-start on another device: straight to APNs

Expo's push service sends ordinary notifications; to start, update or end a
Live Activity from a server, send an ActivityKit push to APNs yourself with a
token-based (`.p8`) key. The essentials (`references/apns.md` has a
sender):

- Headers: `apns-push-type: liveactivity`, `apns-topic:
  <bundle-id>.push-type.liveactivity`, `apns-priority: 10` for an update that
  matters now.
- A start payload carries `event: "start"`, `attributes-type` (the Swift type
  name), `attributes`, `content-state` and an `alert`. A push-to-start must
  carry the alert.
- Push-to-start needs iOS 17.2. Below that, the server can only update and
  end activities the app started.
- APNs answers 410 for a token it no longer accepts. Delete it.

**Hold a push-to-start until its token is reported.** Every push-to-start
creates a *new* activity; there is no "start if none is running". The device
reports the new activity's update token only when iOS gives the app runtime
and the network is there, so the server will often hold no token for an
activity that is alive. A server that re-sends a start whenever it has no
token, or after a timeout, stacks identical activities on the Lock Screen,
and the older ones never update again. So:

- mark each start pending until the device reports a token for that record,
  and send no other start while it is pending;
- send an `end` to every token you have replaced;
- on the device, whenever the app runs (including the background wake that
  reports a new token), keep the newest activity for a record and end the
  rest.

The author's own phone is a special case: it usually starts its own activity.
BabyTrack+ push-starts there only after a short grace (8 s) and only if that
phone has not reported a token for the record, which covers a record created
on the Watch, where the phone gets it in the background and cannot start an
activity itself.

### Replace it before iOS ends it at 8 hours

An activity can be active for up to eight hours. Then iOS ends it and leaves
its last content on the Lock Screen for up to four more hours, and after that
neither `end()` nor an end push changes the card. BabyTrack+ showed a night
sleep as "Asleep 11 hours" next to the morning nap for that reason. The only
moment to act is before the end:

- Give each activity a stale date about 10 minutes before its 8 hours, and
  store that moment in the content state as well (`staleAt`) if the stale date
  also does UI work.
- Server: on a schedule (every 5 minutes), for records still going whose
  newest activity goes stale within about 20 minutes, push-start a
  replacement, then end the old tokens and delete them. Cap the whole thing
  (24 hours for a sleep).
- App: when it is in the foreground, request the replacement first, then end
  the old copy, so the Lock Screen never goes empty.
- Give a stale activity a static view ("since 21:47") instead of a running
  timer, so one that slips through cannot pass for a live one.

Limits: a push-to-start carries an alert, so a renewal can light the screen;
iOS below 17.2 can only renew from the app; and a phone that never uploads its
token cannot be renewed or ended by the server.

### Actions go on labelled buttons

A tap on the activity as a whole (`widgetURL`) means "show me this" in every
other app. Make it open the screen that shows the same state, and change
nothing. Anything that changes data, such as ending a timer, goes on a
labelled `Button(intent:)` with a `LiveActivityIntent` (iOS 17+), which runs
in the app's process without opening the app.

A button whose action cannot be undone takes two taps. The Lock Screen runs
the intent without unlocking, and the phone is often handled blind: in
BabyTrack+ one tap while lifting the phone off a charger ended a night sleep
after 7 minutes. The first tap arms the button ("Tap again"); the second acts.
Let the stale date revert it, because iOS suspends the app once the intent
returns and a timer task would never run:

```swift
if !armed {
    let until = now.addingTimeInterval(8)
    var state = activity.content.state
    state.confirmUntil = until.timeIntervalSince1970
    await activity.update(ActivityContent(state: state, staleDate: until))
    return .result()   // the view shows "Tap again" only while !context.isStale
}
```

When the intent changes data natively, tell JS (a notification the Expo
module turns into an event) and ask for background time there, so the upload
starts before iOS suspends the app.

### Ticking text uses system styles only

The Lock Screen draws ticking text out of process from a fixed set of
styles: `Text(timerInterval:countsDown:)`, `Text(date, style: .timer)` or
`.relative`, and on iOS 18 the `SystemFormatStyle` timer
(`Text(.currentDate, format: .timer(countingUpIn:...))`). A custom
`DiscreteFormatStyle` compiles and runs in previews, then shows a blank
placeholder on the Lock Screen. The system styles spell things out
differently, so pick by looking at each one rendered in a simulator.

### End with a final state

End with the final content and a short dismissal (`.after(now + 2 min)`):
"Woke up · 54m" for a moment, then gone. Parents read a 10-minute final card
as the activity not ending. From the server, the same thing is an `end` event
with the final `content-state` and a `dismissal-date`.

## 3. Widgets

- **One source of truth in the App Group.** Put the data the widgets read in
  the App Group container, not the app sandbox. For a few values,
  `ExtensionStorage` from `@bacons/apple-targets` (shared `UserDefaults`) is
  enough. For a database shared with extensions, open the same SQLite file
  from `expo-sqlite` and from Swift, and pin the VFS to `"unix-posix"` on every
  native open: `expo-sqlite`'s bundled SQLite uses POSIX locking, Apple's
  system SQLite picks a locking style itself, and mixing the two crashed
  BabyTrack+ in WAL reads. On the JS side, drop and reopen a handle that hits
  a disk I/O or busy error; iOS Data Protection can make the files briefly
  unreadable while the app is in the background.
- **Decode shared JSON field by field.** Give a widget's `Codable` payload a
  hand-written `init(from:)` that decodes each field on its own, falls back
  per field and logs what it dropped. JavaScript has no integer type, so a
  computed `118.3` arrives for a field Swift declared `Int`, the synthesized
  decoder rejects the whole file, `try?` turns that into `nil`, and the
  widget shows its empty state as if there were no data. Round on the write
  side too.
- **Precompute every tick.** A label like "2h ago" should not wait for a
  reload: WidgetKit budgets reloads, so a `.after(15 min)` timeline can sit
  stale for much longer. Emit one entry for every instant the text would
  change (every minute under 4 hours, hourly to 24, daily after) with
  `policy: .atEnd`, render each relative to its own `entry.date`, and reload
  (`WidgetCenter.shared.reloadAllTimelines()`) only when the data changes.

## 4. Apple Watch

- **Pick the `WCSession` channel by the guarantee you need.**
  `updateApplicationContext` for latest-state-wins; `sendMessage` for
  immediate delivery while both sides are reachable; `transferUserInfo` for
  queued delivery that continues when the app is suspended;
  `transferCurrentComplicationUserInfo` for complication data, which has a
  budget (50 transfers a day while the complication is on the active face).
  Throttle that one yourself: coalesce bursts, keep a minimum gap, force a
  refresh only when the complication is truly stale.
- **Receive natively, not only in JS.** When iOS launches the app in the
  background to deliver a queued `transferUserInfo`, the React tree never
  mounts, a JS-only listener never runs, and once the transfer counts as
  delivered it is gone. BabyTrack+ lost Watch entries this way. A config
  plugin installs a native delegate in `AppDelegate` that wraps whatever
  delegate the JS library sets, writes each entry straight to the shared
  database (idempotent on the Watch-generated id), reloads the widgets, and
  calls `beginBackgroundTask` so the follow-up upload is not suspended.
- **Answer the reply variant.** A sender that attaches a reply handler is
  delivered only to `session(_:didReceiveMessage:replyHandler:)`, and the
  receiver must call the reply block. `react-native-watch-connectivity`
  always attaches one, so implement that method on the Watch.
- **On the Watch, finish background work last.** Handle the Watch
  Connectivity background refresh task and complete it only when
  `WCSession.hasContentPending` is false; completing it early drops what was
  still queued.
- Test transfers on a paired real device too: the Simulator does not support
  `transferCurrentComplicationUserInfo`.

## 5. Verify on devices, not only in the simulator

- The simulator shows the Lock Screen and runs intents, but a push-to-start
  on a second person's phone, background token reports and the 8-hour
  renewal need real devices over a real night.
- Read the record back after any native write: the row in the database and
  on the server, not only the card on the Lock Screen.
- Log every native decision (start skipped, duplicate ended, renewal sent)
  to your crash reporter as a breadcrumb. These bugs reach you as "the card
  said 11 hours", never as a crash.

## References

| File | When |
| --- | --- |
| `references/activitykit-swift.md` | the attributes type, the Expo module's start, renew and end, and the intent |
| `references/apns.md` | sending start, update and end pushes from a server, and the renewal pass |
