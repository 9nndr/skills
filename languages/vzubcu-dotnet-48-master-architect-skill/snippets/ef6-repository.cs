using System;
using System.Collections.Generic;
using System.Data.Entity;
using System.Linq;
using System.Linq.Expressions;
using System.Threading;
using System.Threading.Tasks;

// EF6 Generic Repository with Caution
public interface IRepository<T> where T : class
{
    Task<T> GetByIdAsync(int id, CancellationToken ct);
    Task<IReadOnlyList<T>> FindAsync(Expression<Func<T, bool>> predicate, CancellationToken ct);
    void Add(T entity);
    void Remove(T entity);
}

public sealed class EfRepository<T> : IRepository<T> where T : class
{
    private readonly DbContext _context;
    public EfRepository(DbContext context) => _context = context;

    public async Task<T> GetByIdAsync(int id, CancellationToken ct)
    {
        return await _context.Set<T>().FindAsync(ct, id);
    }

    public async Task<IReadOnlyList<T>> FindAsync(Expression<Func<T, bool>> predicate, CancellationToken ct)
    {
        return await _context.Set<T>()
            .Where(predicate)
            .AsNoTracking()
            .ToListAsync(ct)
            .ConfigureAwait(false);
    }

    // Stage changes; the owning unit of work commits once.
    public void Add(T entity) { _context.Set<T>().Add(entity); }

    public void Remove(T entity) { _context.Set<T>().Remove(entity); }
}
