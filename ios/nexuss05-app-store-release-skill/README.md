<p align="center">
  <img src="assets/banner-dither.png" alt="App Store Release, a Claude Code skill to ship iOS, iPadOS, macOS, watchOS, visionOS and tvOS apps from Xcode to App Store review" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue"></a>
  <img alt="Claude Code skill" src="https://img.shields.io/badge/Claude%20Code-skill%20%2B%20plugin-8A5CFF">
  <img alt="Platforms" src="https://img.shields.io/badge/platforms-iOS%20%7C%20iPadOS%20%7C%20macOS%20%7C%20watchOS%20%7C%20visionOS%20%7C%20tvOS-black">
</p>

# App Store Release: an AI agent skill for shipping Apple apps (Claude Code, Codex, Cursor, Copilot…)

**An [Agent Skill](https://agentskills.io) and Claude Code plugin that takes an iOS, iPadOS, macOS, watchOS, visionOS or tvOS app from Xcode to "Add for Review" in App Store Connect.** On the Mac it can also take an app to a notarized download.

It started from shipping a real SwiftUI + CloudKit app in 2026, and was then generalized to every Apple platform and to the most common backends. It records the traps that cost time along the way.

| Platforms | Backends and services |
|---|---|
| iOS, iPadOS | CloudKit (schema deploy, indexes, sharing) |
| macOS: Mac App Store **and** Developer ID + notarization (DMG, Sparkle) | Firebase (rules, App Check, FCM, privacy) |
| watchOS (companion or independent) | Supabase (RLS, migrations, keys, auth redirects) |
| visionOS (native or iPad-compatible) | Your own server / serverless (Vercel, Cloudflare, AWS…) |
| tvOS | Push notifications (APNs keys, sandbox vs production) |
| TestFlight, Ad Hoc, custom apps | In-app purchases and subscriptions (StoreKit), Sign in with Apple, account deletion |

## What it does

- **Pre-submission review audit:**
  - scans your code, build settings and Store metadata against Apple's App Review Guidelines (Safety, Performance, Business, Design, Legal), including the October 2026 update (2.3.14 creative assets, 2.5.19 hidden features, nonconsensual imagery);
  - works for Swift, Objective-C, React Native, Expo and Flutter;
  - returns a verdict and findings with `file:line` evidence, risk level and fix;
  - adds checklists per app type (AI, subscriptions, UGC, kids, health, games, macOS, crypto, VPN);
  - covers blocking requirements (SDK, age rating social media questions, medical device status, age-assurance laws, foldable screenshots);
  - adds an entitlements audit and a fill-in template for the six-part review notes Apple expects for new apps.
- **Store assets done right:**
  - every screenshot, app preview, icon, product-page header, search-results and In-App Event spec;
  - the list of things Apple rejects in store art;
  - a capture-and-compose pipeline;
  - a validator (`check_assets.py`) for exact sizes, alpha channel and format.
- **Project hygiene:**
  - launch screen and orientation rules of the iOS 27 SDK;
  - sandbox and hardened runtime;
  - privacy manifests;
  - export compliance;
  - the XcodeGen trap that silently ships an iPhone app as iPhone + iPad.
- **Archive, upload, processing.** Multi-platform app records and Universal Purchase.
- **App Store Connect record:** categories, age rating, App Privacy and **Pricing and Availability**. A new app gets no price and no countries by default, so the skill asks for them, sets both, and checks them after saving.
- **App Store Connect at speed:**
  - metadata in many languages through the App Store Connect web API (or the official API / fastlane);
  - avoiding the false "name already in use" error;
  - uploading screenshots and review videos.
- **Screenshot and icon sizes for every platform**, plus the product-page header and search-results art.
- **Support, privacy and marketing pages:**
  - generate multilingual single-file pages;
  - host them on **GitHub Pages**, **Vercel** or your own site;
  - verify they're live.
- **Backend production readiness** before review.
- **The complete "Add for Review" checklist**, a review notes template, and what to do after a rejection.

### Store graphics at a glance

<p align="center">
  <img src="assets/store-graphics-sizes.png" alt="App Store graphics drawn to scale: universal 5244×2950 PNG, product page header 3840×1646, search results 3840×2560, iPhone 6.9-inch 1320×2868, iPad 13-inch 2064×2752, foldable iPhone 2007×2853, app preview 886×1920, app icon 1024×1024, Apple Watch 422×514" width="100%">
</p>

The skill knows every size and rule shown above, and `check_assets.py` checks your files against them before upload.

## Install

<p align="center"><img src="assets/install.png" alt="Install the skill in Claude Code, Claude.ai, Codex, Cursor, GitHub Copilot, Gemini CLI, Windsurf or ChatGPT" width="100%"></p>

### Option A: as a Claude Code plugin (recommended)

In Claude Code:
```
/plugin marketplace add Nexuss05/app-store-release-skill
/plugin install app-store-release@app-store-release-skill
```
Or from a terminal:
```bash
claude plugin marketplace add Nexuss05/app-store-release-skill
claude plugin install app-store-release@app-store-release-skill
```
Updates arrive with `/plugin marketplace update`.

### Option B: copy the skill folder

```bash
git clone https://github.com/Nexuss05/app-store-release-skill.git
mkdir -p ~/.claude/skills
cp -R app-store-release-skill/skills/app-store-release ~/.claude/skills/
```
Use `<project>/.claude/skills/` instead to enable it for one project only.

### Option C: Claude.ai (web and desktop apps)

1. Download `app-store-release.zip` from the [latest release](https://github.com/Nexuss05/app-store-release-skill/releases/latest). It contains the `app-store-release/` folder with `SKILL.md`, `references/` and `templates/`.
2. In Claude, open the Skills settings (Customize → Skills), choose **Upload a skill** and select the zip. Code execution must be enabled.

The exact menu labels may change; see Anthropic's help article on using skills in Claude.

### Option D: OpenAI Codex plugin

```bash
codex plugin marketplace add Nexuss05/app-store-release-skill
```
Then open Codex, run `/plugins`, pick **App Store Release** and install it. Start a new thread and use `$app-store-release`, or just ask to get the app ready for review.

### Option E: Cursor, GitHub Copilot, Gemini CLI and other agents

The skill follows the open [Agent Skills](https://agentskills.io) format (`SKILL.md` + folders), which many coding agents read. The easiest way to install it into any of them is the [`skills`](https://github.com/vercel-labs/skills) CLI:

```bash
npx skills add Nexuss05/app-store-release-skill            # asks which agents you use
npx skills add Nexuss05/app-store-release-skill -g -a codex   # one agent, for all projects
```

Manual install is just copying `skills/app-store-release/` into the agent's skills folder:

| Agent | All projects | One project |
|---|---|---|
| OpenAI Codex | `~/.codex/skills/` | `.agents/skills/` |
| Cursor | `~/.cursor/skills/` | `.agents/skills/` |
| GitHub Copilot | `~/.copilot/skills/` | `.agents/skills/` |
| Gemini CLI | `~/.gemini/skills/` | `.agents/skills/` |
| Windsurf | `~/.codeium/windsurf/skills/` | `.windsurf/skills/` |
| OpenCode | `~/.config/opencode/skills/` | `.agents/skills/` |
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |

The paths come from the `skills` CLI and change as agents evolve, so check your agent's docs if one isn't picked up.

### Option F: ChatGPT, Gemini and any other AI (single file)

For assistants that don't read skill folders, download **[`dist/app-store-release.md`](dist/app-store-release.md)**. It is one self-contained file: the workflow, every reference and the templates. You can:
- add it as **knowledge** to a custom GPT, a Gemini Gem or a Claude Project;
- paste it into custom instructions or a rules file (`AGENTS.md`, `.cursor/rules/`, `.github/copilot-instructions.md`);
- attach it to a chat and say *"follow this playbook to publish my app"*.

## Use it

<p align="center"><img src="assets/use-it.png" alt="Example chat: asking Claude whether Apple will reject the app; the skill replies with a review audit" width="100%"></p>

Just ask, for example:
- *"publish this app on the App Store"*;
- *"will Apple reject this app? Audit it before I submit"*;
- *"notarize my Mac app"*;
- *"prepare the Apple Watch screenshots"*;
- *"check my screenshots and header art before upload"*;
- *"get Firebase ready for production"*;
- *"why can't I add for review?"*.

The skill loads automatically when it fits the request. You can also call it directly: `/app-store-release` (as a plugin: `/app-store-release:app-store-release`).

On first use Claude asks for your **defaults**: Team ID, bundle ID pattern, copyright, languages, support email, hosting, price and availability (countries). Put them in your `CLAUDE.md` or let Claude remember them, so you're only asked once. The skill itself contains no personal data.

### What Claude will *not* do on its own

These stay with you, by design:
- submitting for review or releasing;
- deploying a CloudKit schema or running production migrations;
- entering personal data, banking or tax details;
- handling secrets: `.p8` keys, passwords, service-role keys;
- installing builds on your devices.

## Structure

```
.claude-plugin/               Claude Code plugin + marketplace manifests
.codex-plugin/, .agents/      Codex plugin + marketplace manifests (agents/openai.yaml: Codex UI)
dist/                         single-file version + zip (built by scripts/build-dist.sh)
skills/app-store-release/
  SKILL.md                    the workflow (always loaded)
  references/
    platforms.md              iOS, iPadOS, macOS, watchOS, visionOS, tvOS, React Native/Expo/Flutter, TestFlight
    backends.md               CloudKit, Firebase, Supabase, servers, push, IAP, accounts
    asc-api.md                driving App Store Connect quickly and verifiably
    review-audit.md           guideline audit: what to grep, app-type checklists, entitlements, review notes
    store-assets.md           screenshots, previews, icon, header/search art: specs, rules, pipeline, upload
    web-pages.md              support/privacy/marketing pages and hosting
  templates/
    ExportOptions.plist                 App Store Connect upload
    ExportOptions-DeveloperID.plist     Mac direct distribution
    check_assets.py                     validates store images (size, alpha, format)
```
Claude reads only the reference files that apply to the app in front of it.

## Requirements

- macOS with Xcode 26 or later, and a paid Apple Developer Program membership.
- Optional, but recommended:
  - [XcodeGen](https://github.com/yonaskolb/XcodeGen);
  - the [GitHub CLI](https://cli.github.com);
  - `ffmpeg`;
  - Python 3 with Pillow;
  - the Vercel / Firebase / Supabase CLIs as needed;
  - a browser automation tool for Claude (e.g. Claude in Chrome) for the App Store Connect steps.

## Contributing

Issues and pull requests are welcome. Use the **Skill feedback** issue form for false alarms, missed rejections or outdated rules. Corrections are especially useful when Apple changes a size, a rule or a screen. `main` is protected: changes are merged after the maintainer's review. See [SECURITY.md](SECURITY.md) for reporting security problems privately.

## Disclaimer

Not affiliated with Apple, Anthropic, Google, Supabase or Vercel. App Store Connect, its internal web API, the review guidelines and accepted asset sizes change over time, so trust what App Store Connect and Apple's documentation tell you. Privacy-policy guidance is a template, not legal advice.

## License

MIT. See [LICENSE](LICENSE).

---

<sub>Keywords: App Store screenshots sizes 2026, app preview specs, product page header, search results asset, App Store preflight, App Store Review Guidelines audit, App Review Guidelines October 2026, app rejection checker, App Store pricing and availability, React Native App Store, Expo EAS submit, Flutter iOS release, Agent Skills, SKILL.md, Claude Code skill, Codex skill, Cursor skill, GitHub Copilot skill, Gemini CLI skill, ChatGPT instructions, Claude skill, Agent Skills, Claude Code plugin, Anthropic, App Store Connect, App Store submission, iOS app release, TestFlight, Xcode archive upload, macOS notarization, Developer ID, Mac App Store, watchOS, visionOS, Apple Vision Pro, tvOS, iPadOS, App Store screenshots sizes, App Privacy, privacy policy generator, support page, GitHub Pages, Vercel, CloudKit production, Firebase, Supabase, APNs, StoreKit, in-app purchases, Add for Review checklist.</sub>
