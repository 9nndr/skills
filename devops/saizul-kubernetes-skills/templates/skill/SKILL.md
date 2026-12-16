---
name: your-skill-name
description: One or two sentences on WHAT the skill does (name the concrete checks, Kubernetes objects, commands and outputs) followed by WHEN to use it. Use when the user asks to ... or mentions ..., ... (list the phrases, kinds and error messages that should trigger it). Max 1024 characters, and no colon followed by a space or space followed by a hash, because YAML misreads them.
license: MIT
compatibility: Python 3.8+ standard library only. Mention required tools (kubectl, helm, kustomize) or cluster access here, or delete this line.
metadata:
  author: Your Name
  version: "0.1.0"
---

# Your skill title

One or two sentences on the goal and the main safety rule (for example: read-only first,
every change to a cluster confirmed by the user, secret values never printed).

Paths below are relative to this skill's folder (in Claude Code: `${CLAUDE_SKILL_DIR}`).

## When to use

- Concrete user requests that should trigger this skill
- kubectl output, object kinds or error messages that indicate it

## When not to use

- Neighbouring problems and which skill or tool fits them better

## Workflow

1. **Confirm the target.** Kube context and namespace; ask rather than guess.
2. **Collect input (read-only).** The exact `kubectl get ... -o json` or file the script reads.
3. **Run the helper.**
   ```bash
   python3 scripts/your_script.py INPUT
   python3 scripts/your_script.py INPUT --json
   ```
4. **Interpret.** Decision points; link details in [references/details.md](references/details.md).
5. **Propose changes** as a diff or exact command and wait for confirmation before applying any.
6. **Verify** with an exact command.

## Output

A short example of the report the agent should return.
