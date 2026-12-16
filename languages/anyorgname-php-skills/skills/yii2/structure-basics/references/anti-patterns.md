---
parent-skill: structure-basics
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/yii2/structure-basics/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Yii2 Application Structure

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Stuffing services into params | params are meant for scalars and are not lazily built, so objects there are constructed eagerly and lose component features. | Register services as `components` with a `class` definition instead of placing them in `params`. |
| Running application logic inside the config file | The config file runs on every request during bootstrap, so side effects there slow every request and hide behavior. | Keep config declarative; move any runtime work into a bootstrap component that runs after the app is built. |
| Instantiating services with new instead of the container | Manual instantiation hard-codes dependencies and bypasses container definitions, breaking testability and swapability. | Resolve the service via `Yii::createObject(Service::class)` or constructor injection so the container supplies dependencies. |
