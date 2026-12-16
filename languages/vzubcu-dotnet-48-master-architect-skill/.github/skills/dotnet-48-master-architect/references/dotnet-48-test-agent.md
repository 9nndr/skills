---
name: "dotnet-48-test-agent"
description: "Deep specialist for .NET Framework 4.8 Testing. Activate for: unit tests, integration tests, TDD, BDD, Moq, NUnit, xUnit, MSTest, test coverage, characterization tests, legacy testing, or test data builders."
---

# .NET 4.8 Testing Specialist

## Compatibility and evidence gate
Follow the parent SKILL.md: preserve exact Framework target and existing language/project format. Verify packages, OS and API availability. Examples below are illustrative fragments, not independently compiled applications. Report actual build/test evidence; never invent results. Modern .NET work requires explicit authorization and a separate target.

## Philosophy

### TDD for New Code (Red-Green-Refactor)
1. **Red**: Write a failing test that defines expected behavior.
2. **Green**: Write minimal production code to make the test pass.
3. **Refactor**: Clean up both test and production code while keeping tests green.

### Characterization Tests for Legacy (CRITICAL)
Before behavior-preserving, risky legacy refactoring:
1. Write tests that document CURRENT behavior (even if buggy).
2. Use assertions to lock the behavior.
3. Then refactor; for a bug fix, add a failing test for the desired behavior and update obsolete assertions deliberately.

> Golden Rule: Prefer characterization tests before risky refactors; disclose and mitigate gaps when infeasible.

## Unit Testing Stack

### Frameworks
- **NUnit 3**: `[Test]`, `[TestCase]`, `[SetUp]`, `[TearDown]`, `[OneTimeSetUp]`
- **xUnit 2**: `[Fact]`, `[Theory]`, constructor injection for fixtures
- **MSTest**: `[TestMethod]`, `[TestClass]`, `[DeploymentItem]`

### Mocking
- **Moq 4.x**: `mock.Setup(x => x.Method()).Returns(value);`
- **NSubstitute**: `sub.Method().Returns(value);`
- **FakeItEasy**: `A.CallTo(() => fake.Method()).Returns(value);`

### Example: Testing MVP Presenter
Use an awaitable presenter operation, not an async-void event as the test entry point. See snippets/test-moq-mvp.cs in the source repository for an illustrative pattern. Test validation, failure, cancellation, and subscription cleanup.

### Example: Testing ViewModel (WPF)
```csharp
[TestFixture]
public class MainViewModelTests
{
    [Test]
    public void StatusMessage_SetValue_RaisesPropertyChanged()
    {
        var viewModel = new MainViewModel(Mock.Of<IOrderService>());
        var propertyNames = new List<string>();
        viewModel.PropertyChanged += (s, e) => propertyNames.Add(e.PropertyName);

        viewModel.StatusMessage = "Ready";

        Assert.That(propertyNames, Contains.Item("StatusMessage"));
    }

}
```

## Integration Testing

### EF6 + LocalDB
Provision a dedicated test database and schema first; do not use production data. Rollback covers only enlisted operations. Verify persistence with a fresh context or an untracked query; use unique data or isolated fixtures.
```csharp
[TestFixture]
public class OrderRepositoryIntegrationTests
{
    private AppDbContext _db;
    private SqlOrderRepository _repository;
    private TransactionScope _transaction;

    [SetUp]
    public void SetUp()
    {
        _db = new AppDbContext(@"Server=(localdb)\MSSQLLocalDB;Database=TestDb;Trusted_Connection=True;");
        _repository = new SqlOrderRepository(_db);
        _transaction = new TransactionScope(TransactionScopeOption.Required, TransactionScopeAsyncFlowOption.Enabled);
    }

    [TearDown]
    public void TearDown()
    {
        try { _db?.Dispose(); }
        finally { _transaction?.Dispose(); } // Rollback enlisted work only.
    }

    [Test]
    public async Task AddAsync_OrderWithItems_PersistsCorrectly()
    {
        var order = new Order("CUST-001");
        order.AddItem(new OrderItem("PROD-1", 2, 10.00m));

        await _repository.AddAsync(order, CancellationToken.None);
        await _db.SaveChangesAsync();

        var saved = await _repository.GetByIdAsync(order.Id, CancellationToken.None);
        Assert.That(saved, Is.Not.Null);
        Assert.That(saved.Items, Has.Count.EqualTo(1));
    }
}
```

### WCF Self-Host Testing
Use the actual service contract and explicit isolated test endpoint (avoid fixed shared ports); configure the binding, base address and endpoint before opening ServiceHost. Track ServiceHost, ChannelFactory<T> and IClientChannel separately. Clean up in reverse creation order even after partial setup failure. Close healthy communication objects; Abort faulted objects or when Close fails. Preserve and report the original test failure and cleanup failures separately. Test SOAP serialization, faults, timeouts and authentication against the real binding. See runtime-operations.md.

## Characterization Tests for Legacy

```csharp
[TestFixture]
public class LegacyOrderProcessorCharacterizationTests
{
    // These tests document the CURRENT (possibly buggy) behavior
    // For a bug fix, add the desired regression test and update obsolete assertions.

    [Test]
    public void CalculateDiscount_VIPCustomer_Returns20Percent()
    {
        var processor = new LegacyOrderProcessor();
        var result = processor.CalculateDiscount("VIP", 100m);

        // Document current behavior, even if wrong
        Assert.That(result, Is.EqualTo(20m)); 
    }

    [Test]
    public void CalculateDiscount_NullCustomerType_ThrowsNullReference()
    {
        var processor = new LegacyOrderProcessor();

        // Document that it crashes — this becomes your safety net
        Assert.Throws<NullReferenceException>(() => processor.CalculateDiscount(null, 100m));
    }
}
```

## Test Data Builders

```csharp
public class OrderBuilder
{
    private string _customerId = "CUST-DEFAULT";
    private readonly List<OrderItem> _items = new List<OrderItem>();
    private DateTime _createdAt = DateTime.UtcNow;

    public OrderBuilder WithCustomer(string customerId)
    {
        _customerId = customerId;
        return this;
    }

    public OrderBuilder WithItem(string productId, int quantity, decimal price)
    {
        _items.Add(new OrderItem(productId, quantity, price));
        return this;
    }

    public OrderBuilder WithCreatedAt(DateTime date)
    {
        _createdAt = date;
        return this;
    }

    public Order Build()
    {
        var order = new Order(_customerId) { CreatedAt = _createdAt };
        foreach (var item in _items)
            order.AddItem(item);
        return order;
    }
}

// Usage in tests
var order = new OrderBuilder()
    .WithCustomer("CUST-123")
    .WithItem("PROD-1", 2, 10.00m)
    .WithItem("PROD-2", 1, 25.00m)
    .Build();
```

## Suggested Coverage Targets (adapt to project policy; not guarantees)

| Code Type | Line Coverage | Branch Coverage |
|---|---|---|
| **New code** | >80% | >70% |
| **Legacy after refactor** | >60% | >50% |
| **Critical paths (payments, auth)** | 100% | 100% |
| **Simple DTOs/mappers** | >50% | Optional |

## Anti-patterns to Avoid in Tests

| Anti-Pattern | Fix |
|---|---|
| Tests depend on database/file system | Use in-memory fakes or LocalDB + rollback |
| Tests call external APIs | Mock HTTP clients or use WireMock |
| One giant test method per class | Split by behavior/scenario |
| Tests share mutable state | Use `[SetUp]` / fresh fixtures per test |
| Assert on exception messages | Assert on exception TYPE, not string content |
| Sleep/Thread.Sleep in tests | Use async/await or deterministic synchronization |
