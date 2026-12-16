---
parent-skill: orm
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/cakephp/orm/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: CakePHP ORM

## Recipe: Safe Associated Query

1. Fetch the Table with `$this->fetchTable('Articles')` (or the locator) and start a
query with `$table->find()`.
   - Verify: `find()` returns a Query object for the Articles table
2. Add `where(['status' => $status])` with array conditions (parameters are bound)
and `contain(['Authors', 'Comments'])` to eager-load associations.
   - Verify: The generated SQL binds the status value and joins/loads the associations
3. Materialize the query with `->all()` (or iterate it), then read entities and their
contained associations without further queries.
   - Verify: Iterating the result issues no additional per-row queries
