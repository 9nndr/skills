---
parent-skill: psr4-autoloading
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/psr/psr4-autoloading/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: PSR-4 Autoloading Standard

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Carrying PSR-0 vendor nesting into PSR-4 | PSR-4 maps the whole vendor prefix to a base directory, so the extra nesting is dead depth that PSR-0 needed but PSR-4 does not. | Map the vendor prefix straight to `src/` and drop the mirrored vendor and package directories. |
| Publishing under a generic top-level namespace | Generic prefixes collide with other packages and the consuming application, defeating the interoperability PSR-4 exists to provide. | Use a unique vendor namespace you own, such as `Acme\Blog\`, for anything you distribute. |
| Packing several classes into one file for autoloading | The autoloader includes only the file matching the requested class name, so the extra classes load only as a side effect and are unreliable. | Split each class into its own file named after the class so every class is independently autoloadable. |
