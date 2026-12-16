# Troubleshooting

| Symptom | Check |
| --- | --- |
| Supplied path is unavailable | Use the same OS account and home as the Codex process. In WSL2 or a remote IDE, confirm where the Codex runtime runs. Quote paths containing spaces. |
| Python or PyYAML is missing | Install Python 3.11+, create a virtual environment, and install `requirements.txt` into it. Use the venv interpreter directly to check which Python is running. |
| PowerShell blocks scripts | Use the venv's Python executable with `scripts/deploy.py`. See [installation](installation.md). |
| Windows reports access denied or a sharing violation | Close programs holding the affected file or directory and retry. If the install reports an interrupted transaction, preview recovery first. |
| Skill is installed but missing in the selector | Start a fresh session. Verify the path, check configuration for disabled skills, and inspect same-name definitions from other scopes. |
| Unexpected skill chosen | Use an explicit selector entry. Check its source and expected activation scope against the catalog. |
| Global instructions absent | Verify the effective `CODEX_HOME`, then check `AGENTS.override.md`, project instructions and instruction limits. |
| Unmanaged destination | Keep the existing directory. Resolve the name collision manually after reviewing its origin. A dry run will show whether the destination is available afterward. |
| Modified, missing or extra files | Compare the installed package to the matching checkout and keep a copy of local work. Restore the exact owned package if you want the deployment tool to manage it again. |
| Interrupted deployment | Preview with `python -B scripts/deploy.py recover` in the original scope and follow [maintenance](maintenance.md). |
| Error about a path component | Check for symlinks, junctions or reserved Windows names in the path. Use real, accessible directories on a local filesystem. |

[Official skill troubleshooting and configuration](https://learn.chatgpt.com/docs/build-skills) · [Official instruction discovery](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
