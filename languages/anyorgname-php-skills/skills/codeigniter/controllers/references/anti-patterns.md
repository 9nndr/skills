---
parent-skill: controllers
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/codeigniter/controllers/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: CodeIgniter 4 Controllers

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Fat controller with domain and query logic inline | Fat controllers cannot be unit-tested without HTTP and duplicate logic across actions. | Move data access to a model and rules to a service; the action orchestrates and returns a response. |
| Instantiating models with new instead of the service | Direct construction bypasses shared configuration and connection reuse and makes dependencies hard to swap in tests. | Resolve models via `model(SomeModel::class)` or inject them through BaseController. |
| Reading superglobals inside the controller | Superglobals bypass request normalization and filtering and cannot be substituted in tests. | Read input through the request service (`$this->request->getPost()` / `getGet()`). |
