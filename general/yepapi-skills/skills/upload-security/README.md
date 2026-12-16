# Upload Security Skill

> Your AI just saved the uploaded file with the user's original filename to the public folder — enjoy the path traversal and arbitrary code execution

## Install

```bash
npx skills add YepAPI/skills --skill upload-security
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to handle file uploads safely by validating content at the byte level, enforcing size limits, and storing files securely. Without this, your AI trusts the file extension and Content-Type header (both trivially faked), saves files to the public directory with the original filename (enabling path traversal and XSS through uploaded HTML), and skips size limits (allowing disk exhaustion denial-of-service).

## Key Features

- **Magic Byte Validation** — Checks actual file bytes against known signatures (JPEG, PNG, PDF, etc.) instead of trusting the extension or Content-Type header that attackers control
- **Server-Side Size Limits** — Enforced before the file is fully processed, preventing memory exhaustion from oversized uploads
- **Random Filenames** — `crypto.randomUUID()` replaces original filenames, eliminating path traversal attacks (`../../etc/passwd`) and filename collision issues
- **Secure Storage** — Files stored in S3/R2 or outside the webroot, so uploaded HTML or SVG files cannot be served as executable web pages
- **Image Dimension Validation** — Checks pixel dimensions to prevent pixel flood attacks where a 1x1 compressed image decompresses to gigabytes in memory

## Use Cases

- AI saves uploads with the original filename to `/public/uploads/` — an attacker uploads `../../../app/page.tsx` and overwrites application code, or uploads `exploit.html` that executes JavaScript in the app's origin
- AI checks the file extension is `.jpg` but not the actual content — an attacker uploads a PHP/Node script as `shell.jpg`, and if the server ever serves it with the wrong Content-Type, it executes
- AI accepts file uploads with no size limit — an attacker uploads a 50GB file that fills the server disk and crashes the application for all users
- AI trusts the client-sent Content-Type header — `malware.exe` is uploaded with `Content-Type: image/jpeg` and passes all validation

## How It Works

Once installed, your AI coding agent automatically writes secure code by default. No configuration needed — just describe what you want to build and the agent applies security best practices behind the scenes.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
