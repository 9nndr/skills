// EF6 DbContext: eligible LINQ query plans are cached automatically.
// Illustrative class member; MyContext and Order are application types.
// Requires System.Linq and System.Data.Entity. Measure before optimizing.
// EF.CompileQuery is EF Core, not EF6. Explicit EF6 CompiledQuery targets ObjectContext.
public Order GetOrderById(int id)
{
    using (var ctx = new MyContext())
    {
        return ctx.Orders.AsNoTracking()
            .Include(o => o.Items)
            .Include(o => o.Customer)
            .FirstOrDefault(o => o.Id == id);
    }
}
