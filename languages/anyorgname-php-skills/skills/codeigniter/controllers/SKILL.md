---
name: controllers
description: >-
  Build CodeIgniter 4 controllers — extend BaseController, map request lifecycle to methods, read
  request and response services, and return typed responses. Use when the user wants a CodeIgniter
  controller to extend BaseController to share helpers, models, and services across actions; the
  user needs to handle an incoming HTTP request in CodeIgniter 4 by writing a controller class and
  action method; the user needs a CodeIgniter controller action to return a view, JSON, or redirect
  using the response service. Keywords: codeigniter, controllers, basecontroller, request-lifecycle,
  response, mvc.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '1'
  pack: codeigniter
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=7.4'
  framework: codeigniter
  framework-min: '4.0'
  tags:
    - codeigniter
    - controllers
    - basecontroller
    - request-lifecycle
    - response
    - mvc
    - separation
    - ci3
    - legacy
    - dependencies
    - initcontroller
    - output
  related:
    - codeigniter/routing
    - php/typed-properties
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/codeigniter/controllers/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# CodeIgniter 4 Controllers

## When to use

- The user wants a CodeIgniter controller to extend BaseController to share helpers, models, and services across actions.
- The user needs to handle an incoming HTTP request in CodeIgniter 4 by writing a controller class and action method.
- The user needs a CodeIgniter controller action to return a view, JSON, or redirect using the response service.

## When NOT to use

- Do not use this skill to place heavy business rules or persistence logic inside the controller; that belongs in a model or service class.
- Do not apply this skill to CodeIgniter 3 projects; CI3 uses CI_Controller, the loader, and a different request model.

## Core guidance

- **Extend BaseController, not the framework Controller directly** — Have app controllers extend `App\Controllers\BaseController` rather than
`CodeIgniter\Controller` directly, and put shared helpers, models, and services
in `initController()` or properties on BaseController.
- **Return the response object instead of echoing output** — Return a value from the action — `view(...)`, `$this->response->setJSON(...)`,
or `redirect()->to(...)` — instead of calling `echo` or `print` directly.

## Quick recipe

1. Create `App\Controllers\Widgets extends BaseController` and add a public
action method such as `show($id)` that the router can reach. (verify: Visiting the mapped route reaches the action)
2. Inside the action, read input via `$this->request->getVar('id')` and fetch data
with `model(WidgetModel::class)->find($id)` instead of querying inline. (verify: The action returns model data for a known id)
3. Return `view('widgets/show', $data)` for HTML or `$this->response->setJSON($data)`
for an API, and use `$this->response->setStatusCode(404)` when a record is missing. (verify: A missing record yields a 404, not a 200 with an empty body)

## Best practices

- Add a `_remap($method, ...$params)` method only when you must intercept how a
controller dispatches to its actions; otherwise let the router call the method
- Read input with `$this->request->getPost('key')`, `getGet()`, or `getVar()`
instead of touching `$_POST`, `$_GET`, or `$_REQUEST` directly
- Keep each action small: read input, call a model or service for domain work,
then return a response

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Fat controller with domain and query logic inline | Fat controllers cannot be unit-tested without HTTP and duplicate logic across actions. | Move data access to a model and rules to a service; the action orchestrates and returns a response. |
| Instantiating models with new instead of the service | Direct construction bypasses shared configuration and connection reuse and makes dependencies hard to swap in tests. | Resolve models via `model(SomeModel::class)` or inject them through BaseController. |
| Reading superglobals inside the controller | Superglobals bypass request normalization and filtering and cannot be substituted in tests. | Read input through the request service (`$this->request->getPost()` / `getGet()`). |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Request is not ready in the constructor** — Reading `$this->request` inside a controller `__construct()` fails because the request is injected later. Fix: Do setup that needs the request in `initController()` or the action, not in the constructor.
2. **Echoing output breaks status codes and filters** — Calling `echo` in an action sends body bytes before CodeIgniter finalizes the response. Fix: Return `view(...)` or a response object; let CodeIgniter emit the body during finalization.
3. **Every public method is a routable endpoint** — With auto-routing, any public controller method becomes a URL-reachable endpoint. Fix: Mark helpers `protected`/`private`, or disable auto-routing and declare only intended routes explicitly.

## Version notes

- **CI4 introduced BaseController and initController** — CodeIgniter 4.0 replaced CI3 CI_Controller with a namespaced BaseController and an `initController()` lifecycle hook.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/codeigniter/controllers.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [codeigniter/routing](../../codeigniter/routing/SKILL.md), [php/typed-properties](../../php/typed-properties/SKILL.md)  

<!-- graph-fragment: graph/fragments/codeigniter/controllers.yaml -->
