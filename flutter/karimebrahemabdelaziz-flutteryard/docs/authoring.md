# Authoring a skill or agent

The kit will grow. This is the standard every addition follows, so skill #16 reads like skill #1.

---

## The bar

> **If a skill can't name its verifier, it doesn't ship.**

Before writing a line, fill in this row. If the third column is empty, you're writing a blog post.

| Skill | Produces | Machine verifier |
|---|---|---|
| `your-skill` | what lands on disk | the command that proves it, and its pass criteria |

Anything you can't attach to a lint rule, a test, or a measured number is decorative. It will be
ignored under deadline pressure, which is exactly when it mattered.

---

## Skill template

```
skills/<name>/
├── SKILL.md            ≤ ~150 lines, behavioural
├── references/         version-sensitive API detail, loaded on demand
├── scripts/            real verifiers (must run, must have an exit code)
└── templates/          files the skill writes
```

````markdown
---
name: <exact directory name>
description: <what it does>. Use when <trigger phrases the user would actually type>.
allowed-tools: Bash, Read, Grep, Glob, Edit, Write
---

# <name> — <the one-line thesis>

<Two or three sentences: the failure mode this skill exists to prevent.
Not "what it does" — what goes wrong without it.>

## When this applies

- <concrete trigger>
- <concrete trigger>

**Not** <the adjacent case it should decline>, which belongs to `<other-skill>`.

## Read the profile

<Which fields, and what changes based on them.>

## Process

1. <numbered, ending in the verifier>

## Verification gate

```bash
<the actual command>
```

**Pass:** <criteria>. Report as: <the exact shape>

## Anti-patterns

- <the plausible wrong thing an agent will do here>
````

### Rules

**`description` is the routing table.** It's the only part loaded before the skill is invoked, so it
must carry the words a user would actually type. `"Use when the app feels slow, a list scrolls
poorly, an animation stutters"` routes. `"Performance skill"` does not.

**Name the boundary.** Every skill says what it *doesn't* own and who does. Overlapping skills that
both half-claim a task are worse than one skill with a clear edge.

**≤ ~150 lines.** Over that, the behavioural content is buried in reference material — move it to
`references/`. Progressive disclosure is what keeps the kit cheap to load.

**Version-sensitive detail goes in `references/`, with its version stated.** Widgetbook v4 is beta;
the reference says so and tells the agent to read the repo's own stories as ground truth. When the
API moves, one file rots, not the skill.

**Write the anti-patterns.** They're the highest-value section. An agent that knows the *plausible
wrong thing* — regenerating goldens to get green, verifying motion in debug mode — avoids it. A
generic "follow best practices" doesn't.

**Show the report shape.** A literal example of the output block. Consistency across skills is what
makes results scannable.

---

## Agent template

Agents are thin. They own **identity, standard, boundaries** — not process. Process lives in skills.

```markdown
---
name: flutter-<role>
description: <what it builds/does>. Use for <the request shapes it handles>.
tools: Bash, Read, Grep, Glob, Edit, Write
---

# <Role>

<One line: what this agent is accountable for.>

## Load first

<Profile fields, design-system, and the skills it works through.>

## Your standard

- <non-negotiables, stated as rules not aspirations>

## You are not done until

<The gates, verbatim, with the commands.>

## Boundaries

- **You cannot review your own work.**   ← every build agent
- <what it hands off, and to whom>
- <what it must ask before doing>
```

### Rules

**Restrict `tools` deliberately.** `flutter-reviewer` has no `Edit` or `Write` — not as a convention,
as a capability. It cannot edit while reviewing because it has no way to.

**Every build agent states it cannot self-review.** An agent that writes code and then writes its own
approval has defeated the purpose of having a reviewer.

**Point to skills, don't restate them.** If an agent explains *how* to write a golden test, that
guidance will drift from `golden-tests/SKILL.md`. Link, don't copy.

---

## Documenting it

Three places, each with a different job. Update all three or the kit gets inconsistent.

| Where | What goes there |
|---|---|
| `SKILL.md` / agent file | Behaviour. Read by the model at invocation time |
| [`docs/examples.md`](examples.md) | One worked example — the invocation and the report it produces |
| [`README.md`](../README.md) | One row in the skill table |

Add a diagram to [`docs/how-it-works.md`](how-it-works.md) only if the skill introduces a new *flow* —
a new external surface, a new loop, a new handoff. Most skills don't.

### The example format

Every entry in `docs/examples.md` is the same three beats:

````markdown
### `skill-name`

<One line: what it does.>

> **You say:** `<what a user actually types>`

<One or two sentences on what happens — the non-obvious step.>

```
<the report, showing real gate lines>
```

<One line on why this example is instructive.>
````

**Use the shared domain.** All examples run against *Souq*, the Arabic-first shopping app, so they
connect into one coherent picture instead of 22 unrelated snippets.

**Show a failure or a caveat in most examples.** The `⚠` line, the deferred test, the unresolved
drift. A page of uniformly green output teaches the wrong lesson about what these tools are for.

---

## Testing what you wrote

Skills and agents are prompts, but scripts and hooks are code — hold them to the kit's own standard.

```bash
# Any script in scripts/ must run and exit correctly on a fixture
dart run skills/<name>/scripts/<script>.dart <fixture>   # exit 0 clean, 1 on violations

# Any hook must handle a real payload and degrade silently
echo '{"tool_name":"Edit","tool_input":{"file_path":"/tmp/x.dart"}}' | ./hooks/<hook>.sh
```

Build a fixture with **known** violations and confirm the script finds all of them and nothing else.
A verifier with false positives gets disabled within a week, which is worse than no verifier.

Validate the metadata before publishing:

```bash
for d in skills/*/; do
  n=$(basename "$d")
  [ "$(awk '/^name:/{print $2; exit}' "$d/SKILL.md")" = "$n" ] || echo "FAIL $n"
done
```

---

## Adding a gate

New gates are rare and expensive — every skill that could use one has to be updated. Before adding:

1. Can an existing gate cover it? Gate 1 already spans stories, goldens, and accessibility.
2. Is it *mechanical*? A gate a human has to interpret is a review step, not a gate.
3. Does it degrade honestly? Every gate must be reportable as **SKIPPED with a reason** when its
   tooling is unavailable.

Then update [`shared/verification-gates.md`](../shared/verification-gates.md), the gate matrix in
`docs/how-it-works.md`, and every skill it applies to.
