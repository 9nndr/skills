---
parent-skill: security-jwt
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/security-jwt/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Symfony JWT Authentication

## Notes

- **New authenticator system on Symfony 6.4 LTS** _(PHP >=8.1)_ — On Symfony 6.4 (LTS) the new authenticator-based security system is the default, and
recent LexikJWTAuthenticationBundle releases plug into it via `jwt: ~` on the
firewall — the legacy guard authenticators are gone.
- **Login throttling integration from Symfony 7.x** _(PHP >=8.1)_ — On Symfony 7.x the framework's `login_throttling` firewall option integrates with the
RateLimiter component, so a JWT login route can be brute-force protected without a
custom authenticator.
