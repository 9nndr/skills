---
parent-skill: rate-limiter
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/rate-limiter/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Symfony Rate Limiter

## Notes

- **RateLimiter and login throttling on Symfony 6.4 LTS** _(PHP >=8.1)_ — Symfony 6.4 (LTS) ships the RateLimiter component with `token_bucket`,
`sliding_window`, and `fixed_window` policies configurable under
`framework.rate_limiter`, plus firewall `login_throttling` that builds on it.
- **Compound and no-limit policies in recent Symfony 7.x** _(PHP >=8.1)_ — Recent Symfony 7.x releases let you compose several limiters into one `compound`
limiter and offer a `no_limit` policy for feature-flagging throttling off without
removing the wiring.
