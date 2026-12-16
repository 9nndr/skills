---
parent-skill: controller
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/controller/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Symfony Controllers

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Pulling services from the container in the action | Container access hides real dependencies, only works for the limited services<br>exposed to AbstractController, and makes the action harder to test. | Inject the service through the controller constructor (autowired) and reference<br>the promoted property in the action. |
| Mapping the request body straight onto an entity | Binding untrusted input to an entity enables mass-assignment of protected fields,<br>and serializing entities leaks internal relations and lazy-loads unexpectedly. | Map the body onto a dedicated input DTO, validate it, then copy allowed fields to<br>the entity; serialize an output DTO or use serialization groups for responses. |
| Fat controller with business logic | Logic trapped in a controller is coupled to HTTP, cannot be reused by commands or<br>message handlers, and is hard to unit-test without booting the kernel. | Extract the logic into a dedicated service and have the action call it, keeping<br>the controller to input, delegation, and response shaping. |
