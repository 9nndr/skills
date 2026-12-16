# Contributing

Thanks for improving this skill set. This file covers how skills here are written, reviewed, and merged.

## Before you open a PR

1. **Check `SKILLS.md`** — is there already a skill that should own this content? Prefer adding a `references/` file to an existing skill over creating a near-duplicate. See "Update, don't duplicate" in the main README.
2. **One skill = one clear trigger condition.** If you can't describe when an agent should reach for it in one or two sentences, it's probably two skills, or not scoped tightly enough yet.

## Writing or editing a `SKILL.md`

### The `description` field is the most important thing you'll write

The YAML frontmatter (`name` + `description`) is the *only* part of a skill loaded into an agent's context by default — the agent decides whether to read the rest of the file based on `description` alone. Get this wrong and the skill either never triggers or triggers on the wrong requests.

**Rules for `description`:**
- Answer "should I read this skill right now?" — not "what does this skill do?"
- Lead with concrete trigger phrases: "Use whenever the user mentions X, asks about Y, or is doing Z."
- Do **not** summarize the skill's internal workflow/steps in the description. If the description explains the process, an agent can be tempted to act on the summary instead of reading the full skill — this has caused agents to skip steps in testing on other skill repositories. Keep process detail inside the body of `SKILL.md`, not the frontmatter.
- List specific trigger words/phrases a user is likely to type, not just abstract categories.

**Bad:** `description: Handles payment integration by creating checkout sessions and verifying webhooks.` (summarizes the workflow)
**Good:** `description: Integrate product-ready payment gateways (Stripe, Razorpay, PayPal)... Use whenever the user mentions payments, checkout, Stripe, Razorpay, subscriptions, billing, pricing plans, or invoicing.` (pure trigger)

### Structure

- Keep `SKILL.md` itself under ~500 lines. If a topic needs more, split the deep-dive into `references/<topic>.md` and point to it from the main file (see `react-three-fiber-3d`, `motion-design-toolkit`, `payment-gateway-integration` for the pattern).
- Prefer checklists, decision tables, and short code examples over long prose.
- Every skill should end with an "Example prompt this skill should trigger on" section — concrete, realistic, in the user's likely phrasing.
- Include an "Anti-patterns to flag" section where relevant — skills are as much about catching mistakes as producing output.

### Folder layout for a new skill

```
skills/<NN-category>/<skill-name>/
├── SKILL.md
└── references/          # optional, only if the topic needs progressive disclosure
    └── <topic>.md
```
`<skill-name>` must be kebab-case and match the `name:` field in the frontmatter exactly — the index generator and `npx skills --skill <name>` both key off this.

## Testing a skill before submitting

There's no automated eval harness yet (see the roadmap in the main README), so testing is manual:
1. Install the skill locally (`./install.sh` or point `npx skills` at your branch/fork).
2. Try 2-3 prompts you'd expect to trigger it, and 1-2 adjacent prompts that should trigger a *different* skill (or none) — confirm no false-positive triggering.
3. Follow the skill's own instructions end-to-end at least once as if you were the agent, and check whether the output matches what you intended.

## Regenerating the index

If you add, remove, or rename a skill, regenerate `SKILLS.md`:
```bash
node scripts/generate-index.mjs
```
Commit the updated `SKILLS.md` alongside your skill change — it's generated, not hand-maintained, so don't edit it directly.

## PR checklist

- [ ] `name` in frontmatter matches the folder name
- [ ] `description` is trigger-only (see rules above), not a workflow summary
- [ ] No duplicate/overlapping skill already covers this — checked `SKILLS.md`
- [ ] `SKILL.md` under ~500 lines (or split into `references/`)
- [ ] Ran `node scripts/generate-index.mjs` and committed the resulting `SKILLS.md`
- [ ] Manually tested triggering per the section above

## Reporting a problem with an existing skill

Open an issue describing: which skill, what prompt you gave the agent, what happened vs. what you expected. If it's a triggering problem (skill didn't fire when it should have, or fired when it shouldn't), include the exact prompt text — that's the fastest way to diagnose a `description` fix.
