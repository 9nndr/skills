---
parent-skill: autoload-psr4
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/composer/autoload-psr4/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Composer PSR-4 Autoloading

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Using classmap for conventionally structured code | A classmap must be regenerated on every new class, so developers forget to dump-autoload and hit spurious class-not-found errors. | Use `psr-4` for convention-following code so new classes autoload without a rescan; keep classmap for legacy layouts only. |
| Loading class-heavy code through the files autoload | Every `files` entry is included on every request whether used or not, adding startup<br>cost and defeating lazy autoloading. | Reserve `files` for global helpers and constants, and let classes load lazily through `psr-4`. |
| Hand-writing require statements for your own classes | Manual requires break as files move, create load-order bugs, and duplicate the mapping the autoloader already provides. | Map the namespace under `autoload.psr-4` and rely on Composer's generated autoloader. |
