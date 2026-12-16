# The setup prompt

Paste everything below the line into your coding agent from the root of a fresh Phoenix app. Files and shell setup are portable; instruction discovery, skill invocation, hooks, previews, and worktree copying must be verified in each harness you use.

It is written to be run on a **new `mix phx.new` project**. On an app that already has history, read it first and drop the steps you've already done — particularly step 3, which rewrites `AGENTS.md`.

Expect dependency installation and compilation to take most of the setup time. It ends by running `mix precommit`; report any unavailable checks or unresolved findings honestly.

---

Set up this Phoenix application so that AI coding agents work well in it. Do all six steps below, in order. After each step, run the verification for that step and report the actual output — do not report a step complete without running its check. If a step fails, fix it before moving on.

Throughout, substitute this project's real names: `my_app` → the OTP app name, `MyApp` → the app module, `MyAppWeb` → the web module.

Preserve existing changes, configuration, and credentials. Do not update Git history at session start, suppress security findings merely to pass the gate, invent product decisions, or print secret values. If required harnesses or services are unavailable, finish independent work and report the dependent checks as unverified. This setup does not add agent secret-access controls.

## Step 1 — Pin the toolchain

Choose a supported stable Elixir/OTP pair compatible with the app's Phoenix version, dependencies, and deployment target. Check official compatibility and current security patches before selecting exact identifiers available through asdf or mise. Installed versions are not necessarily current; don't automatically select the newest OTP major or a prerelease. Keep an existing compatible pin unless an upgrade is justified.

1. Write `.tool-versions` at the repo root:
   ```
   erlang <otp-version>
   elixir <elixir-version>-otp-<otp-major>
   ```
2. Raise `elixir:` in `mix.exs` to match the pinned minor, e.g. `"~> 1.20"`.
3. If the OTP major version changed, `rm -rf _build`, then `mix deps.get` and `mix compile`.

**Verify:** `elixir --version` reports the pinned versions, and `mix compile` succeeds with no warnings.

## Step 2 — Make `mix precommit` a real gate

1. Add to `deps`:
   ```elixir
   {:credo, "~> 1.7", only: [:dev, :test], runtime: false},
   {:sobelow, "~> 0.14", only: [:dev, :test], runtime: false}
   ```
   then `mix deps.get`.

2. Replace the `precommit` alias with:
   ```elixir
   precommit: [
     "compile --warnings-as-errors",
     "skills.check",
     "deps.unlock --unused",
     "format --check-formatted",
     "gettext.extract --check-up-to-date",
     "credo --strict",
     "sobelow",
     "test"
   ]
   ```
   (`skills.check` is created in step 4. Add it now; verify other tasks individually until then.) Preserve `cli/0` with `preferred_envs: [precommit: :test]` or the equivalent supported by this project's Mix version. Use `mix format` explicitly to fix formatting before the final gate. CI should run the same gate; review any `mix.lock` changes from `deps.unlock --unused`.

3. `mix credo.gen.config`, then set `{Credo.Check.Design.AliasUsage, false}` in the generated `.credo.exs`.

4. Write `.sobelow-conf`, pointing `router:` at this app's real router path:
   ```elixir
   [
     verbose: false,
     private: false,
     skip: false,
     router: "lib/my_app_web/router.ex",
     exit: "Low",
     format: "txt",
     ignore: []
   ]
   ```

5. Fix findings actually reported for this scaffold and dependency set:
   - `default.pot` missing → run `mix gettext.extract --merge` once and include the generated files in the proposed changes.
   - Credo flags `Phoenix.LiveView.JS` alias order → reorder the aliases.
   - Sobelow flags missing CSP → implement an app-appropriate policy with `put_secure_browser_headers` in the browser pipeline. Verify response headers and browser behavior, including LiveView connections, assets, and necessary inline content. Use nonces if the chosen policy needs them. Suppress only if the user/project already explicitly chose to defer CSP; document that decision, its reason, and a real tracking issue or dated review point beside the narrow ignore. Otherwise leave an unresolved finding visible and report it.

**Verify:** run `MIX_ENV=test mix compile --warnings-as-errors`, `MIX_ENV=test mix deps.unlock --unused`, `mix format --check-formatted`, `MIX_ENV=test mix gettext.extract --check-up-to-date`, `MIX_ENV=test mix credo --strict`, and `MIX_ENV=test mix sobelow` individually. Run `mix format` to repair formatting as needed. Do not claim the unfinished `precommit` alias reaches checks after the missing `skills.check`. Database-backed tests run after step 5 configures and bootstraps isolated databases.

## Step 3 — Split `AGENTS.md` into skills

Review the actual generated `AGENTS.md`; its contents vary by Phoenix release. Keep shared essentials visible and move detailed task-specific guidance into skills.

Keep commands, architectural constraints, recurring pitfalls, and working agreements in `AGENTS.md`, even when discoverable from code. Move detailed procedures and references into focused skills. Remove stale or redundant prose only after checking that useful rules survive in the shared file or a skill.

Create these five files, moving the matching content out of `AGENTS.md`:

| File | Content to move |
|---|---|
| `.claude/skills/elixir-gotchas/SKILL.md` | Elixir language traps, Mix guidelines, test mechanics |
| `.claude/skills/phoenix-foundations/SKILL.md` | Ecto, HEEx syntax, form handling, router scoping |
| `.claude/skills/phoenix-liveview/SKILL.md` | streams, JS interop and colocated hooks, `push_event`, LiveView tests |
| `.claude/skills/ui-and-assets/SKILL.md` | layout and component conventions, Tailwind v4, bundling, design |
| `.claude/skills/liveview-interactions/SKILL.md` | when a `phx-click` belongs on the client vs. the server (write this one; it isn't in the generated file) |

Each file starts with frontmatter:

```markdown
---
name: <directory name>
description: <what it covers, when to use it, useful symbols, and when to prefer a sibling skill>
---
```

Use `name` and `description` as the cross-harness baseline, with valid YAML. Codex chooses skills using descriptions; current Claude Code also supports `when_to_use` and `paths`, but do not depend on those extensions for portable routing. Concrete symbols can help; automatic invocation is not guaranteed. Keep each description focused on scope and exclusions.

Preserve useful generated rules and compare the original with the result. Explain any removed stale or redundant guidance. For `liveview-interactions`, ground the client/server advice in current Phoenix documentation and the app's behavior; do not invent product policies.

Then rewrite `AGENTS.md` to include these shared essentials and any other broadly useful project constraints:

- one-line description of the app
- a note that Claude skills live in `.claude/skills/`, Codex sees the same tree through `.agents/skills/`, and skills may be invoked explicitly or selected automatically
- **Product scope** — what this app is, and anything deliberately out of scope
- **Stack** — versions, database, CSS, HTTP client, app and web module names
- **Commands** — `mix setup`, `mix phx.server`, `mix test`, `mix precommit`
- **Verification** — write tests for new behavior, run `mix precommit`, exercise UI changes in a browser
- **Local development** — explicit bootstrapping, separate development/test databases per worktree, `PORT` override, and the runtime environment-variable workflow
- **Commit messages** — what changed and why; subject in imperative mood, 72 chars; body explains the why
- **AI attribution** — end agent-written commit bodies with a `Co-Authored-By:` trailer naming the model
- **Skills** — a flat list, one line each

Around 60–100 lines is this guide's starting heuristic, not a hard gate or vendor requirement. Preserve useful constraints even if the file is longer.

Use `AGENTS.md` as the shared source. Claude Code v2.1.277+ normally reads it directly if no project `CLAUDE.md`, `.claude/CLAUDE.md`, or `CLAUDE.local.md` exists in the working directory or ancestors. If an older/unsupported session needs compatibility, or an existing Claude file must remain, put `@AGENTS.md` in the root `CLAUDE.md` and keep Claude-specific content below it. Personal and managed Claude instructions do not disable the default fallback. Check the actual session configuration rather than assuming every Claude model or tool behaves the same.

**Verify:** report `wc -l AGENTS.md`, confirm every listed skill exists, compare preserved rules with the original, and confirm instruction sources in a fresh Codex session and Claude `/context`. Record unavailable harnesses as unverified. Skill selection checks follow after the mirror exists.

## Step 4 — Mirror the skills and guard the mirror

Some agent harnesses read `.agents/` rather than `.claude/`. Expose one tree in both places:

```sh
mkdir -p .agents && ln -s ../.claude/skills .agents/skills
```

Inspect existing paths before creating or replacing the link. On a platform without symlink checkout support, generated copies are acceptable if the equality guard passes. Git records symlinks as mode `120000`; platform support determines checkout behavior.

Then create `lib/mix/tasks/skills.check.ex` — a Mix task that fails if the two trees differ. It must:

- treat `.claude/skills` as canonical and `.agents/skills` as the mirror
- resolve a one-level symlink on each root, so it compares real directories either way
- read every regular file under both roots into a map of relative path → contents
- raise if `.claude/skills` is missing or empty
- on mismatch, print each file that is missing from the mirror, extra in the mirror, or differing in content, then raise with the command to restore the symlink
- carry a `@shortdoc` and a `@moduledoc` explaining why the guard exists

The guard verifies file equality only. It does not prove valid frontmatter, harness discovery, appropriate invocation, or that guidance still matches the code.

**Verify — do all three in a temporary fixture or disposable checkout, preserving any existing mirror:**

1. `mix skills.check` passes and reports the number of files.
2. Replace the symlink with a real copy (`rm .agents/skills && cp -R .claude/skills .agents/skills`), append a line to one skill, and confirm `mix skills.check` **fails** and names that exact file.
3. Restore the symlink (`rm -rf .agents/skills && ln -s ../.claude/skills .agents/skills`) and confirm it passes again.

A guard nobody has watched fail is not a guard.

In each available harness, confirm the skill list and explicitly invoke a created skill (`$phoenix-liveview` in Codex or `/phoenix-liveview` in Claude). Then try a relevant prompt about a LiveView stream and an unrelated prompt about README spelling, without naming skills, and inspect actual skill reads. Validate YAML and revise descriptions if selection is wrong. Report the evidence or the reason a harness check could not run; mirror equality alone is not enough.

## Step 5 — Claude Code harness config

1. `.claude/settings.json`:
   ```json
   {
     "hooks": {
       "SessionStart": [
         {
           "matcher": "startup",
           "hooks": [
             {
               "type": "command",
               "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/session-start.sh",
               "timeout": 10
             }
           ]
         }
       ]
     }
   }
   ```
   `matcher: "startup"` avoids repeating the bootstrap reminder on resume, clear, or compact. Keep the hook fast and use the project root for stable path resolution.

2. `.claude/hooks/session-start.sh`, then `chmod +x` it:
   ```bash
   #!/usr/bin/env bash
   set -euo pipefail

   cd "${CLAUDE_PROJECT_DIR:-$(pwd)}"

   if [ ! -d deps ] || [ ! -d _build ]; then
     echo "This checkout may need bootstrap. Configure its databases, then run mix setup explicitly."
   fi
   ```

3. `.claude/launch.json`:
   ```json
   {
     "version": "0.0.1",
     "configurations": [
       {
         "name": "dev",
         "runtimeExecutable": "mix",
         "runtimeArgs": ["phx.server"],
         "port": 4000,
         "autoPort": true
       }
     ]
   }
   ```

4. Append to `.gitignore`:
   ```
   # Claude Code desktop app worktree pool — each is a full checkout.
   /.claude/worktrees/
   ```
   Ignore that directory only. Never ignore `.claude/` wholesale — the settings, hooks, and skills are what you want committed.

5. Before running database tasks, merge this PostgreSQL snippet into `config/runtime.exs`, adapting the app/module names (the guide also provides it as `templates/runtime-worktrees.exs`):
   ```elixir
   if config_env() in [:dev, :test] do
     checkout_root = Path.expand("..", __DIR__)

     checkout_id =
       :crypto.hash(:sha256, checkout_root)
       |> Base.encode16(case: :lower)
       |> binary_part(0, 12)

     database_variable =
       if config_env() == :dev, do: "DEV_DATABASE_NAME", else: "TEST_DATABASE_NAME"

     database =
       System.get_env(database_variable) || "my_app_#{config_env()}_#{checkout_id}"

     if database == "" do
       raise "#{database_variable} must be unset or a nonempty, unique database name"
     end

     config :my_app, MyApp.Repo, database: database
   end
   ```
   Retain `import Config` and all existing runtime configuration. Preserve connection credentials and production settings. For SQLite, isolate file paths instead. Inspect existing `url:` settings and custom Repo `init/2` callbacks so shared URLs or callbacks cannot override isolation. Document that existing data stays in its old database when names change. Overrides must be distinct per worktree and environment.

6. Bootstrap explicitly with `mix setup` after isolation is configured. Setup runs seeds; review them for idempotence before repeating it. If they cannot safely repeat, install dependencies, create/migrate databases, and install/build assets separately without reseeding. Do not automatically fetch, merge, or rebase Git history.

**Verify:** `bash -n .claude/hooks/session-start.sh` succeeds and the hook exits 0 without changing Git history or running full setup. Verify the executable bit locally; because this prompt does not commit/stage files, report Git mode `100755` only if already indexed, otherwise report the local executable bit and the pending file mode. In two disposable worktrees, inspect effective `MyApp.Repo.config()[:database]` with `mix run --no-start` in both development and test; all four names must differ. Use dummy overrides to check `DEV_DATABASE_NAME` / `TEST_DATABASE_NAME`, and confirm production Repo config is unchanged. Check setup and seeds without duplicating data. Run `PORT=9999 mix phx.server` and verify port 9999. If needed, merge the `PORT` read into endpoint `http:` options in `config/runtime.exs`, preserving other options.

## Step 6 — Runtime secrets and optional worktree include

A fresh app should boot with local adapters/mocks and no third-party credentials. Use runtime environment variables for real integrations, with the same names across development and production.

1. Inspect existing integrations. Merge environment reads for their actual consumers into `config/runtime.exs`, preserving Phoenix's current configuration. Require production credentials with `System.fetch_env!/1`; keep optional development integrations on local defaults when unset. Keep tests on mocks/local adapters. For example, only if Resend is your chosen provider and its Swoosh adapter/client is installed and configured:
   ```elixir
   if config_env() == :prod do
     config :my_app, MyApp.Mailer,
       adapter: Swoosh.Adapters.Resend,
       api_key: System.fetch_env!("RESEND_API_KEY")
   else
     if config_env() == :dev && System.get_env("RESEND_API_KEY") not in [nil, ""] do
       config :my_app, MyApp.Mailer,
         adapter: Swoosh.Adapters.Resend,
         api_key: System.fetch_env!("RESEND_API_KEY")
     end
   end
   ```
   Do not add an unused provider or dummy config key. If no integration exists, document the pattern and skip consumer checks honestly. The guide provides a commented example as `templates/runtime-secrets.exs`.

2. Create `.env.example` documenting only used variables with placeholders and the explicit loader/injection command. Include commented `DEV_DATABASE_NAME` / `TEST_DATABASE_NAME` examples when using the database snippet, and the actual integrations' variable names as appropriate. Phoenix does not automatically read `.env`. Never insert real values or invent services. On an existing app, migrate legacy consumers before removing a secret import and preserve all credential files and values. The guide's optional starting file is `templates/env.example`.

3. Add to `.gitignore`:
   ```
   # Optional local environment files; keep the placeholder template tracked.
   /.env
   /.env.*
   !/.env.example
   # Preserve protection for legacy local configuration.
   /config/*.secret.exs
   ```

4. Document secret injection for shell and preview launches. Prefer a project's existing manager; one optional approach is a nonsecret `dev.env` of 1Password `op://...` references with `op run --env-file=dev.env -- mix phx.server`. Configure preview `runtimeExecutable`/`runtimeArgs` to use the same wrapper if chosen. Claude Desktop's encrypted local environment editor is another option and supplies local sessions and preview servers. Don't assume Dock-launched applications inherit shell exports. Installing or connecting a new manager is optional; record missing prerequisites rather than introducing a mandatory paid service.

5. `.worktreeinclude` is an optional Claude-specific copying feature. Create a documented disabled template, or preserve an existing project choice:
   ```
   # Optional Claude copying; uncomment only when using a local .env and explicit loader.
   # .env
   ```
   Only enable copying if the project chooses plaintext local credentials; explain the additional copies, that copying does not load variables, and that raw Git/Codex do not promise this behavior. Injected credentials need no copied secret file.

6. Document runtime configuration, actual required/optional variable names, database isolation, and launch commands in `AGENTS.md` and the app's `README.md`. Add no agent secret-access controls as part of this setup. `.gitignore` prevents version-control inclusion; it does not prevent process reads.

**Verify — show the output of each:**

- `git check-ignore -q --no-index .env` exits 0; the same command for `.env.example` exits 1. Use exit status because a verbose negation-pattern match can still mean the template is not ignored.
- For an actual configured integration, use a temporary fixture or disposable checkout with a dummy value, assert that the runtime consumer receives it, and print pass/fail only. Confirm the absent-variable development path boots on local defaults and the missing-required-variable production path fails clearly, without exposing values or contacting a real provider. If no integration exists, report that there is no consumer to exercise yet.
- Confirm the selected loader/injection path works for both shell and preview servers, or record the unavailable prerequisite. Never overwrite/delete an existing `.env` or secret file, or print real credentials for verification.

## Finally

Run `mix precommit`. Completion requires exit 0; if it cannot pass, report the unresolved findings or missing prerequisites without weakening checks to claim success. Then report:

- the line count of `AGENTS.md` before and after
- each skill created, with its line count
- the actual output of every verification above, including the deliberate `skills.check` failure
- anything you could not verify, and why

Do not commit anything unless asked. Do not report a step complete on the strength of having written the file — only on the strength of having run its check.
