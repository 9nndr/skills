---
parent-skill: security
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/audit/security/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Security Audit

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Pasting live secrets or exploits into the report | The report is shared and stored, so embedding a live secret or working exploit creates a fresh, wider exposure. | Cite the location and redact the value (show a masked prefix), and describe the<br>exploit class rather than shipping a weaponized payload. |
| Reporting a vulnerability with no proof | An unlocated vulnerability claim cannot be validated or fixed and may be a false alarm that costs credibility. | Attach `evidence: path/File.php:line` and describe the source (input) and sink for<br>each AUD-SEC finding. |
| Rating every issue critical | Uniform critical severity destroys the ROI ranking and hides the genuinely urgent, publicly-exploitable issues. | Calibrate severity 1-5 by exploitability and blast radius so an unauthenticated<br>public injection outranks a low-impact issue behind admin auth. |
