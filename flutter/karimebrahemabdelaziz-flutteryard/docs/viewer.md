# The viewer

A transcript tells you what was said. The viewer tells you **where the work stands** — which of the
six gates have settled, which failed, which were skipped and why, and which one is waiting on you.

```bash
tools/fy-viewer.sh          # from your Flutter project → http://localhost:4321
```

It is entirely optional. Nothing about the gates changes when it is closed.

### Where that script is, depending on how you installed

The viewer ships with FlutterYard, so where you call it from follows the install:

| Install | Command |
|---|---|
| Cloned repo | `flutteryard/tools/fy-viewer.sh ~/code/your-app` |
| Cursor (`install-cursor.sh`) | `.cursor/flutteryard/tools/fy-viewer.sh` — in the project |
| Claude Code plugin | `~/.claude/plugins/marketplaces/flutteryard/tools/fy-viewer.sh` |

The plugin cache path is an implementation detail of the harness rather than a promise. If it moves:

```bash
find ~/.claude/plugins -name fy-viewer.sh 2>/dev/null | head -1
```

| Flag | |
|---|---|
| *(first argument)* | Project to watch. Defaults to the directory you are standing in |
| `--port N` | Default `4321` |
| `--no-open` | Print the URL instead of launching a browser |

---

## Why it exists at all

FlutterYard's premise is that a claim is not a result. That premise has an obvious failure mode:
the results end up scattered through hundreds of lines of scrollback, where "Gate 5: SKIPPED — no
device attached" reads exactly like every other line and gets skimmed past.

So the same rule the kit applies to code is applied to its own reporting. The hooks already sit
where the interesting things happen; they emit **structured steps** rather than console output, and
the viewer renders state rather than history.

The state that matters most is the one an agent cannot resolve:

> **`awaiting-you`.** Gate 3 on a motion iteration ends when *you* say the animation is right. The
> viewer is where that is a flashing panel rather than a question three screens up.

---

## The pipeline

```
 hooks/*.sh ──┐
              ├─→  .flutteryard/run/events.jsonl  ──→  viewer/serve.dart  ──→  viewer/app.html
 fy-event   ──┘         one JSON object per line          SSE, read-only        one HTML file
```

Four properties, in priority order — they are the reason the telemetry is safe to leave on:

1. **It never breaks a hook.** Every failure path in `fy_event` is silent. No `python3`, no events.
2. **It never blocks.** An append is one line. No locking, no network, no waiting.
3. **It never writes back.** `serve.dart` only ever reads the file. Nothing in the viewer can
   affect the run it is watching.
4. **It is bounded.** Past 5,000 lines the stream stops appending rather than filling a disk.

---

## What each hook emits

Everything except `skill.enter`, `agent.enter`, `step` and the judgement gates is automatic — you
get it by having FlutterYard installed.

| Hook | Emits | Meaning |
|---|---|---|
| `session-profile-check` | `session.start` | New run. Truncates the stream — the viewer clears and starts over |
| `dart-format-analyze` | `file.write`, `check` | Every Dart edit, and the analyzer's verdict on it |
| `block-generated-edit` | `block` | A write was refused, and why |
| `require-story-for-widget` | `note` | A widget landed with no Widgetbook story |
| `observe-command` | `command.run`, `gate` | A command genuinely ran — `flutter test`, `maestro`, `ffmpeg`, `dart analyze` |
| `stop-gate` | `gate` 0, `session.end` | The analyzer's verdict on everything the task changed |

`observe-command` is the one that turns a file-write feed into a picture of the work. It classifies
what actually executed and maps it onto a gate: `flutter test` is Gate 1 and Gate 4, `maestro run`
is Gate 3, `flutter build` is a release. It never blocks and never rewrites — it only reports.

---

## Reporting from a skill

The hooks cannot see intent. They do not know which skill is active, which agent is working, or
whether a Figma comparison came out right. `tools/fy-event.sh` is how a skill says so.

```bash
fy-event skill  figma-to-widget
fy-event agent  flutter-ui-engineer
fy-event step   "mapping 9 tokens to Dart accessors"
fy-event gate   2 pass          "matches node 412:88, 0 hardcoded"
fy-event gate   3 awaiting-you  "iteration 2 — timing or easing?"
fy-event gate   5 skipped       "no device available"
fy-event done   "QuantityStepper shipped"
```

Gates are `0`–`5`; statuses are `pass · fail · skipped · running · awaiting-you`.

**A skipped gate must carry its reason.** `skipped` with no detail is the thing this kit exists to
prevent — an omission wearing the costume of a result.

### observed vs reported

Every gate event carries a `source`:

| `source` | Written by | Worth |
|---|---|---|
| `observed` | `observe-command` / `stop-gate` | A command ran and exited. The strongest signal there is |
| `reported` | a skill, via `fy-event` | A judgement. Only as good as the skill that made it |

The distinction is kept in the data rather than flattened, because "Gate 1 passed" means something
different when a test run produced it than when a paragraph did.

---

## Event schema

Every line is one object. The envelope is always present:

```json
{"ts": "2026-08-16T10:46:08.124+0300", "kind": "gate", "session": "s1755330000", …}
```

`ts` is **local time with its real offset** — the wall clock the developer is looking at.

| `kind` | Fields | Notes |
|---|---|---|
| `session.start` | `harness` `project` | Clears the viewer |
| `session.end` | `status` `detail` | |
| `skill.enter` | `skill` | |
| `agent.enter` | `agent` | |
| `step` | `message` | Free-text progress |
| `file.write` | `path` `lines` | `path` is project-relative |
| `check` | `name` `target` `status` `errors` `warnings` `ms` `gate` `blocking` `detail` | `blocking=false` on Cursor's `postToolUse` |
| `command.run` | `class` `label` `status` `cmd` `detail` `ms` `gate` | `cmd` is trimmed to 120 chars |
| `gate` | `gate` `name` `status` `source` `detail` | |
| `block` | `hook` `target` `reason` | |
| `note` | `hook` `target` `message` `gate` | Advisory; nothing was stopped |

Numeric and `true`/`false` values are emitted unquoted. Keys that would shadow the envelope
(`kind`, `ts`, `session`) are prefixed with `_` rather than silently overwriting it.

---

## The server

`viewer/serve.dart` is `dart:io` only — no pubspec, no packages — so it runs anywhere Flutter does.
`fy-viewer.sh` starts it on the SDK the *project* pins, fvm included.

| Route | |
|---|---|
| `GET /` | The dashboard |
| `GET /events` | Server-sent events, tailing the JSONL file |
| `GET /health` | `{"ok":true,…}` — for scripting |

It polls the file every 300ms rather than using `File.watch()`: watch semantics differ across
platforms and editors, and a stat on one small file costs nothing.

Two things dart:io makes you say out loud, both of which are load-bearing:

- **`res.bufferOutput = false`.** A buffered `HttpResponse` holds the body back regardless of
  `flush()`. Without that line the browser receives the headers and then nothing, forever.
- **A closed browser is not observable.** `res.done` does not complete and `flush()` does not throw
  when the peer disappears, so a stream would otherwise keep polling for a tab that closed an hour
  ago. Instead each connection has a 15-minute lifetime and `EventSource` reconnects the ones still
  watching. Every event carries its byte offset as its SSE `id`, so a reconnect resumes exactly
  where it left off instead of replaying the run into a timeline that already has it.

A stale resume point past the end of the file means the run restarted while the client was away:
the server sends `reset` and streams from the top.

---

## Troubleshooting

| Symptom | Cause |
|---|---|
| `events (not created yet…)` | No hook has fired in that project yet. It appears on the first one |
| Page shows a run you don't recognise | It replays the whole file; a `session.start` clears it |
| Nothing appears, but hooks are running | `python3` missing — `fy_event` no-ops rather than failing the hook |
| Timeline stops updating | Past the 5,000-line cap. A new session truncates and resumes |
| `cannot bind port 4321` | `--port 4322` |
| Opened `app.html` and it plays a run you never did | That's the bundled sample — it means no server is attached |

Turn the whole thing off with `FY_TELEMETRY=0`.

---

## Seeing it without a real run

Two ways, neither needing a Flutter project.

**A live run, end to end** — `viewer/demo-run.sh` creates a throwaway project, starts the viewer,
and streams a scripted `figma-to-widget` run into it over about 45 seconds:

```bash
viewer/demo-run.sh                  # throwaway project + viewer + the run
viewer/demo-run.sh ~/code/app       # stream into a project you are already watching
viewer/demo-run.sh --list           # print the script and exit, writing nothing
```

Every line goes through the same `fy_event` the hooks call, into a real `events.jsonl`, read by the
real server. Only the facts are invented. It covers a refused write, a failing analyzer, a rewrite
that passes, a missing-story advisory, gates settled by commands that ran, a gate skipped *with its
reason*, and it ends on `awaiting-you`.

> Replaying truncates the target project's event stream. Against a project it did not create, the
> script refuses rather than clobbering a run in progress — `--force` overrides.

**The page on its own** — `viewer/app.html` is one self-contained file. Open it directly, with no
server at all, and it replays a recorded run from the sample bundled inside it.
