---
parent-skill: mocking
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/testing/mocking/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: PHPUnit Test Doubles and Mocking

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Asserting every incidental interaction | Over-specifying interactions makes tests fail on harmless changes and buries the one interaction that matters. | Verify only the interactions central to the behavior; stub the rest without expectations. |
| Partially mocking the class under test | Replacing part of the subject means you are no longer testing the real code path, so the test proves nothing. | Extract the mocked responsibility into a collaborator and inject a double for it, keeping<br>the class under test fully real. |
| Mocking a value object or entity | Mocking a simple data holder adds indirection and can diverge from the real object's behavior, hiding bugs. | Construct the real value object with test data; reserve doubles for collaborators with behavior or I/O. |
