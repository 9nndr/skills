using System;
using System.Data.SqlClient;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using System.Transactions;
using NUnit.Framework;

// EF6 integration fragment; provision a dedicated empty test DB/schema first.
// Ensure all operations enlist in the transaction; use isolated data.
[TestFixture]
[Category("Integration")]
public class OrderRepositoryIntegrationTests
{
    private AppDbContext _db;
    private SqlOrderRepository _repository;
    private TransactionScope _transaction;

    [SetUp]
    public void SetUp()
    {
        // Opt-in only: dedicated, pre-provisioned disposable LocalDB test schema.
        var connection = Environment.GetEnvironmentVariable("DOTNET48_TEST_DB");
        if (string.IsNullOrWhiteSpace(connection)) Assert.Ignore("Set DOTNET48_TEST_DB for an isolated LocalDB fixture.");
        var cs = new SqlConnectionStringBuilder(connection);
        if (!cs.DataSource.StartsWith("(localdb)\\", StringComparison.OrdinalIgnoreCase)
            || !cs.InitialCatalog.StartsWith("DotNet48SkillTest_", StringComparison.Ordinal)
            || !cs.IntegratedSecurity || !string.IsNullOrEmpty(cs.AttachDBFilename)
            || !string.IsNullOrEmpty(cs.FailoverPartner) || !cs.Enlist)
            throw new InvalidOperationException("Only a dedicated enlisted LocalDB test database is allowed.");
        _db = new AppDbContext(cs.ConnectionString);
        _repository = new SqlOrderRepository(_db);
        _transaction = new TransactionScope(
            TransactionScopeOption.Required,
            new TransactionOptions { IsolationLevel = IsolationLevel.ReadCommitted },
            TransactionScopeAsyncFlowOption.Enabled);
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
        order.AddItem(new OrderItem("PROD-2", 1, 25.00m));

        await _repository.AddAsync(order, CancellationToken.None);
        await _db.SaveChangesAsync();

        var saved = await _repository.GetByIdAsync(order.Id, CancellationToken.None);
        Assert.That(saved, Is.Not.Null);
        Assert.That(saved.CustomerId, Is.EqualTo("CUST-001"));
        Assert.That(saved.Items, Has.Count.EqualTo(2));
        Assert.That(saved.TotalAmount, Is.EqualTo(45.00m));
    }

    [Test]
    public async Task GetByCustomerAsync_ReturnsOnlyMatchingOrders()
    {
        var order1 = new Order("CUST-A");
        var order2 = new Order("CUST-B");
        var order3 = new Order("CUST-A");

        await _repository.AddAsync(order1, CancellationToken.None);
        await _repository.AddAsync(order2, CancellationToken.None);
        await _repository.AddAsync(order3, CancellationToken.None);
        await _db.SaveChangesAsync();

        var results = await _repository.GetByCustomerAsync("CUST-A", CancellationToken.None);

        Assert.That(results, Has.Count.EqualTo(2));
        Assert.That(results.All(o => o.CustomerId == "CUST-A"), Is.True);
    }
}
