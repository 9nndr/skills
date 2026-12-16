# Usage

Start Codex in the project where you need engineering help. Look up the relevant skill in the [catalog](skill-catalog.md). In the CLI or IDE, use the skill selector by typing `$` or running `/skills` where supported, then add the selected skill to the task. Include the build or target identity, constraints and sanitized artifacts needed for the work.

```text
$embedded-debugging Investigate the UART receive failure on board rev C.
The symptom starts after a 4 KiB burst. Use the attached sanitized trace and
identify the next measurement that separates framing from software overrun.
```

For implicit selection, describe the task and evidence naturally. To check discovery, open a fresh session in a different project and confirm the expected entry appears in the selector. Then run an explicit invocation and check that Codex reports using the intended skill and follows its scoped procedure. Check both separately when auditing activation. Multiple same-name entries can exist across scopes. Pick the intended entry and inspect its source if the client exposes it.

If global instructions are installed, the mode tokens in [config/AGENTS.md](../config/AGENTS.md) are optional text prompts. For example, start a message with `/validator` and attach the acceptance criteria, artifacts and results. Use normal text such as “use validator mode” if a client intercepts unknown slash commands. The built-in skill selector gives runtime visibility. The conversational `/skills` convention requests a summary of skills available in the current session when the client passes the text through. [Official invocation and discovery](https://learn.chatgpt.com/docs/build-skills)
