# ActivityKit in Swift: attributes, start, renew, end, the intent and the view

A generic version of the BabyTrack+ "Asleep now" activity, renamed to a timer
on any record. It typechecks against the iOS 17 SDK as one file; in a project
it splits across the files named in the comments. Everything except the
widget view goes in `targets/_shared/` so the app and the widget extension
both compile it, and the attributes type is copied byte for byte into the
local Expo module (section 1 of the skill says why).

```swift
import ActivityKit
import AppIntents
import Foundation
import SwiftUI
import WidgetKit

// targets/_shared/TimerActivityAttributes.swift (and an identical copy in the Expo module)
struct TimerActivityAttributes: ActivityAttributes {
    struct ContentState: Codable, Hashable {
        var startedAt: Double            // Unix seconds
        var endedAt: Double?             // nil while running
        var confirmUntil: Double? = nil  // armed "Tap again" window
        var staleAt: Double? = nil       // real stale moment; the stale date also arms the button
    }
    var recordId: String                 // one activity per record
    var title: String
}

enum TimerActivities {
    /// iOS ends an activity 8 h after it started; go stale 10 min before.
    static let staleAfterStart: TimeInterval = 7 * 3600 + 50 * 60
    static let finalCardSeconds: TimeInterval = 2 * 60

    static func staleMoment(_ a: Activity<TimerActivityAttributes>) -> Date? {
        a.content.state.staleAt.map { Date(timeIntervalSince1970: $0) } ?? a.content.staleDate
    }

    static func running(_ recordId: String) -> [Activity<TimerActivityAttributes>] {
        Activity<TimerActivityAttributes>.activities.filter {
            $0.attributes.recordId == recordId && ($0.activityState == .active || $0.activityState == .stale)
        }
    }

    /// Foreground only. Returns the existing activity for this record, or a new one.
    static func start(recordId: String, title: String, startedAt: Double) async throws -> Activity<TimerActivityAttributes> {
        if let existing = running(recordId).first { return existing }
        for other in Activity<TimerActivityAttributes>.activities where other.attributes.recordId != recordId {
            await other.end(nil, dismissalPolicy: .immediate)   // a new record replaces the old card
        }
        return try request(recordId: recordId, title: title, startedAt: startedAt)
    }

    static func request(recordId: String, title: String, startedAt: Double) throws -> Activity<TimerActivityAttributes> {
        let stale = Date().addingTimeInterval(staleAfterStart)
        let state = TimerActivityAttributes.ContentState(startedAt: startedAt, endedAt: nil, staleAt: stale.timeIntervalSince1970)
        return try Activity.request(
            attributes: TimerActivityAttributes(recordId: recordId, title: title),
            content: ActivityContent(state: state, staleDate: stale),
            pushType: .token)
    }

    /// Foreground only. Replace the running copy when it goes stale within `within` seconds.
    static func renew(recordId: String, title: String, startedAt: Double, within: TimeInterval) async throws -> Bool {
        let copies = running(recordId)
        guard !copies.isEmpty else { return false }
        let renewBy = Date().addingTimeInterval(within)
        if copies.contains(where: { (staleMoment($0) ?? .distantFuture) > renewBy }) { return false }
        _ = try request(recordId: recordId, title: title, startedAt: startedAt)   // the new one first
        for old in copies { await old.end(nil, dismissalPolicy: .immediate) }
        return true
    }

    /// Keep the copy that goes stale last; end the rest. Run whenever the app runs.
    static func endDuplicates(recordId: String) async -> Int {
        let copies = running(recordId).sorted { (staleMoment($0) ?? .distantPast) > (staleMoment($1) ?? .distantPast) }
        for extra in copies.dropFirst() { await extra.end(nil, dismissalPolicy: .immediate) }
        return max(0, copies.count - 1)
    }

    /// Show the final length briefly, then remove the card.
    static func finish(recordId: String, endedAt: Date) async {
        for a in running(recordId) {
            let state = TimerActivityAttributes.ContentState(startedAt: a.content.state.startedAt,
                                                             endedAt: endedAt.timeIntervalSince1970)
            await a.end(ActivityContent(state: state, staleDate: nil),
                        dismissalPolicy: .after(Date().addingTimeInterval(finalCardSeconds)))
        }
    }

    /// Report tokens: the app's push-to-start token and every activity's update token.
    static func observeTokens(send: @escaping @Sendable (_ kind: String, _ recordId: String?, _ token: String) -> Void) {
        if #available(iOS 17.2, *) {
            Task {
                for await data in Activity<TimerActivityAttributes>.pushToStartTokenUpdates {
                    send("start", nil, hex(data))
                }
            }
        }
        Task {
            for await activity in Activity<TimerActivityAttributes>.activityUpdates {
                let recordId = activity.attributes.recordId
                Task {
                    for await data in activity.pushTokenUpdates { send("activity", recordId, hex(data)) }
                }
            }
        }
    }

    static func hex(_ data: Data) -> String { data.map { String(format: "%02x", $0) }.joined() }
}

// targets/_shared/StopIntent.swift: compiled into the app and the widget
struct StopIntent: LiveActivityIntent {
    static let title: LocalizedStringResource = "Stop"
    static let isDiscoverable = false
    static let confirmWindow: TimeInterval = 8

    @Parameter(title: "Record") var recordId: String
    init() {}
    init(recordId: String) { self.recordId = recordId }

    func perform() async throws -> some IntentResult {
        let now = Date()
        if let activity = TimerActivities.running(recordId).first, activity.content.state.endedAt == nil {
            let armed = activity.content.state.confirmUntil.map { $0 >= now.timeIntervalSince1970 } ?? false
            if !armed {
                // First tap arms the button. The stale date reverts it: a Task would not
                // run once iOS suspends the app after this intent returns.
                let until = now.addingTimeInterval(Self.confirmWindow)
                var state = activity.content.state
                state.confirmUntil = until.timeIntervalSince1970
                await activity.update(ActivityContent(state: state, staleDate: until))
                return .result()
            }
        }
        // Second tap: end the record in the shared store here, then the activity.
        await TimerActivities.finish(recordId: recordId, endedAt: now)
        WidgetCenter.shared.reloadAllTimelines()
        return .result()
    }
}

// targets/widget/TimerLiveActivity.swift
struct TimerLiveActivity: Widget {
    var body: some WidgetConfiguration {
        ActivityConfiguration(for: TimerActivityAttributes.self) { context in
            let start = Date(timeIntervalSince1970: context.state.startedAt)
            let armed = (context.state.confirmUntil ?? 0) > 0 && !context.isStale
            VStack(alignment: .leading) {
                Text(context.attributes.title)
                if let end = context.state.endedAt {
                    Text(Date(timeIntervalSince1970: end), style: .time)
                } else if context.isStale {
                    Text(start, style: .time)           // static: a stale card must not look live
                } else {
                    Text(timerInterval: start...Date.distantFuture, countsDown: false)
                }
                Button(intent: StopIntent(recordId: context.attributes.recordId)) {
                    Text(armed ? "Tap again" : "Stop")
                }
            }
            .widgetURL(URL(string: "myapp://record/\(context.attributes.recordId)"))  // opens, changes nothing
        } dynamicIsland: { context in
            DynamicIsland {
                DynamicIslandExpandedRegion(.center) { Text(context.attributes.title) }
            } compactLeading: {
                Image(systemName: "timer")
            } compactTrailing: {
                Text(timerInterval: Date(timeIntervalSince1970: context.state.startedAt)...Date.distantFuture,
                     countsDown: false).frame(width: 44)
            } minimal: {
                Image(systemName: "timer")
            }
        }
    }
}
```

## Exposing it to JS with a local Expo module

A module in `modules/live-activity/` with `expo-module.config.json`
(`{ "platforms": ["apple"], "apple": { "modules": ["LiveActivityModule"] } }`)
wraps the calls above. Its shape in BabyTrack+:

```ts
// modules/live-activity/index.ts
import { requireOptionalNativeModule, type EventSubscription } from 'expo-modules-core';

type Events = {
  onPushToStartToken: (e: { token: string }) => void;
  onActivityPushToken: (e: { recordId: string; token: string; staleAt?: number }) => void;
  onEndedNatively: (e: { recordId: string }) => void;   // the intent ended a record
};

type LiveActivityNative = {
  isSupported(): boolean;
  start(recordId: string, title: string, startedAt: number): Promise<string | null>;
  renew(recordId: string, title: string, startedAt: number, withinSeconds: number): Promise<boolean>;
  end(recordId: string, endedAt: number | null): Promise<void>;
  endDuplicates(recordId: string): Promise<number>;
  observeTokens(): void;
  addListener<E extends keyof Events>(event: E, listener: Events[E]): EventSubscription;
};

/** Null on Android, in Expo Go and on binaries built before the module existed. */
export const LiveActivity = requireOptionalNativeModule<LiveActivityNative>('LiveActivity');
```

`requireOptionalNativeModule` returns `null` instead of throwing when the
native side is missing, so an over-the-air JS update can ship before every
user has the binary that contains the module. Guard every call, and make new
methods optional in the type (`renew?(...)`) when an older binary may not have
them.

In the Swift module, `isSupported` returns
`ActivityAuthorizationInfo().areActivitiesEnabled` on iOS 16.2 and later.
Wrap every ActivityKit call in `#if canImport(ActivityKit)` and an
`#available` check, because the module also builds for platforms and OS
versions without it.

## Where the JS calls go

- `start` right after the record is saved, before any other side effect.
- `observeTokens` once at launch; post each token to the server with the
  record id and the activity's `staleAt`.
- `endDuplicates` and `renew(..., 3600)` whenever the app comes to the
  foreground and for each running record.
- `end` when the record ends anywhere: in the app, from the Watch, from a
  sync that brought the other parent's change.
