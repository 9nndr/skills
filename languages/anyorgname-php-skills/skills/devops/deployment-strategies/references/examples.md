---
parent-skill: deployment-strategies
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/devops/deployment-strategies/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Atomic symlink release with FPM reload

_Releasing a new build to a host with zero downtime and an instant rollback path._

## GOOD

```bash version=8.3
set -euo pipefail
REL="releases/$(date +%Y%m%d%H%M%S)"
cp -r artifact "$REL"
php "$REL/artisan" migrate --force        # expand-phase only
ln -sfn "$REL" current.tmp && mv -Tf current.tmp current   # atomic swap
kill -USR2 "$(cat /run/php-fpm.pid)"       # graceful reload picks up new code
ls -1dt releases/*/ | tail -n +6 | xargs rm -rf   # keep last 5
```

## Edge Cases

### Instant rollback to the previous release

_When: The new release fails its health check_

```bash version=8.3
PREV=$(ls -1dt releases/*/ | sed -n 2p)
ln -sfn "$PREV" current.tmp && mv -Tf current.tmp current
kill -USR2 "$(cat /run/php-fpm.pid)"
```

### PHP 7.4 host using the same flow

_When: The target host still runs PHP 7.4_

```bash version=7.4
ln -sfn "$REL" current.tmp && mv -Tf current.tmp current
kill -USR2 "$(cat /run/php7.4-fpm.pid)"
```

## BAD

```bash version=8.3
# non-atomic: requests hit a half-updated tree, and no FPM reload
cd current && git pull origin main
php artisan migrate --force   # may include a destructive drop mid-rollout
```

## WHY

The good path copies into a fresh directory, runs only expand-phase migrations,
swaps the symlink atomically with `mv -T`, and reloads FPM so new code is served —
rollback is a second symlink flip. The wrong path pulls into the live directory
(half-updated state), skips the reload, and risks a destructive migration during
the rollout. The identical shape works on PHP 7.4.
