---
parent-skill: orm-basics
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/doctrine/orm-basics/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Doctrine ORM Basics

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Injecting the EntityManager into an entity | It couples the domain object to persistence, breaks the data-mapper separation, and makes the entity impossible to unit-test in isolation. | Keep entities persistence-ignorant; coordinate persist/flush from a service or repository that receives the EntityManager. |
| One flush() per individual write | Multiple flushes fragment what should be one atomic transaction, so a later failure leaves partial data committed. | Group the whole use case behind a single `flush()` so all writes commit or roll back together. |
| Constructing a fresh EntityManager per operation | A fresh EntityManager has an empty unit of work and connection pool, so identity map benefits vanish and connections churn. | Resolve a single shared EntityManager from the DI container (the framework already manages its lifecycle) and inject it. |
