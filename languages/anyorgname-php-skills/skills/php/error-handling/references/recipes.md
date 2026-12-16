---
parent-skill: error-handling
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/php/error-handling/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: PHP Error Handling

## Recipe: Build Domain Exception Hierarchy

1. Declare one abstract or concrete base exception per bounded context extending an SPL
type (`class OrderException extends \RuntimeException`).
   - Verify: Callers can `catch (OrderException $e)` for any order-domain failure
2. Extend the base for each distinct failure and add static named constructors
(`PaymentDeclined::forOrder($id)`) that build a rich message.
   - Verify: Each failure type is catchable on its own and carries context in its message
3. At integration boundaries, catch the low-level exception and rethrow the domain type
passing the original as `$previous`; catch the domain base at the top-level handler.
   - Verify: Logs show the domain exception with the original cause preserved via getPrevious()
