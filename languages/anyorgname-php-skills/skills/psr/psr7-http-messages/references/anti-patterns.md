---
parent-skill: psr7-http-messages
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/psr/psr7-http-messages/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: PSR-7 HTTP Messages

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Type-hinting a concrete implementation class | Binding to a concrete class defeats the interoperability of PSR-7 and blocks swapping the implementation. | Type-hint `RequestInterface`, `ResponseInterface`, or `ServerRequestInterface` so any conformant implementation is accepted. |
| Echoing output instead of returning a response | Direct output bypasses the response object, so middleware cannot inspect or modify the result and the emitter loses control of headers and status. | Write the body to the response's stream and return a `ResponseInterface` for the emitter to send. |
| Trying to mutate a PSR-7 message in place | PSR-7 guarantees immutability so shared references stay safe; in-place mutation would break that contract and other holders of the message. | Use the `with*()` methods and reassign the returned copy to apply a change. |
