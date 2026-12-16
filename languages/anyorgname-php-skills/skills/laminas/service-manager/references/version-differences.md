---
parent-skill: service-manager
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/laminas/service-manager/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Laminas Service Manager

## Notes

- **Laminas service manager 3 factories receive a PSR-11 container** — In laminas-servicemanager 3, factory signatures use `FactoryInterface` receiving a
PSR-11 `ContainerInterface`; the v2 `ServiceLocatorInterface` and `createService()`
signature are legacy and should not be used in new code.
