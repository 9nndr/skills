<img src="assets/icon.svg" width="64" height="64" alt="">

# anti-slop

Skills that teach coding agents to write code a person would want to maintain.

AI slop is code that runs and still makes the codebase worse: a wrapper nobody needed, an interface with one implementation, `any` where a type belonged, a `catch` that turns every failure into `null`, a comment that repeats the line below it, a test that cannot fail. Each piece looks careful. Together they bury the ten lines that matter.

anti-slop is a set of plain Markdown skills that replace that default. There is a language-neutral core and one skill per language, each listing the idioms to use and the specific patterns to stop writing.

## What it changes

Asked for a function that fetches a user, an agent often writes this:

```ts
// Interface for user service
export interface IUserService {
  getUser(id: string): Promise<any>;
}

export class UserServiceImpl implements IUserService {
  /**
   * Gets a user by id.
   * @param id - The id
   * @returns The user
   */
  async getUser(id: string): Promise<any> {
    try {
      const res = await fetch(`http://localhost:3000/users/${id}`);
      const data = await res.json();
      return data?.user ?? null;
    } catch (error) {
      console.error("Error fetching user:", error);
      return null;
    }
  }
}
```

With the skills loaded, it writes this:

```ts
export async function fetchUser(userId: string, apiBaseUrl: URL): Promise<User> {
  const response = await fetch(new URL(`users/${userId}`, apiBaseUrl));
  if (!response.ok) {
    throw new Error(`Fetching user ${userId} failed with HTTP ${response.status}`);
  }
  return userSchema.parse(await response.json());
}
```

Twenty lines became seven. The second version has a real return type, no hardcoded host, and no way to mistake a network failure for a missing user.

## Skills

| Skill | Use it when |
|---|---|
| [using-anti-slop](skills/using-anti-slop/SKILL.md) | Entry point. Loaded at session start, it routes to the skills below. |
| [writing-clean-code](skills/writing-clean-code/SKILL.md) | Writing or editing code in any language. |
| [reviewing-for-slop](skills/reviewing-for-slop/SKILL.md) | Reviewing a diff, branch, or pull request. |
| [removing-slop](skills/removing-slop/SKILL.md) | Cleaning up existing code without changing behaviour. |
| [clean-typescript](skills/clean-typescript/SKILL.md) | TypeScript |
| [clean-nodejs](skills/clean-nodejs/SKILL.md) | JavaScript or TypeScript on Node.js |
| [clean-java](skills/clean-java/SKILL.md) | Java |
| [clean-go](skills/clean-go/SKILL.md) | Go |
| [clean-python](skills/clean-python/SKILL.md) | Python |
| [clean-rust](skills/clean-rust/SKILL.md) | Rust |
| [clean-kotlin](skills/clean-kotlin/SKILL.md) | Kotlin |
| [clean-csharp](skills/clean-csharp/SKILL.md) | C# and .NET |

## Install

### Claude Code

```
/plugin marketplace add hikariming/anti-slop
/plugin install anti-slop@anti-slop
```

A session-start hook loads the entry skill, and the agent pulls in the core and language skills as it works. You can also ask for one by name: "review this branch with reviewing-for-slop".

### Other agents

The skills are Markdown files with no tooling behind them. Clone the repository and either copy the `skills/` directories into the place your agent reads skills from, or point your project's instruction file at the ones you want:

```markdown
Before writing code, read and follow:
- /path/to/anti-slop/skills/writing-clean-code/SKILL.md
- /path/to/anti-slop/skills/clean-go/SKILL.md
```

Inside the skills, references such as `anti-slop:clean-go` mean the file `skills/clean-go/SKILL.md`.

## The rules in brief

1. **Match the codebase.** The repository's conventions outrank every rule here.
2. **Write less.** No helper without two call sites, no interface without two implementations, no option for a future nobody described.
3. **Name things in full.** `request_timeout_seconds`, not `timeout`. Never `data`, `info`, `manager`, or `helper` when a real name is known.
4. **Keep the types on.** No `any`, `Object`, `interface{}`, unchecked cast, or suppression comment to get past the checker.
5. **Handle errors honestly.** Every `try` and every null check must answer "what breaks if I delete this?" Never turn a failure into a made-up success.
6. **Comment the why.** One line, only when the code cannot say it. No narration, no banners, no notes about the change.
7. **Test what can break.** Every test must answer "which future change turns this red?"
8. **Keep the diff small.** Only what the task needs.

## Scope

These skills are about readability and honesty of code. They do not cover architecture, performance, or security, and they are no substitute for a formatter, a linter, or a type checker. Where a rule can be enforced by a tool, configure the tool.

## Contributing

A new language skill lives in `skills/clean-<language>/SKILL.md` and follows the shape of the existing ones:

- Frontmatter with `name` and a `description` that starts with "Use when" and names the slop patterns it covers.
- A first line that defers to `writing-clean-code` and to the repository's own tooling.
- Rules as short imperative bullets, grouped by topic. Each rule names the pattern to stop and what to write instead.
- Only what is specific to the language. Anything true in every language belongs in the core skill.
- One slop and clean example pair, with a sentence on what changed.
- Idiom wins over the core where they differ. Go keeps `ctx` and `err`. C# keeps the `I` prefix.

Add the skill to the table in `skills/using-anti-slop/SKILL.md` and to this README. Prose paragraphs are one line each, with no hard wrapping.

## Credits

The core rules are adapted from the [sglang-omni coding style guide](https://github.com/sgl-project/sglang-omni/blob/main/.claude/skills/code-review/coding-style.md), generalised from one Python project to many languages. The plugin layout follows [obra/superpowers](https://github.com/obra/superpowers).

## License

MIT. See [LICENSE](LICENSE).
