using System;
using System.Collections.Generic;
using System.Data.Entity;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

// Small synthetic domain to compile and exercise the documented snippets.
public interface IOrderRepository
{
    Task<Order> GetByIdAsync(int id, CancellationToken ct);
    Task<IReadOnlyList<Order>> GetByCustomerAsync(string customerId, CancellationToken ct);
    Task AddAsync(Order order, CancellationToken ct);
}
public interface IRecentOrders { Task<IReadOnlyList<Order>> GetRecentAsync(CancellationToken ct); }
public interface IMetrics { Task<int> GetCurrentAsync(CancellationToken ct); }
public interface IAlerts { Task<IReadOnlyList<string>> GetActiveAsync(CancellationToken ct); }
public interface ICustomers { Task<Customer> GetAsync(string customerId, CancellationToken ct); }
public interface IOrderItems { Task<IReadOnlyList<OrderItem>> GetByOrderAsync(int orderId, CancellationToken ct); }

public sealed class DashboardData
{
    public IReadOnlyList<Order> Orders { get; }
    public int Metrics { get; }
    public IReadOnlyList<string> Alerts { get; }
    public DashboardData(IReadOnlyList<Order> Orders, int Metrics, IReadOnlyList<string> Alerts)
    { this.Orders=Orders; this.Metrics=Metrics; this.Alerts=Alerts; }
}
public sealed class OrderDetails
{
    public Order Order { get; }
    public Customer Customer { get; }
    public IReadOnlyList<OrderItem> Items { get; }
    public OrderDetails(Order order, Customer customer, IReadOnlyList<OrderItem> items)
    { Order=order; Customer=customer; Items=items; }
}
public sealed class NotFoundException : Exception { public NotFoundException(string message) : base(message) { } }
public interface ILogger { void Warning(string message); }
public sealed class OrderService
{
    private readonly IOrderRepository _repository;
    private readonly ILogger _logger;
    public OrderService(IOrderRepository repository, ILogger logger) { _repository=repository; _logger=logger; }
    public async Task<Order> GetOrderAsync(int id,CancellationToken ct)
    {
        var order=await _repository.GetByIdAsync(id,ct).ConfigureAwait(false);
        if (order==null) { _logger.Warning("Order not found"); throw new NotFoundException("Order not found"); }
        return order;
    }
    public Task<IReadOnlyList<Order>> GetOrdersByCustomerAsync(string id,CancellationToken ct)
    { return _repository.GetByCustomerAsync(id,ct); }
}
public sealed class AppDbContext : DbContext
{
    static AppDbContext() { Database.SetInitializer<AppDbContext>(null); }
    public AppDbContext(string connectionString) : base(connectionString) { }
    public DbSet<Order> Orders { get; set; }
}
public sealed class SqlOrderRepository : IOrderRepository
{
    private readonly AppDbContext _db;
    public SqlOrderRepository(AppDbContext db) { _db=db; }
    public Task<Order> GetByIdAsync(int id,CancellationToken ct)
    { return _db.Orders.AsNoTracking().Include(o=>o.Items).FirstOrDefaultAsync(o=>o.Id==id,ct); }
    public async Task<IReadOnlyList<Order>> GetByCustomerAsync(string id,CancellationToken ct)
    { return await _db.Orders.AsNoTracking().Where(o=>o.CustomerId==id).ToListAsync(ct).ConfigureAwait(false); }
    public Task AddAsync(Order order,CancellationToken ct)
    { ct.ThrowIfCancellationRequested(); _db.Orders.Add(order); return Task.CompletedTask; }
}
// Intentionally mirrors synthetic legacy behavior; not a recommendation for new code.
public sealed class LegacyOrderProcessor
{
    public decimal CalculateDiscount(string customerType,decimal amount)
    {
        switch(customerType.ToUpperInvariant())
        {
            case "VIP": return amount*0.20m;
            case "REGULAR": return amount*0.05m;
            default: return 0m;
        }
    }
}
