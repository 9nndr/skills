---
parent-skill: service-container
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/service-container/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Laravel Service Container

## Recipe: Bind Interface

1. Declare the contract (`interface ReportGenerator`) and a concrete class
(`class PdfReportGenerator implements ReportGenerator`).
   - Verify: `class_implements(PdfReportGenerator::class)` includes `ReportGenerator`
2. In a service provider's `register()`, call
`$this->app->bind(ReportGenerator::class, PdfReportGenerator::class)`.
   - Verify: `app(ReportGenerator::class)` returns a `PdfReportGenerator`
3. Type-hint `ReportGenerator` in a controller or service constructor and let the container inject it.
   - Verify: The consumer receives a working implementation without any `new` or `app()` call
