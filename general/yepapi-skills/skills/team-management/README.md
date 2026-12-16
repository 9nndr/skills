# Team Management Skill

> Organizations, invites, and roles that scale — email invitations with expiring tokens, seat-based billing, org switcher, and ownership transfer

## Install

```bash
npx skills add YepAPI/skills --skill team-management
```

Works with Claude Code, Cursor, Gemini CLI, Copilot, and [45+ more agents](https://github.com/vercel-labs/skills).

## What This Skill Does

Teaches your AI agent to build team and organization management with a proper many-to-many data model through memberships, email invitations with expiring tokens, role-based access (owner/admin/member), seat-based billing synced with Stripe, an org switcher in the UI, and ownership transfer flows. It prevents the common team management mistakes: data leaking between organizations, invitations that never expire, no ownership transfer path, and seat counts drifting out of sync with billing.

## Key Features

- **Organization data model** — Uses `Organization` to `Membership` to `User` many-to-many pattern with role on the membership, scoping every query to the current org via middleware
- **Email invitations** — Creates invitations with a unique token, assigned role, and 7-day expiry, sending an email link that works for both existing users and new signups
- **Role-based permissions** — Enforces owner/admin/member roles through middleware instead of scattered inline conditionals, with clear rules about who can invite, remove, and manage settings
- **Seat-based billing** — Syncs the Stripe subscription `quantity` with member count on every add/remove so billing always matches actual usage
- **Ownership transfer** — Lets the current owner select a new owner with password confirmation, swap roles atomically, and prevents the last owner from leaving without transferring first

## Use Cases

- You ask your AI to add teams and it creates the org/membership/user data model with role-scoped middleware that prevents data leaking between organizations
- You prompt for invitations and it builds the full flow: create token with expiry, send email, accept link for existing or new users, and auto-add to org with the assigned role
- You ask for billing integration and it syncs Stripe subscription quantity with member count on every add/remove, with a seat management UI showing usage vs plan limit
- You request an org switcher and it stores `currentOrgId` in the session, shows a dropdown in the header, and scopes all API calls to the selected organization

## How It Works

Once installed, your AI coding agent automatically follows these patterns when relevant tasks come up. No configuration needed — just describe what you want to build and the agent applies the right patterns and best practices.

## All Skills

Want all 110 skills? `npx skills add YepAPI/skills --all`

Browse the full collection at [yepapi.com/skills](https://yepapi.com/skills).

---

Part of [YepAPI Skills](https://github.com/YepAPI/skills) — 110 free agent skills for vibe coders.
