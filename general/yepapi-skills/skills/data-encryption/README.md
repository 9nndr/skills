# Data Encryption Skill

> Your AI just stored credit card numbers and SSNs as plaintext in the database — one breach and it is a front-page data leak

## Install

```bash
npx skills add YepAPI/skills --skill data-encryption
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to encrypt sensitive data at rest and in transit using modern cryptographic standards. Without this, your AI stores PII as plaintext in the database, uses MD5 or SHA for passwords, and skips TLS for internal services — meaning a single database breach or network sniff exposes every user's personal data in readable form.

## Key Features

- **AES-256-GCM Encryption** — PII columns encrypted at the application level with authenticated encryption, so even a full database dump yields only ciphertext
- **TLS Everywhere** — All connections enforced over HTTPS with automatic HTTP-to-HTTPS redirects and HSTS headers, eliminating man-in-the-middle attacks
- **Proper Password Hashing** — bcrypt or argon2id with appropriate cost factors, never fast hashes like SHA-256 or MD5 that can be brute-forced in seconds
- **Hash-and-Encrypt Pattern** — Emails hashed with SHA-256 for lookup and encrypted with AES-256-GCM for display, enabling search without storing plaintext
- **Encrypted Backups** — Database backups encrypted before storage with keys managed separately, so a stolen backup file is useless without the key

## Use Cases

- AI stores user phone numbers and addresses as plaintext columns — a SQL injection attack or leaked database backup exposes every user's personal information
- AI hashes passwords with `crypto.createHash('md5')` — an attacker with a rainbow table cracks 90% of passwords in minutes
- AI connects microservices over HTTP on the internal network — anyone on the same network can sniff authentication tokens and API responses
- AI stores the encryption key in the same database as the encrypted data — a single breach gives the attacker both the lock and the key

## How It Works

Once installed, your AI coding agent automatically writes secure code by default. No configuration needed — just describe what you want to build and the agent applies security best practices behind the scenes.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
