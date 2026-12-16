<div align="center">

# 🧹📱 Clean Your Phone

### Your AI phone technician. Debloat any Android phone safely, with Claude Code.

**Interview → backup → deep scan → explained table → you approve → clean → re-scan → test.**
No root. No custom ROM. Every change reversible.

[![Claude Code Skill](https://img.shields.io/badge/Claude%20Code-Skill-D97757?logo=anthropic&logoColor=white)](https://docs.claude.com/en/docs/claude-code/skills)
[![Android](https://img.shields.io/badge/Android-ADB%2C%20no%20root-3DDC84?logo=android&logoColor=white)](#-supported-phones)
[![iPhone](https://img.shields.io/badge/iPhone-guided%20privacy%20review-000000?logo=apple&logoColor=white)](#-supported-phones)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/Mingo07-dev/Clean_your_phone?style=social)](https://github.com/Mingo07-dev/Clean_your_phone/stargazers)

**English** · [Italiano](README.it.md)

</div>

---

## Why

Phones ship with **dozens of apps you never asked for**: vendor app stores that push installs, lock-screen "magazines" full of ads, hidden Facebook services, telemetry, carrier junk. Debloat tools exist, but they hand you a list of 300 cryptic package names and a "remove" button. One wrong tick and your phone stops receiving SMS.

**Clean Your Phone works differently.** It is a [Claude Code](https://claude.com/claude-code) skill that acts like a patient technician sitting next to you:

- 🗣️ **It asks first.** Who uses the phone? Which apps matter? Banking, WhatsApp, FM radio, hearing aids?
- 🔍 **It looks at everything.** 100% of packages, including invisible system services, plus the places malware hides.
- 📋 **It explains everything.** Every app in plain words: what it is, what it does, why keep it or remove it, and what risk you take.
- ✅ **You decide.** Nothing is removed without your explicit yes.
- ↩️ **It can always undo.** Every change is logged with a one-command restore.

Perfect for **your mum's phone**, a **work phone**, a **kid's first phone**, or the second-hand phone that is mysteriously slow.

## ✨ Features

| | |
|---|---|
| 🧑‍⚕️ **Guided interview** | Adapts to work, personal, elderly or child use, so nothing important disappears |
| 💾 **Backup gate** | Refuses to continue until you confirm a backup |
| 🔌 **Hand-holding setup** | Developer options and USB debugging, with exact paths for Samsung, Xiaomi, Oppo/Realme/OnePlus, Motorola, Pixel, Huawei |
| 🔬 **Deep scan** | Every package (system, user, disabled, already removed), installer, version and install date |
| 🛡️ **Security audit** | Device admins, accessibility services, notification listeners, overlays, sideloaded apps, VPN, private DNS, default apps, patch level |
| 📊 **Explained table** | Remove / Keep / Ask for every item, with what it is, why, and the risk |
| 🚫 **Built-in guardrails** | A never-remove list, and a script that refuses to touch critical components |
| ↩️ **100% reversible** | `pm uninstall --user 0` only, a log of every change, `restore.sh` to undo one or all |
| 🔁 **Re-scan** | Catches apps that come back after signing in to Google or after updates |
| ✅ **Final test checklist** | Calls, SMS, data, camera, banking apps, notifications, payments, Bluetooth |
| 🍎 **iPhone mode** | Guided removal of Apple apps plus a privacy and security review (no jailbreak) |
| 🔒 **Private by design** | Scans stay on your computer; nothing is uploaded |

## 🚀 Quick start

**Requirements:** [Claude Code](https://claude.com/claude-code) (CLI or desktop app), a USB data cable, and `adb` (the skill helps you install it).

### Option A: plugin (recommended)

In Claude Code:

```
/plugin marketplace add Mingo07-dev/Clean_your_phone
/plugin install clean-your-phone@clean-your-phone
```

### Option B: manual

```bash
git clone https://github.com/Mingo07-dev/Clean_your_phone.git
mkdir -p ~/.claude/skills
cp -r Clean_your_phone/skills/clean-your-phone ~/.claude/skills/
```

### Then just ask

> *"Help me clean up my mum's Samsung, it's full of ads"*
>
> *"Debloat this Xiaomi, I'll use it only for work"*
>
> *"Check if this phone has anything dangerous on it"*

## 🧭 How it works

```mermaid
flowchart LR
    A[🗣️ Interview] --> B[💾 Backup]
    B --> C[🔌 Connect<br/>USB debugging]
    C --> D[🔬 Deep scan<br/>+ security checks]
    D --> E[📊 Explained table<br/>Remove / Keep / Ask]
    E --> F{✅ You approve}
    F -- changes --> E
    F -- yes --> G[🧹 Clean<br/>logged + reversible]
    G --> H[🔁 Reboot<br/>+ re-scan]
    H --> I[📱 Test checklist]
    I -- something broken --> J[↩️ restore.sh]
    I -- all good --> K[🔒 Turn off<br/>USB debugging?]
```

## 👀 What you see

An excerpt of a proposal table (Realme phone, used for work):

| Friendly name | Package | What it is and what it does | Why keep / why remove | Risk | Proposal |
|---|---|---|---|---|---|
| ⚠️ Facebook Services | `com.facebook.services` | Hidden Meta service, runs in the background even without Facebook installed | Collects data, no benefit for the user | Low | **Remove** |
| Lock-screen magazine | `com.heytap.pictorial` | Changes the lock-screen wallpaper with "stories" | Main source of lock-screen ads | Low | **Remove** |
| HeyTap push | `com.heytap.mcs` | Vendor push channel | Sends promotional notifications | Low | **Remove** |
| Google Drive | `com.google.android.apps.docs` | Cloud files | The user needs it for work | n/a | **Keep** |
| FM Radio | `com.android.fmradio` | Radio without internet | Depends on whether it's used | Low | **Ask** |
| Essential system components | `com.android.phone`, `…providers.telephony`, `…gms`, … | Calls, SMS, Play Services, updates | Required by the phone | High | **Keep** |

## 📦 What's inside

```
skills/clean-your-phone/
├── SKILL.md                    # the 8-phase guided workflow
├── scripts/
│   ├── analyze.sh              # read-only deep scan → phone-scan-<model>-<date>/
│   ├── remove.sh               # approved list → uninstall/disable for user 0, logged, guarded
│   └── restore.sh              # undo everything, or a single package
└── references/
    ├── never-remove.md         # components that must stay, per brand and chipset
    ├── bloat-catalog.md        # known ads/telemetry/bloat per vendor and carrier
    ├── security-checks.md      # how to spot adware, banking trojans, stalkerware
    ├── connect.md              # ADB setup and USB debugging, per brand
    └── iphone.md               # iPhone app cleanup + privacy/security review
```

The scripts also work on their own:

```bash
./scripts/analyze.sh                 # scan the connected phone
./scripts/remove.sh approved.txt     # remove an approved list (one package per line)
./scripts/restore.sh cleanup-log-*.tsv            # undo everything
./scripts/restore.sh cleanup-log-*.tsv com.foo    # undo one package
```

## 📱 Supported phones

| Platform | Support |
|---|---|
| Android 7+ (any brand) | ✅ Full: scan, explained table, removal, restore |
| Samsung · Xiaomi/Redmi/POCO · Oppo/Realme/OnePlus · Motorola · Pixel · Huawei/Honor | ✅ Brand-specific setup paths and bloat catalog |
| iPhone | 🟡 Guided: removable Apple apps, privacy and security settings (no system changes possible on iOS) |
| Computer | macOS · Linux · Windows (Git Bash or WSL) |

## 🆚 How it compares

| | Clean Your Phone | Universal Android Debloater | Manual `adb` |
|---|---|---|---|
| Explains each app in plain language | ✅ adapted to *your* use | 🟡 short descriptions | ❌ |
| Asks what you need before suggesting | ✅ | ❌ | ❌ |
| Security audit (admins, accessibility, overlays…) | ✅ | ❌ | ❌ |
| Backup reminder and test checklist | ✅ | ❌ | ❌ |
| Re-scan for apps that come back | ✅ | 🟡 | ❌ |
| Reversible | ✅ | ✅ | depends on you |
| Needs an AI assistant | yes (Claude Code) | no | no |

UAD-ng is a great tool, and its community lists are excellent. Clean Your Phone is for people who want a guided, explained, conversational process.

## 🛡️ Safety principles

1. **Nothing is removed without your explicit approval** of the final list.
2. **Reversible only:** `pm uninstall --user 0` / `pm disable-user`. Never root, bootloader unlock or flashing.
3. **When in doubt, keep.** Unknown packages are marked *Ask*, never guessed.
4. **Guardrails in code:** `remove.sh` refuses critical system packages even if they end up in the list.
5. **Privacy:** scans and logs stay on your computer. `.gitignore` excludes them in case you fork.

> [!WARNING]
> Debloating is done at your own risk. Removed apps stay on the system partition and can always be restored with `restore.sh` or a factory reset, but some vendor updates may behave unexpectedly. Always make a backup first. The skill insists on it.

## ❓ FAQ

<details>
<summary><b>Will I lose the warranty?</b></summary>

No. Nothing is rooted or unlocked. Apps are only uninstalled for the current user and are still on the system partition.
</details>

<details>
<summary><b>What if I remove something I need?</b></summary>

Run `restore.sh` with the log file (all, or only that package), or say *"bring back X"* to Claude. A factory reset also restores everything.
</details>

<details>
<summary><b>Some apps came back after an update. Why?</b></summary>

Google and some vendors reinstall "required" apps when you sign in or after updates. Run the skill again: phase 7 compares scans and finds what came back.
</details>

<details>
<summary><b>Does it work with Claude.ai in the browser?</b></summary>

No. It needs to run `adb` on a computer the phone is plugged into, so it requires Claude Code (CLI or the desktop app). Other agents that support `SKILL.md` skills and shell access may work too.
</details>

<details>
<summary><b>Is my data sent anywhere?</b></summary>

Package lists and scans are written to a local folder. The skill tells Claude not to send them to external services. Note that Claude itself reads them in the conversation, as with any file you work on.
</details>

## 🤝 Contributing

Found bloat that is not in the catalog? A brand whose menus are different? **PRs and issues are very welcome.** See [CONTRIBUTING.md](CONTRIBUTING.md). The most valuable contributions are entries for [`bloat-catalog.md`](skills/clean-your-phone/references/bloat-catalog.md) and [`never-remove.md`](skills/clean-your-phone/references/never-remove.md), each with the phone model you tested on.

If this saved you (or your mum) from lock-screen ads, **leave a ⭐**. It helps others find it.

## ⭐ Star history

[![Star History Chart](https://api.star-history.com/svg?repos=Mingo07-dev/Clean_your_phone&type=Date)](https://star-history.com/#Mingo07-dev/Clean_your_phone&Date)

## 📄 License

[MIT](LICENSE). Not affiliated with Google, Samsung, Xiaomi, Oppo, Realme, OnePlus, Motorola, Huawei, Apple or Anthropic. All trademarks belong to their owners.
