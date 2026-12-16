---
parent-skill: controllers
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/codeigniter/controllers/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: CodeIgniter 4 Controllers

## Recipe: Build Action

1. Create `App\Controllers\Widgets extends BaseController` and add a public
action method such as `show($id)` that the router can reach.
   - Verify: Visiting the mapped route reaches the action
2. Inside the action, read input via `$this->request->getVar('id')` and fetch data
with `model(WidgetModel::class)->find($id)` instead of querying inline.
   - Verify: The action returns model data for a known id
3. Return `view('widgets/show', $data)` for HTML or `$this->response->setJSON($data)`
for an API, and use `$this->response->setStatusCode(404)` when a record is missing.
   - Verify: A missing record yields a 404, not a 200 with an empty body
