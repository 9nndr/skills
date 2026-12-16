# Expected Fixes for Test Application

This document describes the expected fixes for each violation in the test application.

## SQL Procedures (bad_procedures.sql)

### GetCustomerOrders
**Before:**
```sql
CREATE PROCEDURE GetCustomerOrders
    @CustomerID INT
AS
BEGIN
    SELECT * FROM Orders WHERE CustomerID = @CustomerID;
END;
```

**After:**
```sql
CREATE PROCEDURE dbo.GetCustomerOrders
    @CustomerID INT
AS
BEGIN
    SET NOCOUNT ON;
    
    SELECT OrderID, CustomerID, OrderDate, TotalAmount, Status
    FROM dbo.Orders
    WHERE CustomerID = @CustomerID;
END;
```

### SearchProducts
**Before:**
```sql
SET @SQL = N'SELECT * FROM Products WHERE ProductName LIKE ''%' + @SearchTerm + '%''';
EXEC(@SQL);
```

**After:**
```sql
SET @SQL = N'SELECT ProductID, ProductName, Price, CategoryID
             FROM dbo.Products 
             WHERE ProductName LIKE @SearchPattern';
SET @Params = N'@SearchPattern NVARCHAR(102), @CatName NVARCHAR(50)';
EXEC sp_executesql @SQL, @Params, 
    @SearchPattern = N'%' + @SearchTerm + N'%',
    @CatName = @CategoryName;
```

### UpdateOrderStatuses (Cursor → Set-based)
**Before:**
```sql
DECLARE order_cursor CURSOR FOR ...
WHILE @@FETCH_STATUS = 0
BEGIN
    UPDATE Orders SET Status = 'expired' WHERE OrderID = @OrderID;
    ...
END
```

**After:**
```sql
SET NOCOUNT ON;
SET XACT_ABORT ON;

BEGIN TRY
    BEGIN TRANSACTION;
    
    -- Single set-based UPDATE
    UPDATE dbo.Orders 
    SET Status = 'expired', 
        LastModified = GETDATE()
    WHERE Status = 'pending'
      AND OrderDate < DATEADD(DAY, -30, GETDATE());
    
    -- Single set-based INSERT using OUTPUT
    INSERT INTO dbo.OrderHistory (OrderID, OldStatus, NewStatus, ChangedDate)
    SELECT OrderID, 'pending', 'expired', GETDATE()
    FROM dbo.Orders
    WHERE Status = 'expired'
      AND LastModified = CAST(GETDATE() AS DATE);
    
    COMMIT TRANSACTION;
END TRY
BEGIN CATCH
    IF @@TRANCOUNT > 0 ROLLBACK TRANSACTION;
    THROW;
END CATCH
```

## Python Application (bad_app.py)

### SQL Injection Fix
**Before:**
```python
query = f"SELECT * FROM Users WHERE UserID = {user_id}"
cursor.execute(query)
```

**After:**
```python
query = "SELECT UserID, Name, Email FROM Users WHERE UserID = ?"
cursor.execute(query, (user_id,))
```

### Connection Pooling Fix
**Before:**
```python
def get_user_by_id(user_id):
    conn = pyodbc.connect(CONNECTION_STRING)
    ...
```

**After:**
```python
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    CONNECTION_STRING,
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20,
    pool_recycle=1800,
    pool_pre_ping=True
)

def get_user_by_id(user_id: int) -> Optional[User]:
    with engine.connect() as conn:
        result = conn.execute(
            text("SELECT UserID, Name, Email FROM Users WHERE UserID = :user_id"),
            {"user_id": user_id}
        )
        return result.fetchone()
```

## Node.js Application (bad_app.js)

### Connection Pool Fix
**Before:**
```javascript
async function getUserById(userId) {
    const pool = await sql.connect(config);  // New pool each time!
    ...
}
```

**After:**
```javascript
// Create pool once at startup
const poolPromise = new sql.ConnectionPool(config).connect();

async function getUserById(userId) {
    const pool = await poolPromise;
    const result = await pool.request()
        .input('userId', sql.Int, userId)
        .query('SELECT UserID, Name, Email FROM Users WHERE UserID = @userId');
    return result.recordset[0];
}
```

### Parameterized Query Fix
**Before:**
```javascript
.query(`SELECT * FROM Users WHERE UserID = ${userId}`)
```

**After:**
```javascript
.input('userId', sql.Int, userId)
.query('SELECT UserID, Name, Email FROM Users WHERE UserID = @userId')
```

## C# Application (BadApp.cs)

### Parameterized Query Fix
**Before:**
```csharp
command.CommandText = "SELECT * FROM Users WHERE UserID = " + userId;
```

**After:**
```csharp
command.CommandText = "SELECT UserID, Name, Email FROM Users WHERE UserID = @UserId";
command.Parameters.Add("@UserId", SqlDbType.Int).Value = int.Parse(userId);
```

### Connection Pooling Fix
**Before:**
```csharp
private const string ConnectionString = "...;Pooling=false;";
```

**After:**
```csharp
private const string ConnectionString = 
    "Server=...;Database=...;Encrypt=True;" +
    "Pooling=True;Min Pool Size=5;Max Pool Size=100;";
```

### Transaction Handling Fix
**Before:**
```csharp
// No transaction
insertOrderCommand.ExecuteNonQuery();
insertDetailsCommand.ExecuteNonQuery();
updateStockCommand.ExecuteNonQuery();
```

**After:**
```csharp
using var transaction = connection.BeginTransaction();
try
{
    insertOrderCommand.Transaction = transaction;
    insertDetailsCommand.Transaction = transaction;
    updateStockCommand.Transaction = transaction;
    
    // ... execute commands ...
    
    transaction.Commit();
}
catch
{
    transaction.Rollback();
    throw;
}
```

## Validation Criteria

For each fix, validate:
1. ✅ SQL injection vulnerability removed
2. ✅ Parameterized queries used
3. ✅ Explicit column lists (no SELECT *)
4. ✅ Connection pooling implemented
5. ✅ Retry logic for transient failures
6. ✅ Proper error handling
7. ✅ Transaction management where needed
8. ✅ SET NOCOUNT ON in stored procedures
9. ✅ Schema-qualified object names
10. ✅ SARGable predicates
