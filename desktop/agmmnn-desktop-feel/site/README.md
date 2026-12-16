# Site

Static documentation site for the skills, generated from the repo itself: `skills/*/SKILL.md`, `RULES.md` and `site/content.json`. No dependencies.

```bash
node site/build.mjs                                   # writes site/dist/
python3 -m http.server 4321 --directory site/dist     # preview at http://localhost:4321
```

- `content.json` holds what the skill files don't: groups and their order, card titles and taglines, "when to use", "pairs with", example prompts and which thumbnail a page shows.
- The build fails if `node scripts/sync-shared.mjs --check` would, so the copies inside the skills never drift from `RULES.md`.
- Symptom tables, rule titles, the first paragraph of each fix ("why"), detect patterns and verify targets come from the skill files and `RULES.md`. Edit those, rebuild, and the site follows.
- `assets/` is copied as-is: `style.css`, `app.js`, `icon.svg`.

Pages: overview, one page per skill (with an anchor per rule, e.g. `/skills/desktop-native/#dn-04`), and `/rules/` with a filter. ⌘K / Ctrl+K searches skills and rules.
