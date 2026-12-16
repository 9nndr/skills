---
name: deployment
description: "Vercel/Railway/Fly.io deployment — env vars, health checks, CI/CD."
homepage: https://yepapi.com/skills/deployment
metadata:
  tags: [deployment, vercel, ci-cd, devops]
---

# Deployment

## Rules

- Environment variables: `.env.local` for dev, platform env vars for production — never commit `.env`
- Health check endpoint: `GET /api/health` returns `{ status: "ok" }`
- Preview deployments: every PR gets a preview URL (Vercel/Netlify/Railway)
- Rollback strategy: keep previous deployment ready, one-click rollback
- CI/CD: tests must pass before deploy — never skip
- Domain setup: CNAME for custom domain, SSL auto-provisioned
- Build command: `npm run build` — should complete without errors or warnings
- Output logs: structured JSON logging for production, human-readable for dev
