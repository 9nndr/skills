# Signposts: OSSignposter, Instruments, and Field Histograms

Signposts measure durations and mark moments using the same
subsystem/category machinery as logging. They are the bridge between your
code and Instruments' timeline - and, via MetricKit, between your code and
production histograms.

## OSSignposter (iOS 15+ / macOS 12+)

```swift
import OSLog

private static let signposter = OSSignposter(
    subsystem: Bundle.main.bundleIdentifier!, category: "networking")
```

Also: `OSSignposter(logger:)` reuses a Logger's subsystem/category,
`OSSignposter(subsystem:category: .pointsOfInterest)` targets the dedicated
Points of Interest instrument track, and `OSSignposter.disabled` is the null
object for gating.

### Intervals

```swift
func fetchRecordings() async throws -> [Recording] {
    let id = Self.signposter.makeSignpostID()
    let state = Self.signposter.beginInterval("FetchRecordings", id: id,
                                              "\(query, privacy: .public)")
    defer { Self.signposter.endInterval("FetchRecordings", state) }

    let (data, _) = try await session.data(for: request)
    Self.signposter.emitEvent("Fetch complete", id: id)   // point-in-time marker
    return try decode(data)
}
```

Rules:

- **One ID per operation instance.** `makeSignpostID()` disambiguates
  concurrent runs of the same-named interval; without distinct IDs,
  overlapping begin/end pairs get cross-matched in Instruments.
  `makeSignpostID(from: object)` derives a stable ID from an object identity
  - it needs a **reference type** (the object representing the work: the
  request, the operation, the cell's model box). Casting a value type
  `as AnyObject` boxes it on the fly; do that only with a deliberate,
  consistent key, not ad hoc per call site.
- **End on every exit path, with the outcome in the end message.** A begin
  whose operation can succeed, fail, or be cancelled needs an explicit end
  in each branch ("finished", "error: ...", "cancelled") - Instruments then
  aggregates durations per outcome, and cancellations become countable
  instead of invisible.
- **Begin and end must use the same name string**, and the `state` returned
  by `beginInterval` must be passed to `endInterval`. The state object
  carries the ID and enforces pairing with runtime assertions in debug
  builds. Exactly one begin and one end per interval.
- State may cross threads and `await`s - intervals spanning async work are
  fine (that is the point). Ending twice or discarding the state without
  ending is a bug.
- For a synchronous block, `withIntervalSignpost(_:id:around:)` wraps
  begin/end around a closure. It is not `async` - for async work use manual
  begin/end with `defer`.
- `beginAnimationInterval` (iOS 16+) marks animation intervals that the
  Animation Hitches instrument understands - use it around scripted
  animations you want hitch-attributed.
- Attach messages sparingly; the same privacy rules as logging apply to
  interpolated values. Counts and sizes are good metadata; customer data
  and full URLs do not belong in a performance recording.
- **Name the interval after the user-level operation** ("Refresh Content",
  "Prepare Checkout", "Process Import"), not the implementation
  ("runFunction", "handler2"). The name is what a reader scans for in the
  aggregation table months later, and it survives refactors.

### Legacy os_signpost (iOS 12-14 targets)

```swift
let log = OSLog(subsystem: subsystem, category: "networking")
let spid = OSSignpostID(log: log)
os_signpost(.begin, log: log, name: "Fetch", signpostID: spid, "%{public}s", url.absoluteString)
os_signpost(.end,   log: log, name: "Fetch", signpostID: spid, "%d items", count)
os_signpost(.event, log: log, name: "CacheHit", signpostID: spid)
```

Same rules: shared name, shared ID, `.begin`/`.end`/`.event`. Migrate to
`OSSignposter` when the target allows. Begin and end calls may live in
different functions, objects, or files - only the (log handle, name, ID)
triple must match, which is what lets you bracket async work wherever its
entry and exit points actually are.

## Metadata that Instruments can aggregate

Signpost messages are format strings, and Instruments computes statistics
over their arguments - use begin/end messages as data, not decoration:

- **Outcome as the end message**: end an interval with "cancelled" vs
  "finished with size %d" and the os_signpost summary breaks durations down
  per outcome (cancelled downloads averaging far shorter than completed
  ones is the expected shape).
- **Attach distinguishing metadata to at least one side**: begins and ends
  with no message all lump together in the aggregation table, leaving only
  per-instance timeline clicks to tell 20 identical intervals apart.
- **Engineering types**: annotate an argument as
  `"finished, size %{xcode:size-in-bytes}d"` and Instruments treats it as a
  byte size - the metadata-statistics view then sums/averages it ("80 MB
  downloaded this session"). Other engineering types exist for durations,
  bandwidth, etc. (Instruments > Help > Instruments Developer Help).

## Instruments integration

- Profile with the **os_signpost** instrument (Blank template, add from the
  library, or it is included in several templates). Each subsystem/category
  gets a row; intervals render as bars, events as ticks; the detail table
  aggregates count/min/max/avg duration per category > name > begin/end
  message.
- The **Points of Interest** track picks up signposts emitted on a
  `.pointsOfInterest` category - use it for coarse app milestones (launch
  phases, screen transitions) that give every other instrument context. It
  is included in the Time Profiler template by default, doubles as the
  navigation aid for filtering a trace to one operation (right-click an
  interval > filter), and is how you validate iOS 27 StateReporting
  transitions before shipping. A classic milestone set for launch work:
  will/didFinishLaunching, viewDidLoad, viewWillAppear, viewDidAppear,
  first-content-cell-displayed - the gaps between events localize where
  time-to-first-content goes (storyboard load, layout, first fetch).
- **Counts diagnose bugs, not just durations.** The interval count and the
  number in flight at once (scrub the timeline) expose work that should not
  exist - e.g. far more load intervals than visible cells means the table
  is prefetching phantom rows, and a burst of "cancelled" ends right after
  launch means requests are started and immediately torn down. Signposts
  routinely surface over-fetching that no duration statistic would show.
- **Recording mode matters at high volume**: Instruments' default immediate
  mode streams every signpost live, bypassing the OS buffering that makes
  signposts cheap. Emitting thousands per second (game engines), switch to
  windowed recording (hold the record button > Recording Options > Last N
  seconds) so the OS buffers and Instruments collects at the end.
- **Run Comparisons (Instruments 27)** diff two traces; filtering both runs
  to the same signpost interval is what makes the before/after comparison
  apples-to-apples.
- **Traces are scriptable and exportable via `xctrace`**
  (`xctrace record --template 'Time Profiler' --launch MyApp`, plus
  `export`, `import`, `symbolicate`, `list`): capture on CI without the
  GUI, export instrument tables as XML, re-symbolicate a trace with dSYMs.
  For hand-off to another tool (or an AI agent), the GUI route is: signpost
  detail view > List: Intervals > copy, and for the call tree select the
  root and Deep Copy with "Separate by Thread" + "Hide System Libraries"
  applied - both paste as plain text. Select the same time range in both
  (the intervals you are optimizing), so the call tree covers only that
  work. The CLI equivalent (`xctrace` 27.2+) needs no copy and paste:
  `xctrace show run.trace --track "Time Profiler" --calltree Profile
  --function separate-by-thread --function hide-system-libraries
  --format markdown` (`--list-functions` shows the rest: `hide-inlined`,
  `flatten-system-libraries`, `callers-of`, `prune`), and `xctrace show
  run.trace --track "Points of Interest" --list "List: Regions of
  Interest"` for the intervals. Take track and detail names from `xctrace
  toc`.
- **Recording your signposts from the CLI**: a template does not
  necessarily include the general signpost instrument, so add it by name:
  `xcrun xctrace record --template 'Time Profiler' --instrument os_signpost --attach MyApp --time-limit 30s --output run.trace`.
  `--append-run --run-name after-fix --output run.trace` records the
  candidate into the same trace, ready for Run Comparisons.
- **Reading a trace without the GUI** (`xctrace` 27.2+): `xctrace toc
  run.trace` prints the tracks and their detail names; `xctrace show
  run.trace --track <path> --list|--summary|--calltree <name>` prints one
  detail, narrowed with `--time-start`/`--duration` to a signpost
  interval's window, `--filter`/`--minimum-value` for rows, and
  `--format markdown`; `xctrace triage run.trace --style hangs` reports each
  hang with what the main thread was doing (the trace must contain Hangs and
  Time Profiler). On older toolchains, `xctrace export run.trace --toc`
  then `--xpath '/trace-toc/run[@number="1"]/data/table[@schema="os-signpost"]'`
  exports only the signpost table as XML.
- **Parsing exported XML**: useful table schemas include `os-signpost`
  (raw begin/end/event rows), `OSSignpostIntervals` and
  `PointsOfInterestEvents` (already paired), `time-profile`,
  `potential-hangs`, `hang-risks`, and `os-log`. Values are deduplicated:
  the first occurrence of a value carries `id="N"` with its content, and
  later rows hold only `<thread ref="N"/>`. A parser that does not resolve
  `ref` sees empty cells, and grep-based reading drops most rows. Each
  element also has a human-readable `fmt` attribute ("1.28 s"), while the
  element text is the raw value (nanoseconds for times and durations).
- **Handing a trace to an agent**: give it scoped output (one detail, one
  time window, the `triage`/`show` text), not the `.trace` package or a full
  raw XML export. A raw trace can fill most of an agent's context before
  analysis starts, and an agent working through raw tables tends to miss
  findings that only appear when lanes are read together, such as
  continuations never resumed or a main-actor task waiting on a task group.
  More rules:
  - **Agent analysis of a raw trace is not repeatable.** Fresh runs on the
    same trace each find the main suspect but disagree on the rest, so an
    issue missing from the "after" run is not proof that it is fixed. For
    before/after verification, use deterministic parsing: the same scripts
    or `xctrace show`/`triage` queries on both traces.
  - **Keep the parsers.** Agents write their own trace parsers, sometimes
    into a temp directory nobody sees. Ask for reusable scripts in the
    repo, and save what was learned (useful schemas, columns, queries) in a
    reference file or skill, so the next session does not start over.
  - **Every `xctrace` call reopens the whole trace.** A query that returns
    1 KB can take seconds on a large trace (reports of 12-16 s), and
    `triage` on a 1.5 GB trace can take about two minutes. Batch the
    questions: export the few tables you need once, then query the files.
  - **Read in layers, and make the agent read everything.** A short brief
    first, then the compact findings list, then one finding in detail.
    Agents tend to read details for only the top-ranked findings and skip
    the rest unless the prompt says to go through every one.
  - **No evidence, no fix.** When the trace cannot attribute a problem
    (for example, most hitches land on an unknown screen), the plan should
    be to add instrumentation and re-record, such as the screen-scoped
    intervals below, not a speculative fix. Review the agent's plan before
    it edits code: a fix aimed at the wrong function, or one that moves the
    layout, is cheaper to catch there.
  - **Run the analysis in a subagent** to keep the main context free for
    the fix, but on a strong model: the trace is where the issues are, so a
    cheap model there decides what you find.
  - **An optimization loop with an agent**: the agent adds signposts
    around the phases of the slow path, then you record a baseline and
    repeat the interaction several times in one recording (each run shows
    as its own group of intervals). Give the agent the interval list and
    the filtered call tree for the same range, and ask it for a plan. After
    each change, record again under the same conditions, compare with the
    baseline, and revert changes that did not move the number. Do not stop
    at the first win: the next profile often shows a new top cost. The
    call tree alone is often enough for ideas and is the cheaper input; add
    the intervals when the agent has to map cost to user-visible phases.
  - **Give the agent a repeatable trigger.** A debug-only entry point
    (launch argument, debug menu action, or a small CLI target) that runs
    the slow path the same way every time lets the agent re-measure without
    you driving the UI. A method benchmarked in isolation is not the same as
    in-app performance, so confirm the final result with an in-app
    recording.
- `kernel_trace_busy` from `xctrace` (or a tool built on it) means another
  Instruments or Xcode profiling session holds the kernel trace facility.
  Quit it, wait a few seconds, and retry.
- Signposts are near-zero cost when no one is recording; **keep them in
  release builds** - profiling release builds is exactly when you need them.
  If a signpost is truly high-frequency, gate it:

```swift
static let signposter: OSSignposter = ProcessInfo.processInfo
    .environment["SIGNPOSTS_VERBOSE"] != nil
    ? OSSignposter(subsystem: subsystem, category: "verbose")
    : .disabled
```

  Both scheme knobs work for this: environment variables read via
  `ProcessInfo.processInfo.environment` (process-scoped, cannot leak into
  production), and `-Name value` launch arguments, which surface through
  `UserDefaults` - handy when the same toggle should also be settable from
  a debug menu.

- For very complex domains, a custom Instruments package (an Xcode
  Instruments Package project producing an .instrpkg - an XML definition of
  table schemas over your signpost data, optional CLIPS modelers, and
  custom graphs/details) reshapes signpost data into team-shareable
  domain-specific views; a useful one can be ~100 lines of XML. Worth it
  only once the standard os_signpost instrument view demonstrably does not
  scale to your data.
- Instrumentation-only expensive work (building a debug description just
  for a signpost message) can be gated on `signposter.isEnabled` / the
  legacy `OSLog.signpostsEnabled` so it costs nothing when nobody records.

## Recording and reading a signpost trace

Emitting a signpost does not put it in a trace. Most "my signposts are
missing" and "it got slower" conclusions come from how the trace was
recorded or read, not from the instrumentation.

### Record the right thing

- **The recording must include the signpost instrument.** That means
  **os_signpost** (shown as Signposts in some Xcode versions), or **Points
  of Interest**, which only picks up the `.pointsOfInterest` category. A
  trace can hold thousands of signposts and none of yours. For example, a
  recording with the Swift Tasks and Swift Actors instruments but without
  os_signpost contains only `com.apple.swift.concurrency` runtime
  signposts. Before concluding that an interval never ran, filter the
  signpost table by your subsystem.
- **Separate your signposts from Apple's.** Frameworks emit their own under
  `com.apple.*` subsystems (Swift Concurrency, SwiftUI, Core Animation).
  Exclude them when you look for your intervals, and keep them as evidence
  for their own lanes.
- **Profile what ships.** Product > Profile (Cmd-I) builds the scheme's
  Profile action, which is Release in a standard scheme. Verify it in Edit
  Scheme > Profile > Build Configuration, because custom schemes break the
  assumption. Debug turns off inlining and generic specialization, so
  hotspot rankings change, and some Debug hotspots disappear once the
  optimizer runs. Expect optimized stacks to look different: inlined frames
  are gone and cost moves into callers.
- **If you must profile a Debug build, set `ENABLE_DEBUG_DYLIB = NO`.**
  Xcode's debug-dylib layout moves app code out of the main executable, and
  samples stop resolving to your symbols. Unresolved addresses in a Release
  trace mean a missing or mismatched dSYM (see `symbolication.md`). They are
  not a reason to switch back to Debug.
- **Record on a physical device.** Simulator timings share the Mac's CPU,
  and some data (priority inversions, for example) is recorded on device
  only.
- **Record one repeatable interaction, briefly.** Give it a defined start
  and end (the signpost interval is that boundary) and stable data, cache,
  and network state. For more samples, repeat the same interaction inside
  one recording rather than widening the recording to unrelated work.

### Read intervals as time windows, not verdicts

- **Incomplete intervals.** A begin without an end at the very end of the
  trace usually means recording stopped before the work finished. A begin
  without an end in the middle of the trace is an early return, a throw, or
  a cancellation path that skips `endInterval`: a bug in the
  instrumentation or in the flow. Compare the begin and end counts in the
  signpost table. Use `defer` when the interval's lifetime is one function
  scope. When it crosses objects or callbacks, retain the state on purpose
  and test every completion path.
- **Duration alone is not a finding.** A long occurrence may have processed
  more input or waited on required I/O, which is why the begin/end metadata
  should carry input size and outcome. Without a budget or comparable
  conditions, "slow" is a guess. Report occurrences as a count, median, and
  range, not as the single worst one.
- **Use the interval to scope the other lanes** to the same time window:
  - **Time Profiler**: was the main thread busy? Total weight is a function
    plus its callees; self weight is the function's own samples. High total
    with low self weight means the cost is in a descendant. Walk up from the
    framework leaves (image decoding, JSON, layout, file APIs) to the first
    frame in your own binary. Off-CPU time (waiting on I/O, a lock, another
    thread) does not appear here at all.
  - **Hangs / Hitches**: did the user notice? A hang is a responsiveness
    failure (250 ms or more on the main thread). A hitch is a missed frame
    deadline, so judge it against rendering, not as a generic CPU hotspot.
  - **Swift Tasks / Swift Actors**: was the work waiting rather than
    running? A sustained actor queue depth with real enqueue wait is
    contention. A queue depth near 1 with many crossings by the same tasks
    is a different problem: executor round trips, fixed by batching.
  - **SwiftUI**: how many view updates fell inside the interval, how long
    they took, and what invalidated them. If the SwiftUI instrument records
    no data, the older View Body (Legacy) and View Properties (Legacy)
    instruments are still in the library and sometimes still work.
- **Scope intervals to screens** so every hang and hitch in the trace has a
  screen name next to it:

```swift
private let navigationSignposter = OSSignposter(
    subsystem: Bundle.main.bundleIdentifier!, category: "Navigation")

// On appear: keep the state with the screen.
screenState = navigationSignposter.beginInterval(
    "Screen", id: navigationSignposter.makeSignpostID(),
    "\(screenName, privacy: .public)")

// On disappear:
navigationSignposter.endInterval("Screen", screenState)
```

### Compare before and after

- Hold these constant between runs: build configuration, device, app state
  and data, the interaction, signpost boundaries, and recording length.
  Never compare a Debug baseline with a Release candidate.
- Compare the metric tied to the original symptom (interval duration,
  main-thread CPU, hang or hitch duration, actor enqueue wait, SwiftUI
  update count), and check the neighbors too. A shorter interval that moved
  work onto the main thread, shifted cost to another path, or added view
  updates is not an improvement.
- One manual run on each side does not establish causation, because
  run-to-run variance can produce the same delta. Repeat each side, and
  report what was measured, not what caused it. "No change" is a valid
  result. For an automated gate, use `XCTOSSignpostMetric` (below), which
  repeats the measurement and keeps a baseline.

## XCTest performance metrics

`XCTOSSignpostMetric` measures a signposted region inside a performance test,
turning an instrumented interval into a CI-regression gate:

```swift
func testFetchPerformance() {
    measure(metrics: [XCTOSSignpostMetric(subsystem: "com.example.app",
                                          category: "networking",
                                          name: "FetchRecordings")]) {
        // exercise the code path that emits the interval
    }
}
```

`XCTApplicationLaunchMetric`, `XCTClockMetric`, `XCTCPUMetric`,
`XCTMemoryMetric`, `XCTStorageMetric` complement it; `measure` records
baselines in the xcbaseline file so regressions fail the test.

## Field histograms: mxSignpost

`mxSignpost` (MetricKit) wraps `os_signpost` and additionally snapshots
process state so the system can aggregate your intervals into
`MXSignpostMetric` histograms delivered with the daily payload:

```swift
import MetricKit

let checkoutLog = MXMetricManager.makeLogHandle(category: "checkout")

mxSignpost(.begin, log: checkoutLog, name: "SubmitOrder")
// ... work ...
mxSignpost(.end, log: checkoutLog, name: "SubmitOrder")   // histogram of durations
mxSignpost(.event, log: checkoutLog, name: "CouponApplied") // count
```

- Overhead is higher than plain os_signpost (state capture, roughly
  millisecond scale). Instrument the handful of business-critical intervals,
  not all thousand signposts.
- Begin/end pairs produce duration histograms in the payload; events produce
  counts. Read them from `MXMetricPayload.signpostMetrics`.
- On iOS 27's new API the equivalent is `MetricManager.logHandle(category:)`
  and the `signpostInterval` metric result - see `metrickit.md`.

## DTrace: tracing code you cannot instrument (macOS + simulator)

Signposts require owning the code; DTrace attaches probes to *any* running
process without rebuilding anything - it is the machinery under parts of
Instruments. Constraints up front: **requires SIP disabled** and `sudo`,
and it does **not run on iOS devices** - simulator processes and macOS
apps only. That makes it a dev-machine investigation tool, never a
production one.

A probe is `provider:module:function:name` plus an optional
`/ predicate /` and `{ action }`:

```bash
# every ObjC method of classes matching a pattern, in one process
sudo dtrace -n 'objc$target:MyStore*::entry' -p $(pgrep -x MyApp)

# stack trace whenever a specific selector runs (? wildcards one char, so
# it matches the ':' in the selector)
sudo dtrace -n 'objc$target:MyStore:-refresh?:entry { ustack(); }' -p $(pgrep -x MyApp)

# count calls per class instead of streaming them: aggregations print on Ctrl-C
sudo dtrace -n 'objc$target:::entry { @[probemod] = count(); }' -p $(pgrep -x MyApp)

# which files does this process open? (syscall provider + copyinstr)
sudo dtrace -n 'syscall::open*:entry /pid == $target/ { printf("%s", copyinstr(arg0)); }' -p $(pgrep -x MyApp)
```

Grammar notes: the `objc` provider maps module = class, function =
`-`/`+` method, name = `entry`/`return`; the `pid` provider probes any C
or Swift function in any loaded module; `$target` binds to the `-p` PID.
Predicates (e.g. `/ arg0 == 0x... /`) gate the action - with `objc`
probes, `arg0` is the receiver, so a predicate on it traces one specific
instance. Two safety rules: **dry-run wide patterns with `-l`** (lists the
matched probes without running them - an unfiltered `objc$target:::` can
match hundreds of thousands) and keep destructive actions (`-w`,
`stop()`, `system()`) out of anything you did not write yourself.

When to reach for it over signposts/Instruments: counting or stack-tracing
calls in system frameworks or third-party binaries, watching syscalls
(file opens, spawns) without a File Activity trace, or answering "who
calls this?" in a process you cannot rebuild.

## Choosing the mechanism

```
See it in Instruments while profiling        -> OSSignposter
Milestones visible across all instruments    -> OSSignposter on .pointsOfInterest
Duration distribution from production        -> mxSignpost histogram
Guard against regression in CI               -> XCTOSSignpostMetric over the same signpost
A one-off timestamped message                -> you probably still want a signpost
Trace code you cannot rebuild (dev machine)  -> DTrace probes
```
