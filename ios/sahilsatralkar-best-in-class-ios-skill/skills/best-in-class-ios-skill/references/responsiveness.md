# Responsiveness and waiting

Choose the sluggish interaction first. Record the build, device, dataset, cache state and observable delay so a later run can answer whether the change helped.

## Slow to open

Measure both the first frame and the moment the primary action accepts input. A fast launch that immediately blocks on account refresh can score well on the first measurement and still leave the person waiting. Separate launching a new process from resuming an existing one, and record network conditions.

1. Profile a release configuration on representative hardware with Instruments' App Launch template. Mark app-specific milestones if the first actionable screen appears after the system's launch metric.
2. Follow the trace to the owner of the delay. For pre-main work, inspect linked dependencies and static initialization. For later work, inspect first-scene setup, decoding, database access and initial layout. Defer only work that the first task can safely proceed without. Keep state initialization consistent across scenes.
3. Repeat under the same conditions, including with the network unavailable when the screen has a local path. Compare multiple launches. For a repeatable UI performance test, measure a launch with `XCTApplicationLaunchMetric(waitUntilResponsive: true)`. Keep a separate milestone when the user’s task depends on data that arrives later. For shipping software, compare corresponding percentiles and device groups in Organizer. Record what was measured and any hardware coverage still needed. [Reducing app launch time](https://developer.apple.com/documentation/xcode/reducing-your-app-s-launch-time)

## Stuttering during a gesture

Reproduce with a realistic list, including long text and full-resolution images. Scroll quickly forward, reverse direction, then open a row while images are arriving. Use Instruments' Animation Hitches or SwiftUI profiling tools to trace the problematic interval. Inspect the main thread for layout, repeated body computation, decoding and synchronous file access. A render-side hitch may instead implicate compositing or offscreen drawing. [Improving app responsiveness](https://developer.apple.com/documentation/xcode/improving-app-responsiveness)

| Trace or symptom | Intervention to try | Evidence to collect |
| --- | --- | --- |
| Decoding dominates as new rows appear | Downsample near the displayed pixel dimensions, taking display scale into account. Prepare images off the UI thread and reuse results at appropriate sizes. | Compare peak memory and hitch time during the same scroll. A small compressed file can still decode to a large pixel buffer. |
| The wrong image appears after a fast reversal | Key pending loads by item and image identity. Cancel obsolete subscriptions or prefetch work and check the row still represents that item before displaying the result. | Reverse direction before a deliberately delayed download completes. A visible row must still load after a prefetch misses or is cancelled. If several rows share a request, releasing one subscriber should preserve delivery to the others. |
| Loading an entire collection or remeasuring every row consumes a frame | Inspect SwiftUI dependencies and row identity. For large collections, consider a lazy container or native list. In UIKit, use reuse and cancellable prefetching where the trace shows a benefit. Invalidate layout caches when width, content or type size changes. | Repeat with realistic item counts, a resized window and the largest supported text setting. |
| The list jumps or loses its selection when refreshed | Use durable IDs in SwiftUI or diffable snapshots in UIKit. Reconfigure changed content for an existing ID. Animate a local insertion when it explains the change, and show already-cached content immediately on entry. | Edit a visible item, insert above it, then refresh. Confirm identity, navigation, focus and scroll position still make sense. |

## An action needs time

- Drive the interface from the actual request lifecycle. During an initial load, show a relevant waiting state. During refresh, keep useful existing content visible. A successful empty response gets an appropriate next action. On failure, preserve work and offer a retry where it can help. SwiftUI's `ContentUnavailableView` and UIKit's `UIContentUnavailableConfiguration` can represent these states on supported targets.
- Show measured progress when the operation reports bytes or known work units. An item count can explain progress through a batch even when item durations vary. For unknown durations, use an indeterminate indicator and a short description of what is happening. When a transfer exposes Foundation `Progress`, attach it to a UIKit progress view through `observedProgress`. A SwiftUI refresh action should await the actual refresh so its indicator tracks completion. Scope the indicator to the affected content and keep the rest of the interface usable.
- Cancel obsolete work or ignore its result when the user changes context. Prevent duplicate writes on repeated taps. Try a delayed success after cancellation and a failed refresh after a cached success. Confirm retry recovers and an old result cannot overwrite a newer one. Exercise each path with the request genuinely stalled or failed.

## Optional large assets

Bundle what a first-use task genuinely requires offline. For substantial optional media, decide when to fetch it, where it will live, and what the user can do while it is unavailable. Test interrupted transfer, cache eviction and insufficient storage. For existing On-Demand Resources code, keep a successful access request alive until the resource is consumed and balance either successful access path with `endAccessingResources()`. Apple deprecates On-Demand Resources on iOS 27. For new asset delivery, check Background Assets availability against the project's minimum OS and distribution setup. [iOS 27 release notes](https://developer.apple.com/documentation/ios-ipados-release-notes/ios-ipados-27-release-notes) · [Background Assets](https://developer.apple.com/documentation/backgroundassets)
