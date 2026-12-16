---
parent-skill: ci-github-actions
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/devops/ci-github-actions/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: PHP CI workflow with matrix, cache, and gates

_A GitHub Actions workflow that tests a PHP library across versions with cached deps and quality gates._

## GOOD

```yaml version=8.3
name: CI
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        php: ['8.1', '8.2', '8.3']
    steps:
      - uses: actions/checkout@v4
      - uses: shivammathur/setup-php@v2
        with:
          php-version: ${{ matrix.php }}
          extensions: intl, pdo_sqlite
          coverage: pcov
      - uses: ramsey/composer-install@v3   # caches on composer.lock hash
      - run: vendor/bin/phpstan analyse --no-progress
      - run: vendor/bin/pest --ci
```

## Edge Cases

### Publish coverage on a single matrix cell only

_When: You want coverage without paying for it on every version_

```yaml version=8.3
- if: matrix.php == '8.3'
  run: vendor/bin/pest --coverage --min=80
```

### Include a legacy PHP 7.4 cell

_When: The library still supports PHP 7.4_

```yaml version=7.4
matrix:
  php: ['7.4', '8.1', '8.3']
```

## BAD

```yaml version=8.3
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@master        # floating ref
      - run: composer install                # no cache, no version pin
      - run: vendor/bin/phpstan analyse
        continue-on-error: true              # gate that never fails
```

## WHY

The good workflow pins actions, runs a version matrix with `fail-fast: false`,
caches Composer on the lockfile hash, and lets PHPStan and Pest fail the build.
The wrong one uses a floating `@master` ref (supply-chain risk), skips caching,
and marks the gate `continue-on-error` so failures are invisible. The 7.4 cell
shows the same template covers a legacy target.
