---
parent-skill: service-container
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/service-container/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Bind an interface and inject it by contract

_A service needs a report generator that must be swappable per environment and mockable in tests._

## GOOD

```php version=8.2
// AppServiceProvider::register()
$this->app->bind(ReportGenerator::class, PdfReportGenerator::class);

// Consumer — depends on the contract, injected automatically
final class InvoiceController
{
    public function __construct(private ReportGenerator $reports) {}

    public function download(): Response
    {
        return response($this->reports->render());
    }
}
```

## Edge Cases

### Two consumers need different implementations

_When: One controller needs PDF, another needs CSV, of the same interface_

```php version=8.2
$this->app->when(InvoiceController::class)
    ->needs(ReportGenerator::class)
    ->give(PdfReportGenerator::class);
$this->app->when(ExportController::class)
    ->needs(ReportGenerator::class)
    ->give(CsvReportGenerator::class);
```

## BAD

```php version=8.2
final class InvoiceController
{
    public function download(): Response
    {
        // hard-codes the concrete — not swappable, not mockable
        $reports = new PdfReportGenerator();
        return response($reports->render());
    }
}
```

## WHY

Binding the interface lets the container inject any implementation, so tests swap
a fake and environments swap concretes without editing the controller. Newing the
concrete inside the class bypasses the container and hard-couples the dependency.
