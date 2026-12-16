---
parent-skill: nonces
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/nonces/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: WordPress Nonces

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Reusing one generic nonce action everywhere | A shared action lets a nonce minted for a harmless action be replayed against a dangerous one, defeating per-action scoping. | Use a distinct, descriptive action per operation and include the object id where the action targets a specific record. |
| Using a nonce as the only access check | Any logged-in user can obtain a valid nonce for a page they can view, so a nonce-only gate lets under-privileged users perform actions meant for admins. | Add a current_user_can capability check (and ownership check where relevant) alongside the nonce verification. |
| Skipping input sanitization once the nonce passes | A valid nonce only proves request origin and intent; the payload is still attacker-influenced, so unsanitized values cause injection and stored XSS. | Sanitize every field with the right function (sanitize_text_field, absint, wp_kses) and escape on output, independently of nonce checks. |
