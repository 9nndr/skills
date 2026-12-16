# Skills

This repository holds the agent skills Harshit Khemani uses, one folder per skill under `skills/`. Each folder is a whole skill: its instructions, references, scripts and licence stay together so the installed folder works on its own.

## Layout

```text
skills/khe-<name>/
  SKILL.md        what the agent reads: scope, rules, steps
  README.md       the page for people: what it does, when, a before and after
  references/     files the agent opens one at a time
  examples/       gold examples: the bar, and the place to start from
  teaching/       bad and good pairs, one fault each; the gate's tests
  scripts/        the gate, and any tool the skill ships
  commands/       a brain only: its one Claude Code command (`commands/varun-mayya.md` is `/khe-brain:varun-mayya`)
  LICENSE
CONTRIBUTING.md   how to write a skill, and how to tell whether something should be one
skills/<name>     no khe- prefix: someone else's skill, linked as a git submodule. Never edit it.
skills.sh.json    groups the repo page on skills.sh
CHANGELOG.md      what changed that a user can see, newest first
.claude-plugin/   marketplace.json: the Claude Code plugins this repo offers
plugin.json       the Agent Plugins manifest (agent-plugins.org): the repo as one plugin of every khe skill
llms.txt          the index for agents: every khe skill, its description and a link to its SKILL.md; written by scripts/marketplace.mjs
agents/           the kheAgents, Claude Code subagents the kheskills plugin ships
orchestration/    CLAUDE.md, the policy that uses the kheAgents, for people to paste into their own
cheatsheets/      one Problem | Solution table per skill
scripts/          check.mjs, the checks CI runs; marketplace.mjs, which writes every install manifest; pr-check.mjs, which reads a PR body
PYRAMID.md        every correction placed with khe-poteto-pyramid: the mistake, where it lives now, the check and its proof
.github/PULL_REQUEST_TEMPLATE.md   the four sections every PR body fills
```

## Before adding a skill

Most requests for a new skill are not one. Walk this in order and stop at the first yes. [CONTRIBUTING.md](CONTRIBUTING.md) has the full guide; read it before writing any skill.

| Ask | If yes |
|---|---|
| Is it a fact about one project (a path, a command, a convention)? | That project's `AGENTS.md`. Stop. |
| Is it a set of values for one product? | A `.design` file or DESIGN.md. Stop. |
| Is it a preference or a one-time mistake inside a job a skill already does? | One line in that skill's `references/pov.md` or `references/gotchas.md`. Stop. |
| Is it a new area of an existing skill's job? | A reference file in that skill, linked from its `SKILL.md`. Stop. |
| Does someone else publish a good skill for the job? | Link it and route to it from `khe-auto`. Stop. |
| Was it needed once? | A prompt. Stop. |
| Does the job recur, does the agent get it wrong without help, and can the right process be stated with its reasons? | A new skill. |

If the answer is a new skill, build it in this order, and tell the user which row decided it:

1. Collect the raw material: the user's notes and corrections, work they admire, the faults seen so far.
2. Write the one idea and the five named failures. If they will not come, the skill is not ready: say so.
3. Make three to six gold examples, then the bad and good pairs, then the gate whose `--self-test` proves both.
4. Write `SKILL.md` last, as the table of contents over the references. Write the description after the body, when the triggers are known.
5. Decide who starts it: a skill that begins a long or surprising job gets `disable-model-invocation: true`.
6. Run it on real work beside a run without it. When a result is wrong, change the skill, never the one result.
7. Wire it in (see The router) and run the checks.

A skill built from one person's published work (a "brain" skill, `khe-brain-<name>`) cites every claim to its public source, writes every sentence fresh, keeps a list of what the person has not covered, and never uses material from behind a paywall or a login. Its silent list is written last, after the theme files are final, as CONTRIBUTING.md says.

## Where people install from

Three install paths read this repo, each through its own manifest. `scripts/marketplace.mjs` writes all of them, and `llms.txt`, from the folders, so after adding, renaming or removing a skill, an agent or a command, run `node scripts/marketplace.mjs` and commit what it changed. `scripts/check.mjs` fails while any of them is out of date or breaks its spec.

| Path | Reads | What it gets |
|---|---|---|
| skills.sh, `npx skills add HKTITAN/skills` | `skills/<name>/SKILL.md`, and `skills.sh.json` for the repo page's groups | the 22 khe skills; the linked ones are empty submodule folders and are skipped |
| Claude Code, `/plugin marketplace add HKTITAN/skills --sparse ...` | `.claude-plugin/marketplace.json` | `kheskills` (rooted at `./`), `khe-brain` (rooted at `./skills`) and one plugin per author |
| Agent Plugins (agent-plugins.org 1.0.0) | `plugin.json` at the root, then `skills/<name>/SKILL.md` | every khe skill, brains included, as one plugin; that spec has no agents or commands yet |

`skills.sh.json` is written by hand: every khe skill sits in exactly one group, and the Brains group names every `/khe-brain:` command.

**Versions.** The `kheskills` and `khe-brain` entries carry a `version`, the only field in them written by hand. Claude Code keeps an installed copy until that string changes, so when a change touches what a plugin serves (its skill folders and `agents/` for `kheskills`, a brain's folder for `khe-brain`), bump its version in `marketplace.json` and name the new version on a `CHANGELOG.md` line with the plugin's name. `scripts/check.mjs` compares against `origin/main` and fails when the files moved and the version did not. `plugin.json` has no version. Agent Plugins makes it optional and says clients use it for update checks; one version over all 22 skills would be a third hand-kept number that nothing here could check, so it is left out until a client of that standard needs it (then `scripts/marketplace.mjs` writes it).

## The kheskills plugin

`.claude-plugin/marketplace.json` also offers `kheskills`: every `khe-` skill except the brains, listed one folder at a time in its `skills` array, so Claude Code shows each as `/kheskills:<name>`. The list is generated from `skills/`. The brains stay out of it so nobody who installs both plugins sees them twice.

## Other people's skills in the marketplace

`scripts/marketplace.mjs` writes one plugin per author into `.claude-plugin/marketplace.json` (`emil-kowalski`, `benji-taylor`, `vercel`, `vercel-ui-sdk`, `vercel-eve`, `pstack`, `matt-pocock`), each with a `github` source pointing at the author's repo and `strict: false` with the skill folders the README's From others links name. pstack is served whole through a `git-subdir` source at `harness/pstack/claude-code`, Cursor's Claude Code build. A repo that ships its own `plugin.json` (`emilkowalski/skills` since 2026-12-03, `mattpocock/skills`) is served whole too, with `whole: true` in the script's `REPOS` and no `skills` list: Claude Code refuses to load a plugin whose own manifest and marketplace entry both list components, and the script stops when `REPOS` disagrees with the author's repo. After linking a skill and adding its README link, run `node scripts/marketplace.mjs`; `scripts/check.mjs` fails while the file is out of date.

## kheAgents

`agents/<name>.md` are Claude Code subagents the `kheskills` plugin ships (listed in its `agents` array, shown as `kheskills:<name>`). Each owns one role in orchestrated work and points at the skills for the craft; none restates a skill's rules. Frontmatter: `name` (matching the file), `description`, `model: inherit` (never a model name: whoever starts the agent picks the tier), and `tools` where the role needs them. `scripts/check.mjs` fails when an agent's name does not match its file, when it sets any other model, or when a model name appears in the agents, the commands, the policy, the router or the top-level docs. `orchestration/CLAUDE.md` is the policy that uses them, for people to paste into their own CLAUDE.md.

## The khe-brain plugin

Claude Code shows a plugin's commands as `/plugin:command`. `.claude-plugin/marketplace.json` offers one plugin, `khe-brain`, rooted at `skills/`, and each brain's `skills/khe-brain-<x>/commands/<full-name>.md` is its `/khe-brain:<full-name>` command, named for a person in full (`varun-mayya`, never `varun`) and for an institution by its usual short name (`isb`, `yc`). Each command holds no knowledge of its own: it tells the agent to read its skill's `SKILL.md` (`${CLAUDE_PLUGIN_ROOT}/khe-brain-varun/SKILL.md`) from the plugin's folder and work as that skill, so the skill folder stays the one source.

- The skill folder keeps its own name (`khe-brain-varun`) for `npx skills add`, so installs and links do not break. The command carries the full name.
- The layout keeps the two plugins apart, because Claude Code loads a plugin root's `commands/` and `agents/` whatever its entry lists (an empty list falls back to the default folder). `kheskills` is rooted at `./`, so there is no `commands/` at the repo root. `khe-brain` is rooted at `./skills`, which has no `agents/`, `commands/` or `skills/` of its own, so it loads the brain commands and nothing else. It lists each brain's `commands/` folder, since `claude plugin details` (2.1.325) loads nothing from file entries in `commands`, so that folder holds the command and nothing else. It lists no skills: with the brain folders listed, each brain would show twice.
- A new brain adds `skills/khe-brain-<x>/commands/<full-name>.md` and its name in the Brains group of `skills.sh.json`; `node scripts/marketplace.mjs` adds it to the plugin's `commands` list and description. `scripts/check.mjs` fails when a brain has no command or more than one, when a command reads another folder's skill, and when a root `commands/` folder exists. It also runs `scripts/silent-check.mjs`, which fails when a silent row's watch word, or its topic as a phrase, appears in a cited claim of the same brain; the older brains' watch-word hits are listed in that script with a reason each, and a new brain has none. It also runs `scripts/uncited-check.mjs`, which fails a reference-file paragraph, numbered idea, intro or reporting line that speaks for the person and cites nothing; it is enforced outright for `khe-brain-gary`, `khe-brain-isb` and `khe-brain-yc`, five older brains are held at a ceiling on their hit count, and a new brain has none.
- Check a change with `claude plugin validate . --strict` (CI runs it too).

## Rules for every skill

- **The name starts with `khe-`**, is lowercase letters, digits and single hyphens, and matches its folder. This is the Agent Skills spec; `npx skills add` depends on it.
- **A skill here is original.** If someone else already publishes a good skill for the job, it does not get a `khe-` copy. It gets a row under "From others" in the README, a row in `khe-auto`, and nothing else.
- **One skill, one domain job.** The scope line says what the skill does and which skill owns each neighbouring job.
- **The description carries the triggers.** What the skill does, then `Use when` with the words a person would type, then which skill to use instead. 1,024 characters at most.
- **Encode process, not output.** A decision procedure the agent walks the same way every run, with numbers and "always" or "never". No "reasonably", "tasteful" or "where appropriate".
- **Every rule carries its reason.** A bare rule is applied blindly; a rule with its why generalizes.
- **Every line earns its place.** If the agent would do the same without the line, delete it.
- **References stay local.** A skill links only files inside its own folder. To point at another skill, name it; never link into its folder.
- **`references/gotchas.md` and `references/pov.md` belong to the person who installs the skill.** Append to gotchas; never rewrite it.

## Voice

A skill here owns a job from the first line to a finished result, and says so in its opening sentence ("You own the film from the brief to a reviewed render"). It gives numbers instead of adjectives, makes the call instead of listing options, and ends by saying what it could not verify. If a skill reads like a list of things it knows, rewrite it as the job it finishes.

## The shape of a SKILL.md

Sections, in this order. Leave one out only when the skill has nothing to put in it.

1. The scope paragraph: "A review skill. It does ONE thing: … It does not … (that's `khe-x`)."
2. `## Initial response`: the one line the skill replies with when invoked with no request.
3. `## Operating posture`: the role, then two failure modes, the worse one first.
4. `## Hard rules`: four to seven, numbered, each a bold imperative with its reason.
5. `## Steps`: a decision procedure that ends in a stop condition.
6. `## Find the reference`: a table from the job or symptom, in the user's words, to the file.
7. `## Never ship`: a `Never | Instead` table of concrete values. The self-check before finishing.
8. `## Output` and `## Tone`.
9. `## Yours to edit` and `## Pairs with`, each pairing with the reason for the hand-off.

## Other people's skills

Skills by Emil Kowalski and Benji Taylor are used next to these and are never copied in.

- Each of their skills has its own entry in `skills/` (`skills/animate`, `skills/stageshow`), a git submodule of the author's repo, so GitHub shows it beside the khe skills and links it to the original at a pinned commit. A submodule can only point at a whole repo, so the link opens the repo, not the skill's subfolder; the README links the exact file.
- The pins sync themselves. GitHub sends this repo no event when someone else's repo changes, so `.github/workflows/sync-linked-skills.yml` asks every 15 minutes and does nothing unless a pin has moved. When one has, it runs `scripts/check.mjs` and commits the new pins to `main`. For that push to work, `main` has no required status check; force-pushes and deletion stay blocked. A new skill in their repo is not picked up by the sync: it needs its own entry, added by hand.
- To add one: add its block to `.gitmodules` with `update = none`, then `git update-index --add --cacheinfo 160000,<commit>,skills/<name>`. To move the pin, run the same command with the new commit. The folders stay empty locally on purpose.
- The README links each of their skills to its original `SKILL.md`.
- Rony Kati's `draw-icons` (in `ronykax/skills`, at `skills/draw-icons`) is pinned the same way since 2026-11-29, routed from the Design table of `khe-auto` and handed to from `khe-svg`'s Pairs with. Only that skill is linked from that repo.
- Pasquale Vitiello's `plotter` (in `pasqualevitiello/plotter`, at `skills/plotter`) is pinned the same way since 2026-11-18, routed from the Design table of `khe-auto` and handed to from `khe-diagram`'s Pairs with.
- `khe-auto` covers every skill in `skills/`, linked ones included, and says whose each one is. A name without `khe-` in any skill here is someone else's skill.
- The skills CLI (1.9) runs `git submodule update --init` on every remote install and looks three folders deep under `skills/`, so a checked-out link would install the author's skills as this repo's. Every block in `.gitmodules` carries `update = none`, which makes git skip it, so `npx skills add HKTITAN/skills` installs only the `khe-` skills. `scripts/check.mjs` fails on a block without it.
- Vercel's `ui-sdk` (in `vercel-labs/ui`, at `packages/core/skills/ui-sdk`) is pinned in `skills/ui-sdk` like the other linked skills, since 2026-11-13. Thirteen more of Vercel's skills are pinned beside it since the same day: nine from `vercel-labs/agent-skills`, under their skill names (`vercel-react-best-practices` for the folder `react-best-practices`), and the four contributor skills in `vercel-labs/ui`'s `.agents/skills` folder. Its repo is a library monorepo, so the pin follows the whole library and the sync commits to `main` whenever the library moves; the copy that matches a project ships inside `@ui-sdk/core`. It has its README row, its `khe-auto` row and its install line. `khe-ui` holds only what this collection adds on top: the `ui-sdk` lane, which says where each value is written on a UI SDK screen and never restates the library.

- Vercel's `eve` (in `vercel/eve`, at `skills/eve`) is pinned the same way since 2026-12-03, routed from the Engineering table of `khe-auto` and served as the `vercel-eve` plugin, the third Vercel repo beside `vercel` and `vercel-ui-sdk`. `khe-eve` holds the procedure, the gate and the verification for eve agents; the linked `eve` points at the API docs bundled with the package. Only that skill is linked from the repo.
- Lauren Tan's pstack skills (21, from `cursor/plugins`, at `pstack/skills/<name>`) and Matt Pocock's skills (13, from `mattpocock/skills`) are pinned the same way since 2026-11-17, routed from the Engineering table of `khe-auto`. pstack is a Cursor plugin; the README links and install lines use the Claude Code build Cursor generates at `harness/pstack/claude-code` (installed with `/plugin install pstack@cursor-plugins`, called as `/pstack:<name>`), never the Cursor originals under `pstack/skills`. Only the ones that help a job here are linked: pstack's 24 principle skills, catch-up, bot-UI and setup skills are left to her plugin. Two of Matt's take a `pocock-` prefix (`pocock-code-review`, `pocock-tdd`) because the short names were taken; the README links each to its original path.

## The router

`khe-auto` is the entry point. It finds the domain, then the one or two skills that own a request, and runs them in order. It must name every skill in this repo, so when a skill is added, renamed or removed:

1. Update `skills/khe-auto/SKILL.md`: the skill's row in its domain table, any pair in Overlaps it can be confused with, any chain in Stacking it belongs to.
2. Update `skills.sh.json` and the table in `README.md`.
3. Run `node scripts/check.mjs`. It fails when the three disagree.

## Playbooks

`skills/khe-auto/playbooks/` holds one file per whole job (a launch film, a new screen, launch week). Each opens with what the agent owns, lists the steps with the skill and the exit check for each, and ends with the required reply. Add a playbook when the same three skills keep running in the same order.

`khe-ui` keeps its knowledge in lane files under `references/`, one per area. Its `SKILL.md` is the table of contents; a lane is loaded only when the job needs it.

## Adding a domain

The skills are not limited to design. A new domain is: its skills under `skills/`, one row in the Domains table of `khe-auto`, one table there listing its skills, and one group in `skills.sh.json`.

## Cheatsheets

`cheatsheets/<name>.md` is one `Problem | Solution` table per skill: the problem in the words a person would say, the fix as one value in backticks. Every value must appear in that skill's references. When a skill's value changes, change its sheet in the same commit. A row whose value the skill has not settled is left out.

## The README showcase

`.github/assets/kheskills.gif` and `kheskills-dark.gif` are one loop built with Benji Taylor's Stageshow, on a light and a dark ground; the README picks by colour scheme. `kheskills.png` is the resting frame. The source is in `.github/showcase/`.

To rebuild: copy `index.tsx` and `readme.css` into `examples/khe-readme/` of an installed Stageshow and run its preview. Record with `node capture-loop.mjs "<preview>/?capture=khe-readme&record=1" frames` (add `&ground=dark` for the dark one). `?record` installs Stageshow's virtual clock, so every frame is one exact step and nothing drops. Encode with ffmpeg at 20 fps.

The scene rests in its finished state. Its first beat presses Review, which clears every tile; the rest of the script puts it all back. So the first frame, the last frame and the still are the same picture, and the reset has a visible cause.

## Skill figures

Every skill README has a `How it runs` figure in `skills/<name>/assets/`, drawn in the khe design system. `.github/showcase/khe-figure.mjs` holds the skin and the node, edge and label helpers; `figures.mjs` builds the repo map, the pyramid and khe-package's flow, and `readme-design.mjs`, `readme-craft.mjs`, `readme-brains.mjs` and `readme-auto.mjs` build the rest. Change a figure in its script, run it with node from the repo root, and check the SVG with khe-diagram's gate (`diagram-check.mjs <file> --gate`). Yellow marks one or two names per figure, never more.

## Pull requests

Every PR body follows `.github/PULL_REQUEST_TEMPLATE.md`: Why here, What changed, Checks, Not verified. That holds also when you open it with `gh pr create` or the API: pass the filled body, because those skip the template. Paste the last line of each check and the reviewer's verdict with the commit it named. Say what was not verified; "Nothing" is an answer, an empty section is not. CI's `PR body` job runs `scripts/pr-check.mjs` and fails on a missing or empty section. The fuller guide is "Opening a pull request" in [CONTRIBUTING.md](CONTRIBUTING.md). Issues come in through two forms in `.github/ISSUE_TEMPLATE/` (a skill got it wrong; a new skill or a link), and security reports go through [SECURITY.md](SECURITY.md).

## Checks

```bash
node scripts/check.mjs
node scripts/pr-check.mjs --self-test
node skills/khe-auto/scripts/gate-all.mjs
npx -y markdownlint-cli@0.41.0 '**/*.md' --config .github/markdownlint.jsonc
npx -y skills add ./ --list
claude plugin validate . --strict
```

Run all six before a commit; CI runs the same. When the change is one a user can see (a skill added, renamed or removed, a command, a rule in a gate), add a line to `CHANGELOG.md` under today's date in the same commit. Use a branch for changes; keep unrelated skills in separate commits. Never commit credentials, generated recordings or machine-specific paths.
