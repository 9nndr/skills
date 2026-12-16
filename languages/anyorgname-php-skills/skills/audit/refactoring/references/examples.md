---
parent-skill: refactoring
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/audit/refactoring/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Evidence-backed refactoring findings ranked by ROI

_A brownfield Laravel app has a bloated OrderController and a duplicated tax
calculation. The audit must emit structured, ROI-ranked findings — not prose._

## GOOD

```php version=8.2
// FINDINGS (sorted by roi_score desc). roi_score = (impact*severity*confidence)/effort
//
// - id: AUD-REFACTOR-001
//   title: OrderController is a god class handling checkout, refunds, and reporting
//   evidence: app/Http/Controllers/OrderController.php:1-742   // 742 lines, 28 methods
//   domain: refactoring
//   severity: 4  impact: 5  effort: 3  confidence: 0.9
//   roi_score: (5*4*0.9)/3 = 6.0
//   remediation: |
//     Extract CheckoutService, RefundService, and OrderReportQuery. This is an
//     untested hot path — add characterization tests first
//     (see ai-rules/strategy-no-untested-refactor), then split.
//   tags: [god-class, hot-path, untested]
//
// - id: AUD-REFACTOR-002
//   title: VAT calculation duplicated across checkout and invoicing (already drifted)
//   evidence: app/Services/Checkout.php:88, app/Services/Invoice.php:141
//   domain: refactoring
//   severity: 3  impact: 3  effort: 2  confidence: 0.95
//   roi_score: (3*3*0.95)/2 = 4.275
//   remediation: Extract a single TaxCalculator both call sites use.
//   tags: [duplication, copy-paste]
```

## Edge Cases

### A candidate that turns out not to be dead code

_When: A static analyzer flags a class as unused but it is wired via container binding_

```php version=8.2
// Dropped, not emitted: PdfInvoiceRenderer is bound in a service provider.
// grep "PdfInvoiceRenderer" -> app/Providers/AppServiceProvider.php:52 ($this->app->bind(...))
// => reachable via DI; no finding, or a low-confidence note at most.
```

## BAD

```php version=8.2
// "The codebase has a lot of technical debt and some big controllers that
//  should probably be broken up. There is also duplicated tax logic somewhere.
//  We recommend a full rewrite of the order module."
//
// No ids, no path:line evidence, no severity/impact/effort, no roi_score,
// no ordering, and a big-bang rewrite instead of scoped findings.
```

## WHY

The good output is a set of discrete findings, each with a stable id, concrete
path:line evidence, calibrated 1-5 axes, a computed roi_score, and remediation that
links to the fix skill — sorted so the highest-leverage refactor comes first. The
wrong output is unverifiable prose with no evidence, no ranking, and a rewrite
recommendation that ignores ROI entirely. The edge case shows dropping a candidate
once evidence proves it is actually reachable.
