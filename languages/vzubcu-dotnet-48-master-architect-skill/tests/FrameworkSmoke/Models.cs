using System;
using System.Collections.Generic;
using System.Data.Entity;
using System.Threading;
using System.Threading.Tasks;

public sealed class Customer
{
    public int Id { get; set; }
    public string Name { get; set; }
    public string Email { get; set; }
    public Customer() { }
    public Customer(string name, string email) { Name = name; Email = email; }
    public Customer(int id, string name) { Id = id; Name = name; }
}

public interface ICustomerRepository
{
    Task SaveAsync(Customer customer, CancellationToken ct);
}

public sealed class OrderItem
{
    public int Id { get; set; }
    public string ProductId { get; set; }
    public int Quantity { get; set; }
    public decimal UnitPrice { get; set; }
    public OrderItem() { }
    public OrderItem(string productId, int quantity, decimal unitPrice) { ProductId=productId; Quantity=quantity; UnitPrice=unitPrice; }
}
public sealed class Order
{
    public int Id { get; set; }
    public string CustomerId { get; set; }
    public Customer Customer { get; set; }
    public ICollection<OrderItem> Items { get; set; } = new List<OrderItem>();
    public Order() { }
    public Order(string customerId) { CustomerId = customerId; }
    public Order(CreateOrderRequest request) { Items = new List<OrderItem>(request.Items); }
    public void AddItem(OrderItem item) { Items.Add(item); }
    public decimal TotalAmount { get { return System.Linq.Enumerable.Sum(Items, x => x.Quantity * x.UnitPrice); } }
}
public sealed class MyContext : DbContext
{
    public DbSet<Order> Orders { get; set; }
}

public sealed class CreateOrderRequest
{
    public decimal Amount { get; set; }
    public List<OrderItem> Items { get; set; }
}
public sealed class PaymentRequest
{
    public decimal Amount { get; set; }
    public string Currency { get; set; }
}
public sealed class ProcessResult { }
public interface IPaymentGateway
{
    Task<ProcessResult> ChargeAsync(PaymentRequest request, CancellationToken token);
}
public interface IPaymentGatewayFactory
{
    IPaymentGateway Create(string currency);
}
