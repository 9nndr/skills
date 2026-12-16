> [!NOTE]
> **This skill lives in the main collection: [milad-ahmd/agent-skills](https://github.com/milad-ahmd/agent-skills/tree/main/skills/api-auth-auditor)**. Please ⭐ star it there; that's where updates land first.
> Docs: **https://milad-ahmd.github.io/agent-skills/skills/api-auth-auditor/** · Claude Code: `/plugin install all-skills --marketplace milad-ahmd/agent-skills`

<div align="center">

# 🛂 api-auth-auditor

**Map every API route's auth, roles and rate limits, then flag anonymous writes, IDOR and unthrottled logins. An Agent Skill for Claude Code, Cline, Cursor, Codex and other AI coding agents.**

[![License: MIT](https://img.shields.io/github/license/milad-ahmd/api-auth-auditor)](LICENSE)
[![Stars](https://img.shields.io/github/stars/milad-ahmd/api-auth-auditor?style=social)](https://github.com/milad-ahmd/api-auth-auditor)
![Category](https://img.shields.io/badge/category-Security%20%26%20Maintenance-blue)
![Works with](https://img.shields.io/badge/works%20with-Claude%20Code%20%7C%20Cline%20%7C%20Cursor%20%7C%20Codex-8A2BE2)

[Install](#-install) · [Usage](#-usage) · [How it works](skills/api-auth-auditor/SKILL.md) · [All skills](https://github.com/milad-ahmd/agent-skills)

</div>

> Part of **[agent-skills](https://github.com/milad-ahmd/agent-skills)**, a growing collection of practical skills for AI coding agents.

## 📦 Install

**One command (installs the whole collection):**

```bash
curl -fsSL https://raw.githubusercontent.com/milad-ahmd/agent-skills/main/install.sh | bash -s -- api-auth-auditor
```

**Manually (Claude Code):**

```bash
git clone https://github.com/milad-ahmd/api-auth-auditor /tmp/api-auth-auditor
mkdir -p ~/.claude/skills && cp -r /tmp/api-auth-auditor/skills/api-auth-auditor ~/.claude/skills/
```

**Per project:** copy `skills/api-auth-auditor` into `<project>/.claude/skills/`.
**Any other agent:** paste [`SKILL.md`](skills/api-auth-auditor/SKILL.md) into your rules or system prompt.

## 💬 Usage

Just ask your agent:

```text
Which API endpoints have no auth
Check our API for IDOR before release
```

The full workflow, rules and output format are in [`SKILL.md`](skills/api-auth-auditor/SKILL.md).

## 🧩 More skills

See the full collection: **[milad-ahmd/agent-skills](https://github.com/milad-ahmd/agent-skills)**.

## 🤝 Contributing

This repo is a read-only mirror. Please open issues and PRs in **[milad-ahmd/agent-skills](https://github.com/milad-ahmd/agent-skills)**.

## 📄 License

[MIT](LICENSE) © Milad Ahmadi

<div align="center">

**If this skill saved you time, a ⭐ helps others find it.**

</div>
