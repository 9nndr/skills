Skills are organized into bucket folders under `skills/`:

- `indie-saas/` — Next.js indie SaaS decision skills (published)
- `in-progress/` — drafts not yet ready to ship (not published)

Every skill in a published bucket must have: an entry in `.claude-plugin/plugin.json`, an entry in the top-level `README.md` Reference section (name linked to its `SKILL.md`), and an entry in its bucket `README.md`. Skills in `in-progress/` must not appear in any of these.

`evals/` and `run-loop-results/` directories inside skills are local development artifacts — they are gitignored and must never be committed.

Third-party skills (anything with someone else's LICENSE or a `source:` field pointing elsewhere) do not belong in this repo — they live in `~/.agents/skills/`.
