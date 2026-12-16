---
parent-skill: security
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/audit/security/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Security Audit

## Recipe: Scan Security

1. Enumerate request-input entry points, state-changing routes, and where credentials
live (.env, config, history), scoping the scan to application source and excluding
vendor and example files.
   - Verify: You have a list of input sources, mutating routes, and candidate secret locations.
2. Trace each input source to its sink to confirm real injection, verify CSRF and auth
on mutating routes, and confirm secret hits look live rather than placeholder.
   - Verify: Each candidate is confirmed as a real exposure or dropped as a false positive.
3. Write each confirmed exposure as an AUD-SEC finding with masked evidence and its
OWASP category, compute roi_score from exploitability-weighted severity, sort
descending, and cross-link the security fix skill.
   - Verify: Findings are OWASP-mapped, sorted by roi_score, and each links a remediation skill.

## Recipe: Hunt Secrets

1. Run a secret scanner or grep tracked files and `git log -p` for known key formats and
high-entropy strings, excluding example files, fixtures, and docs.
   - Verify: You have a candidate list of secret hits with their file and commit locations.
2. Confirm each hit looks like a live credential, raise a high-severity finding with the
value masked and location cited, and set remediation to rotate/revoke and scrub
history.
   - Verify: Each real secret is a finding with a masked value and a rotate-not-delete remediation.
