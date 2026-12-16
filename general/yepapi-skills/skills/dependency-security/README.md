# Dependency Security Skill

> Your AI just installed a package with 12 weekly downloads and a postinstall script — hope you trust that anonymous maintainer

## Install

```bash
npx skills add YepAPI/skills --skill dependency-security
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to treat npm packages as untrusted code and verify dependencies before and after installation. Without this, your AI installs packages without checking their legitimacy, skips `npm audit` entirely, and uses wildcard version ranges — making your app vulnerable to supply chain attacks where a single compromised package injects malware into your production build.

## Key Features

- **CI Audit Gate** — `npm audit` runs on every build and fails on high/critical vulnerabilities, so known exploits never ship to production
- **Lockfile Verification** — `lockfile-lint` confirms all packages resolve from the official npm registry, catching registry hijacking attacks
- **Version Pinning** — Major versions pinned with `^` so a malicious major release cannot auto-install into your project
- **Real-Time Alerts** — Snyk, Socket.dev, or Dependabot continuously monitors your dependency tree and alerts on new vulnerabilities within hours
- **Transitive Dependency Awareness** — Audits the full dependency tree, not just direct dependencies, since most vulnerabilities hide in sub-dependencies

## Use Cases

- AI adds a utility package that has a nearly identical name to a popular library (typosquatting) — the fake package runs a postinstall script that exfiltrates your `.env` file
- AI uses `"*"` as a version range for convenience — a compromised publish of any version instantly runs in your next `npm install`
- AI installs a package with a known critical vulnerability that was reported months ago — without `npm audit` in CI, it ships to production
- AI adds a dependency that pulls in 200 transitive packages — one of them contains a backdoor that was injected through a hijacked maintainer account

## How It Works

Once installed, your AI coding agent automatically writes secure code by default. No configuration needed — just describe what you want to build and the agent applies security best practices behind the scenes.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
