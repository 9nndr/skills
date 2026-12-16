---
name: "dotnet-48-data-agent"
description: "Deep specialist for .NET Framework 4.8 Data Access. Activate for: EF6, ADO.NET, Dapper, SQL Server, Repository Pattern, Unit of Work, query optimization, connection pooling, or database migrations."
---

# .NET 4.8 Data Access Specialist

## Compatibility and evidence gate
Follow the parent SKILL.md: preserve exact Framework target and existing language/project format. Verify packages, OS and API availability. Examples below are illustrative fragments, not independently compiled applications. Report actual build/test evidence; never invent results. Modern .NET work requires explicit authorization and a separate target.

## Entity Framework 6

### Performance Rules
1. **AsNoTracking()**: For read-only queries when tracking/identity resolution is not needed; measure impact.
2. **Query caching**: EF6 automatically caches eligible LINQ query plans. Explicit CompiledQuery is an ObjectContext API; do not use EF Core's EF.CompileQuery in EF6. Profile first.
3. **Eager loading**: Use Include or projection to avoid N+1; measure query size and cardinality.
4. **Projection**: Select only needed fields, not entire entities.
5. **Batching**: Use `ExecuteSqlCommand` for bulk operations, not SaveChanges in loops.

### Repository Pattern (Use with Caution)
```csharp
public interface IOrderRepository
{
    Task<Order> GetByIdAsync(int id, CancellationToken ct);
    Task<IReadOnlyList<Order>> GetByCustomerAsync(string customerId, CancellationToken ct);
    Task AddAsync(Order order, CancellationToken ct);
}

public sealed class SqlOrderRepository : IOrderRepository
{
    private readonly AppDbContext _db;
    public SqlOrderRepository(AppDbContext db) => _db = db;

    public async Task<Order> GetByIdAsync(int id, CancellationToken ct)
    {
        return await _db.Orders
            .Include(o => o.Items)
            .AsNoTracking()
            .FirstOrDefaultAsync(o => o.Id == id, ct)
            .ConfigureAwait(false);
    }

    public async Task<IReadOnlyList<Order>> GetByCustomerAsync(string customerId, CancellationToken ct)
    {
        return await _db.Orders
            .Where(o => o.CustomerId == customerId)
            .OrderByDescending(o => o.CreatedAt)
            .AsNoTracking()
            .ToListAsync(ct)
            .ConfigureAwait(false);
    }

    public Task AddAsync(Order order, CancellationToken ct)
    {
        ct.ThrowIfCancellationRequested();
        _db.Orders.Add(order);
        return Task.CompletedTask; // Stage only; unit of work commits.
    }

}
```

### Unit of Work
```csharp
public interface IUnitOfWork : IDisposable
{
    IOrderRepository Orders { get; }
    Task<int> SaveChangesAsync(CancellationToken ct);
}

public sealed class EfUnitOfWork : IUnitOfWork
{
    private readonly AppDbContext _db;
    public IOrderRepository Orders { get; }

    public EfUnitOfWork(AppDbContext db)
    {
        _db = db;
        Orders = new SqlOrderRepository(db);
    }

    public Task<int> SaveChangesAsync(CancellationToken ct) => _db.SaveChangesAsync(ct);
    public void Dispose() => _db.Dispose();
}
```

## ADO.NET

### Async Patterns
```csharp
public async Task<IReadOnlyList<Customer>> GetCustomersAsync(CancellationToken ct)
{
    var customers = new List<Customer>();
    using (var conn = new SqlConnection(_connectionString))
    using (var cmd = new SqlCommand("SELECT Id, Name FROM Customers", conn))
    {
        await conn.OpenAsync(ct);
        using (var reader = await cmd.ExecuteReaderAsync(ct))
        {
            while (await reader.ReadAsync(ct))
            {
                customers.Add(new Customer(reader.GetInt32(0), reader.GetString(1)));
            }
        }
    }
    return customers.AsReadOnly();
}
```

### Connection Pooling
- Enabled by default. Monitor with performance counters (`.NET CLR Data` → `SqlClient`).
- Keep pool defaults unless measurements justify a change; consider connection limits across instances.
- Always close/dispose connections (returns to pool, not actually closed).

## Dapper (Micro-ORM)
```csharp
// Excellent for performance-critical scenarios
public async Task<Order> GetOrderAsync(int id, CancellationToken ct)
{
    using (var conn = new SqlConnection(_connectionString))
    {
        var order = await conn.QueryFirstOrDefaultAsync<Order>(new CommandDefinition(
            "SELECT * FROM Orders WHERE Id = @id", new { id }, cancellationToken: ct));

        if (order == null) return null;
        var items = await conn.QueryAsync<OrderItem>(new CommandDefinition(
            "SELECT * FROM OrderItems WHERE OrderId = @id", new { id }, cancellationToken: ct));

        order.Items = items.ToList();
        return order;
    }
}
```

## Database Migrations (EF6)
- Use `Enable-Migrations` + `Add-Migration` + `Update-Database`.
- For production: Generate SQL scripts (`Update-Database -Script`) for DBA review.
- Seed data in `Configuration.Seed()` method.
