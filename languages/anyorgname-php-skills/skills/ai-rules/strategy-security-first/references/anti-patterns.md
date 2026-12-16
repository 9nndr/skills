---
parent-skill: strategy-security-first
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-security-first/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Strategy — Security First

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Failing open when a security check errors | Failing open turns an incident in the check itself into an open door, so an outage<br>becomes a bypass. | Treat any error in a security check as a denial, log the failure, and require the<br>check to succeed explicitly before proceeding. |
| Logging whole payloads that may hold secrets | Bulk logging captures passwords, tokens, and personal data into a durable sink<br>that many people can read, creating a standing leak. | Log only the specific fields you need for diagnosis, with sensitive values<br>redacted, and never log whole credential-bearing payloads. |
| Concatenating untrusted values into a statement | Concatenation mixes data with code, letting a crafted value change the statement's<br>meaning — the root cause of injection. | Use bound parameters for statements, argument arrays for processes, and validated<br>identifiers for paths, keeping data out of the code string. |
