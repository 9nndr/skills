# mobile-app-skills

Claude Code skills I use to ship and market my own mobile apps. Each skill lives in `skills/<name>/` with a
`SKILL.md` and whatever files it needs.

| | Skill | What it does |
| --- | --- | --- |
| <img src="docs/icons/store-capture.png" width="56" alt=""> | [store-capture](skills/store-capture/SKILL.md) | Captures real, localised store screenshots and recordings on devices that belong to one app. |
| <img src="docs/icons/editorial-store-screenshots.png" width="56" alt=""> | [editorial-store-screenshots](skills/editorial-store-screenshots/SKILL.md) | Turns a plain App Store or Google Play screenshot set into an editorial strip. |
| <img src="docs/icons/app-promo-video.png" width="56" alt=""> | [app-promo-video](skills/app-promo-video/SKILL.md) | Builds reels, App Store previews and UGC-style ads from real captures, behind a QA gate on the encoded file. |
| <img src="docs/icons/expo-live-activities.png" width="56" alt=""> | [expo-live-activities](skills/expo-live-activities/SKILL.md) | Adds Live Activities, widgets and an Apple Watch app to an Expo app, and keeps them right across devices. |
| <img src="docs/icons/agent-qa-flows.png" width="56" alt=""> | [agent-qa-flows](skills/agent-qa-flows/SKILL.md) | Has agents run short QA flows on a real build, with pass conditions that were shown to fail. |

## How the skills fit together

```mermaid
flowchart LR
    LA["expo-live-activities<br/>build the feature"] -.-> APP(("the app"))
    APP --> CAP["store-capture<br/>real captures, every locale"]
    CAP --> ED["editorial-store-screenshots<br/>the store set"]
    CAP --> VID["app-promo-video<br/>reels and app previews"]
    ED -- "headlines and story" --> VID
    APP <-. "does it still work?" .-> QA["agent-qa-flows<br/>checks before a release"]
```

Three skills run in order on marketing work: capture the app, build the screenshot set, cut the video. Both the set
and the video use the same captures, so a screen looks the same on the listing and in the ad. The other two
are about the app itself. What `expo-live-activities` builds (a Lock Screen card, a widget) is often what the
marketing skills end up showing. `agent-qa-flows` checks a build before a release.

## store-capture

A store screenshot is evidence, and most capture defects are invisible while you take the shot: another app's Live
Activity in the Dynamic Island, last night's data on a clone, an English status bar over a Greek app. The skill gives
Claude the checks that catch them first:

1. **A device per app.** Simulators and emulators created for this app alone, resolved by name on every run. Android
   serials change after a restart, so the skill resolves them from the AVD name.
2. **Seeded demo state.** Demo data on the device or a capture account, never production, with a frozen reference
   date and a relaunch after every seed.
3. **Capture-only states behind a build-time flag.** A co-parent on the board or a paid plan comes from a flag that
   only the local capture build sets, rendering the real component.
4. **The device's own language.** Each locale switches the simulator's system language and reboots it, so the status
   bar and keyboard match the app. Published offscreen renders use a fixed locale instead.
5. **9:41, full signal, full battery** on iOS and Android.
6. **The smallest device in the longest locale** before anything ships.

It hands full-device captures to `editorial-store-screenshots` and recordings to `app-promo-video`. Needs Xcode
for iOS and the Android SDK for Android.

## editorial-store-screenshots

A plain store set describes screens: one phone per panel, a flat background, a small caption that names the
screen. The editorial set makes one claim per panel and uses the screen as evidence. It alternates brand, neutral
and dark grounds, sets a two-voice headline (a short sans setup, then the payoff in an italic serif), tilts the
phones, lifts the card that proves the claim out of the device, and lets one phone run across two panels.

![BabyTrack+ on the App Store: the plain 1.4.8 set above, the editorial 1.5.0 set below](docs/babytrack-before-after.jpg)

[BabyTrack+](https://babytrack.plus) 1.4.8 above, 1.5.0 below. The 1.5.0 set was built with this skill and went
live on both stores on 2026-11-26.

The skill gives Claude the rules and their order:

1. **Product rules first.** The app's own screenshot guide, listing copy and claim limits (no prices, no ratings,
   no medical claims) beat anything in the skill.
2. **Real captures only.** Every phone and every lifted card is a crop of an actual capture. A claim with no
   capture goes on a "needs capture" list. Claude never draws or generates a screen.
3. **One claim per panel.** The strip is written as sentences before any layout. Headlines are two lines, four
   words at most, and each passes a "so what?" test.
4. **Colour and type from the brand.** Grounds and fonts come from the app's theme file, with script coverage
   checked for every locale.
5. **Measured seams.** A script reports every phone and card's distance from the panel edges, so nothing ends as
   a sliver at a seam.
6. **Ship it as a test.** The skill sizes a Product Page Optimization or Play store listing experiment rather than
   swapping the live set on faith.

It produces a brief (audit table, the strip as sentences, palette, fonts, panel table, test plan), the rendered
strip, and per-panel PNGs at 1320 x 2868. Google Play gets its own build: upright phones and a smaller headline
block.

### The template

`skills/editorial-store-screenshots/template/` is a working six-panel deck with labelled placeholder captures, a
render script and the seam check. Copy it into your assets repo, drop your captures into `captures/<lang>/`, and
Claude edits the layout from there.

![The template rendered with its placeholder captures](docs/template-strip.png)

Rendering needs Chrome or Chromium and ImageMagick 7.

### Neighbouring skills

The editorial skill does one job and leaves three neighbouring jobs to other skills. It works without them.

| Job | Skill | Notes |
| --- | --- | --- |
| Capture the app | [store-capture](skills/store-capture/SKILL.md) | In this repo. Any real capture works too: `xcrun simctl io <udid> screenshot`, Maestro, or a device. |
| Scaffold a screenshot editor | [app-store-screenshots](https://github.com/ParthJadhav/app-store-screenshots) | A Next.js editor with device frames and export sizes. Use it when you want a GUI. This skill works on a plain HTML stage instead. |
| Audit the listing text | `aso` from [marketingskills](https://github.com/coreyhaines31/marketingskills) | Title, subtitle, keywords and description. The headlines in the artwork should agree with them. |

Headline copy also goes through [no-ai-slop](https://github.com/petergyang/no-ai-slop) before it ships, if you
have it installed.

## app-promo-video

Composing a promo cut is the easy part. The defects that cost days came from three places: the wrong asset in the
device, copy fighting the cut, and nobody looking at the encoded file. The skill covers the whole path from brief to
delivery:

1. **One role, one promise.** A launch introduction, a feature demo, a use-case story or an update, decided before any
   concept, with every feature checked against the current build.
2. **The right format first.** App Store previews are 886 x 1920 on current iPhones and may not show a device frame;
   the Google Play preview is a YouTube link; social safe zones stay provisional until measured on a real phone.
3. **Real captures, retimed.** Full-device masters only, and simulator recordings put on a constant frame rate before
   any cut point is chosen, because simctl's timestamps place the same frame in different spots in different tools.
4. **Registry device chrome.** Phones come from the HyperFrames registry, zoomed as a whole and never rotated in 3D.
5. **A fail-closed QA gate on the mp4.** Frames extracted at every cut, hold and both sides of every jump, read one by
   one, and scored against a fail list: letterboxed screens, stacked headlines, ghosted UI, a hidden status bar, copy
   over the device, safe-zone hits, a framed App Store preview. No script signs a review.
6. **Store delivery that processes.** A full-bleed preview with a silent stereo track at High@4.0 and a constant 11
   Mbps, read back from App Store Connect, and a cover frame chosen after the opening settles.

A reference on AI UGC ads covers the format that worked for BabyTrack+: lifestyle b-roll under a first-person voiceover,
with the real app cut in as phone-shaped inserts and no generated screen anywhere.

Prerequisites: [HyperFrames](https://github.com/heygen-com/hyperframes) for composing and rendering, and ffmpeg.
[/brag](https://github.com/latent-spaces/brag) is optional; its launch videos go through the same QA gate.

## expo-live-activities

A Live Activity, a widget and a Watch complication each run in another process, on the system's schedule, often when
your JavaScript is not running at all. The skill is built from the bugs BabyTrack+ shipped and fixed in its "Asleep
now" Live Activity, which runs on both parents' phones:

```mermaid
flowchart LR
    S["start in the app<br/>(foreground only)"] --> P["push-to-start on the<br/>co-parent's phone"]
    P --> U["update by push<br/>to every token"]
    U --> R["replace before<br/>iOS ends it at 8 h"]
    R --> U
    U --> E["end with a final state<br/>(two-tap button or push)"]
```

- **Pick the route.** `expo-widgets` for display-only widgets and activities written in React;
  [`@bacons/apple-targets`](https://github.com/EvanBacon/expo-apple-targets) plus a local Expo module when you need
  Lock Screen buttons that change data, a shared database or a Watch app.
- **The lifecycle.** Start before any slow work, one activity per record, tokens reported and replaced, push-to-start
  sent straight to APNs and held until the new token arrives, renewal before the 8-hour limit, a static view once
  stale.
- **Actions on labelled buttons.** A `LiveActivityIntent` button that needs two taps to end something, because the
  Lock Screen runs it without unlocking.
- **Widgets and Watch.** App Group storage shared safely between processes, JSON decoded field by field, timelines
  that tick without reloads, and WatchConnectivity channels picked by the delivery guarantee they give, with a native
  delegate that receives data when JS is not running.

Swift and TypeScript references show the attributes type, the start, renew and end calls, the intent, the Lock Screen
view and an APNs sender with no dependencies.

## agent-qa-flows

An agent can follow a page of instructions on an emulator and report whether a feature works. It is also quick to
say PASS: a vague instruction gets a generous reading, and an agent that can see the code explains the bug away. This
skill covers writing flows whose PASS you can rely on:

1. **Pass conditions that can fail.** "Within 2 minutes of stop time minus the new start time" instead of "the
   duration looks right", with the wrong value named when you can predict it.
2. **An app facts file.** Hidden options, sheets that cover a screen and test server limits, so normal behaviour is not
   reported as a bug.
3. **Testers who see only the screen.** A new agent for each flow, with no access to the code and no word about what
   changed. A step they are unsure about is a FAIL. A test that could not run is BLOCKED, so it is not mistaken for a
   bug or a pass.
4. **The same start every time.** A script clears the app on an Android emulator. It refuses phones and builds it cannot
   recognise as test builds, and sets the text size, theme, screen size and language for the run.
5. **A planted bug.** Each flow has to fail on a broken build once. Until then it is listed as "not proven".
6. **Counts, not single runs.** A flow that depends on timing runs several times, and one FAIL in four is reported as
   one in four.

The template folder has the tester instructions, a brief for reproducing a bug report, an app facts file, an example
flow and the reset script. Flows are
plain text in the style of Expo's [QA Swarm](https://docs.expo.dev/agentic-workflows/qa-swarm/), and run locally
without it.

You need an Android emulator with a staging build, or a development build that calls a test server. If a flow needs a
sign-in, you also need [Maestro](https://maestro.mobile.dev). On iOS you need your own reset script. Purchases, push and
Google or Apple sign-in still need a person with a phone.

The phone setups and the brief for reproducing a bug report were inspired by
[mobile-agent-testers](https://github.com/pierridotite/mobile-agent-testers), which sends personas through an app to
find what nobody thought to test.

## Install

Pick one.

**Claude Code plugin.** In Claude Code:

```text
/plugin marketplace add dimeloper/mobile-app-skills
/plugin install mobile-app-skills@mobile-app-skills
```

The plugin installs all five skills.

**skills CLI.** Works with Claude Code and other agents. Name the skills you want:

```bash
npx skills add dimeloper/mobile-app-skills --skill store-capture
npx skills add dimeloper/mobile-app-skills --skill editorial-store-screenshots
npx skills add dimeloper/mobile-app-skills --skill app-promo-video
npx skills add dimeloper/mobile-app-skills --skill expo-live-activities
npx skills add dimeloper/mobile-app-skills --skill agent-qa-flows
```

**By hand.** Copy the skill folders into your personal skills:

```bash
git clone https://github.com/dimeloper/mobile-app-skills.git
mkdir -p "$HOME/.claude/skills"
cp -R mobile-app-skills/skills/* "$HOME/.claude/skills/"
```

Then ask in plain words: "take the store screenshots in every language", "redesign our App Store screenshots",
"make a 30-second App Store preview", "add a Live Activity for the running timer",
"write QA flows for this app and run them before we release".

## License

MIT, see [LICENSE](LICENSE). Copyright DK Digital Studios (Dimitrios Kyriakakis).
