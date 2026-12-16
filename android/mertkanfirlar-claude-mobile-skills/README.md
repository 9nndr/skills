<div align="center">

# 📱 Claude Mobile Skills

**The missing mobile toolkit for Claude Code.**
Battle-tested [Skills](https://docs.claude.com/en/docs/claude-code/skills) that let Claude Code build, debug, and *ship* real React Native Android apps — not just toy demos.

[![Claude Code](https://img.shields.io/badge/Claude_Code-Skills-6C3EF4)](https://docs.claude.com/en/docs/claude-code)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
![Platform](https://img.shields.io/badge/platform-React_Native-61DAFB)

<br>

![demo](assets/demo.gif)

</div>

---

Every "awesome Claude Code" list is full of web and backend skills. **Mobile is a blind spot** — and it's exactly where agents get stuck: keystores, Gradle, native module linking, AdMob policy, Play Store review.

These skills encode the hard-won stuff: the traps that waste your afternoon and get your app *rejected* or your AdMob account *banned*. Written by someone who's shipped multiple apps to the Play Store, not scraped from docs.

## ✨ What's inside

| Skill | What it does |
|---|---|
| 🔑 **rn-android-release** | Signed, upload-ready `.aab` without the keystore/signing/Gradle traps |
| 🐛 **rn-debug-build-failures** | A decision tree for cryptic RN/Gradle build errors — stop guessing |
| 💰 **rn-admob-integrate** | AdMob the safe way: test ads in dev, real in prod, no account ban |
| 🚀 **rn-play-store-ship** | Through Play review alive: data safety, tracks, the rejection traps |
| 🏗️ **rn-new-arch-migrate** | Migrate to Fabric/TurboModules without the startup-crash surprise |

## 🚀 Quick start

Clone into your Claude Code skills directory:

```bash
# project-level (shared with your team via git)
git clone https://github.com/MertkanFirlar/claude-mobile-skills .claude/skills/claude-mobile-skills

# or user-level (available in every project)
git clone https://github.com/MertkanFirlar/claude-mobile-skills ~/.claude/skills/claude-mobile-skills
```

That's it. Claude Code auto-discovers the skills. Now just ask:

> "Build me a signed release AAB for the Play Store"
> "My `bundleRelease` is failing with a duplicate class error, fix it"
> "Add AdMob banner + interstitial ads without getting me banned"

Claude picks the right skill automatically and follows the checklist.

## 💡 Why skills beat a long CLAUDE.md

Skills load **only when relevant** — Claude reads `rn-android-release` when you're shipping, not while you're writing a component. Zero token cost until you need them, and no runtime dependencies. Just markdown.

## 🤝 Contributing

Shipped an RN app and learned something painful? PRs welcome. One skill = one folder with a `SKILL.md`. Keep it: a real trap, the real fix, a checklist.

## 📜 License

MIT — use it, fork it, ship with it.

---

<div align="center">
<sub>If this saved you an afternoon of Gradle pain, drop a ⭐ — it's how other mobile devs find it.</sub>
</div>
