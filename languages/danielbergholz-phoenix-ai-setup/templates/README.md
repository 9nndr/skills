# Templates

Starting files and mergeable configuration snippets for the guide. Adapt them to your scaffold and verify the result; these templates do not establish that a whole app or every agent harness has been tested.

Replace `my_app` / `MyApp` / `my_app_web` with your project's real names wherever they appear.

| File | Goes to | Notes |
|---|---|---|
| `skills.check.ex` | `lib/mix/tasks/skills.check.ex` | Checks mirror equality only; separately verify validity, discovery, invocation, and relevance |
| `session-start.sh` | `.claude/hooks/session-start.sh` | **`chmod +x` after copying**; lightweight bootstrap reminder, no Git updates or setup |
| `settings.json` | `.claude/settings.json` | Registers the hook above |
| `launch.json` | `.claude/launch.json` | Dev server with `autoPort` for parallel worktrees |
| `sobelow-conf` | `.sobelow-conf` | Edit the `router:` path; no security suppressions by default |
| `runtime-worktrees.exs` | Merge into `config/runtime.exs` | PostgreSQL dev/test database isolation; adapt app/module names and inspect URL/callback overrides |
| `runtime-secrets.exs` | Optional example to merge into `config/runtime.exs` | Commented mailer example; use only for an actual chosen integration |
| `env.example` | `.env.example` | Placeholder variable documentation; trim unused examples and document the loader |
| `worktreeinclude` | `.worktreeinclude` | Optional Claude copying, disabled by default; copying does not load environment variables |

Not templated here because they're generated, not copied:

- `.credo.exs` — run `mix credo.gen.config`, then set `{Credo.Check.Design.AliasUsage, false}`
- `.tool-versions` — pin a supported compatible stable Elixir/OTP pair, with current security patches
- The five `SKILL.md` files — their content comes from splitting your own generated `AGENTS.md`, so a template would just be someone else's app's rules

Bootstrap explicitly after configuring databases. `mix setup` runs seeds; repeated execution requires idempotent seeds or a bootstrap sequence that does not reseed. Supply optional integration credentials to shell and preview launches using the chosen environment loader or secret manager. No agent secret-access controls are configured here.
