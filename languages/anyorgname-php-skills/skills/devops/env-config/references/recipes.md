---
parent-skill: env-config
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/devops/env-config/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: 12-Factor PHP Configuration

## Recipe: Env Config Setup

1. List every required variable with a placeholder in `.env.example`, add `.env`
to `.gitignore`, and keep the real `.env` for local dev only.
   - Verify: `.env.example` is committed, `.env` is gitignored
2. At boot, read each variable once, cast it to its type, and throw a clear error
for any missing required key, exposing the result as a typed config object.
   - Verify: Booting with a required variable unset fails fast with a named error
3. In production, source secret values from a secrets manager into the process
environment at deploy time instead of shipping a `.env` in the image.
   - Verify: The production container holds no `.env` and reads secrets from injected env vars
