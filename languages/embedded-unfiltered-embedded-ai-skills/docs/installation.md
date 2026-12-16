# Installation

Run the installer as the account that launches Codex. For VS Code Remote, WSL2 or a container, use Python and the home directory inside that environment. Native Windows uses its own Python and user profile. A regular local install needs no elevated permissions.

## Windows PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\Activate.ps1
.\scripts\install.ps1 --profile mcu --skill embedded-storage --dry-run
.\scripts\install.ps1 --profile mcu --skill embedded-storage
.\scripts\list-skills.ps1
```

If your policy restricts PowerShell scripts, use the venv interpreter directly, for example `.\.venv\Scripts\python.exe -B scripts/deploy.py install --profile mcu`. If the Python launcher is unavailable, use `python -m venv .venv` with Python 3.11 or later on PATH.

## Linux, WSL2 and macOS Bash

Use Python 3.11 or later with venv and pip. On Ubuntu and Debian, the distro Python may require the matching venv package. On macOS, use a Python distribution with a supported version. In WSL2 keep your Linux home and managed skills on the distro's local Linux filesystem.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
bash scripts/install.sh --profile mcu --skill embedded-storage --dry-run
bash scripts/install.sh --profile mcu --skill embedded-storage
bash scripts/list-skills.sh
```

The shell entry points locate their checkout independently of the working directory. Repeat `--profile` and `--skill` to install their union. With no selection, install uses `complete`. Profiles can be edited in `manifest.json`, subject to validation. See the [catalog](skill-catalog.md) for the default profiles.

The installer validates source definitions and copies complete skill folders into the OS user's `.agents/skills` directory. It records ownership in the sibling `.codex-engineering-skills/manifest.json` with the library release and SHA-256 hash of each owned file, plus its executable bit on POSIX. Windows utilities run through Python. The installer hashes raw bytes, so CRLF and LF content are both accepted but a line-ending edit in an installed copy counts as drift. Exit codes are 0 for success, 1 for a conflict or other failure, and 2 for invalid CLI syntax. Independently safe skills can succeed when another skill conflicts. List reports conflicts as inventory.

## Direct CLI and project scope

Use the activated venv's `python` or its explicit interpreter path.

```text
python -B scripts/deploy.py install --profile core --dry-run
python -B scripts/deploy.py install --profile core
python -B scripts/deploy.py list
python -B scripts/deploy.py validate
python -B scripts/deploy.py update --dry-run
python -B scripts/deploy.py update
python -B scripts/deploy.py uninstall --dry-run
python -B scripts/deploy.py uninstall --yes
python -B scripts/deploy.py recover
python -B scripts/deploy.py recover --apply
```

The Bash and PowerShell wrappers have the same options. Use `list-skills` as the wrapper name for `list`. Add `--project "<existing absolute project root>"` to install, list, update, uninstall or recover in project scope. The project has independent ownership and recovery data under its `.agents` folder. Ignore the `.agents/.codex-engineering-skills/` state directory in version control. Existing skill directories without a local ownership record are treated as unmanaged.

Start a fresh Codex session in the target project and look for `$embedded-review` in the skill selector. Check the source path if both scopes contain the same name. If a long-running IDE session still shows an old list, reload the IDE window and open a fresh session. [OpenAI skill discovery](https://developers.openai.com/api/reference/cli)

## Global instructions

```bash
python -B scripts/deploy.py install --profile core --global-agents --dry-run
python -B scripts/deploy.py install --profile core --global-agents
```

The destination is `$CODEX_HOME/AGENTS.md`, defaulting to `$HOME/.codex/AGENTS.md`. A different existing file remains in place unless you explicitly provide both `--global-agents` and `--replace-global-agents`. Replacement writes a uniquely named private backup beside the destination and prints its path. For custom instructions you wish to combine, review the two files and merge them manually. An existing nonempty global `AGENTS.override.md` takes precedence. Optional global instruction installation runs only after the selected skills finish without errors.

Uninstall applies to managed skill packages. Reusable global instructions and their backups remain available for manual review and restoration so subsequent edits are preserved. [Official instruction discovery](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
