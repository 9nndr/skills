// Async Composition Patterns for .NET 4.8

// Parallel independent operations only; never share a DbContext across tasks.
public async Task<DashboardData> LoadDashboardAsync(CancellationToken ct)
{
    var ordersTask = _orderService.GetRecentAsync(ct);
    var metricsTask = _metricsService.GetCurrentAsync(ct);
    var alertsTask = _alertService.GetActiveAsync(ct);

    await Task.WhenAll(ordersTask, metricsTask, alertsTask);

    return new DashboardData(
        Orders: await ordersTask,
        Metrics: await metricsTask,
        Alerts: await alertsTask);
}

// Sequential with error handling
public async Task<OrderDetails> GetOrderDetailsAsync(int orderId, CancellationToken ct)
{
    var order = await _orderRepository.GetByIdAsync(orderId, ct).ConfigureAwait(false);
    if (order == null)
        throw new NotFoundException($"Order {orderId} not found");

    var customer = await _customerService.GetAsync(order.CustomerId, ct).ConfigureAwait(false);
    var items = await _itemRepository.GetByOrderAsync(orderId, ct).ConfigureAwait(false);

    return new OrderDetails(order, customer, items);
}

// Library code: ConfigureAwait(false) when no captured context is required.
public async Task<IReadOnlyList<Order>> GetCustomerOrdersAsync(string customerId, CancellationToken ct)
{
    return await _db.Orders
        .Where(o => o.CustomerId == customerId)
        .AsNoTracking()
        .ToListAsync(ct)
        .ConfigureAwait(false);
}
