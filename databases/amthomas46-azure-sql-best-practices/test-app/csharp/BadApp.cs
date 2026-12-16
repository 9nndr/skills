/**
 * BadApp.cs - C# Application with INTENTIONAL Azure SQL Best Practice Violations
 * 
 * This file demonstrates common mistakes in .NET applications connecting to Azure SQL.
 * Use this to test the skill's ability to identify and fix these issues.
 * 
 * Violations:
 * 🔴 CRITICAL: SQL injection vulnerabilities
 * 🔴 CRITICAL: No parameterized queries
 * 🟡 HIGH: Connection pooling disabled
 * 🟡 HIGH: No retry logic for transient failures
 * 🔵 MEDIUM: No proper disposal of resources
 * 🔵 MEDIUM: Credentials in code
 */

using System;
using System.Data;
using System.Data.SqlClient;
using System.Collections.Generic;
using System.Threading.Tasks;

namespace BadApp
{
    public class DatabaseService
    {
        // 🔵 MEDIUM: Hardcoded credentials (should use Azure Key Vault or config)
        // 🟡 HIGH: Pooling disabled - terrible for performance!
        private const string ConnectionString = 
            "Server=myserver.database.windows.net;Database=mydb;User Id=admin;Password=Password123!;Encrypt=True;Pooling=false;";

        /// <summary>
        /// 🔴 CRITICAL: SQL Injection vulnerability - string concatenation
        /// 🔵 MEDIUM: SELECT * instead of explicit columns
        /// </summary>
        public DataRow GetUserById(string userId)
        {
            // ❌ BAD: Creating connection without 'using'
            SqlConnection connection = new SqlConnection(ConnectionString);
            connection.Open();

            SqlCommand command = new SqlCommand();
            command.Connection = connection;

            // ❌ BAD: SQL Injection vulnerable - string concatenation!
            command.CommandText = "SELECT * FROM Users WHERE UserID = " + userId;

            SqlDataAdapter adapter = new SqlDataAdapter(command);
            DataTable table = new DataTable();
            adapter.Fill(table);

            // ❌ BAD: Connection never closed if exception occurs!
            connection.Close();

            return table.Rows.Count > 0 ? table.Rows[0] : null;
        }

        /// <summary>
        /// 🔴 CRITICAL: SQL Injection in LIKE clause
        /// 🟡 HIGH: No async operations
        /// </summary>
        public List<Product> SearchProducts(string searchTerm, string category)
        {
            var products = new List<Product>();
            var connection = new SqlConnection(ConnectionString);

            try
            {
                connection.Open();

                // ❌ BAD: SQL Injection with string concatenation!
                string query = "SELECT * FROM Products WHERE ProductName LIKE '%" + searchTerm + "%'";
                if (!string.IsNullOrEmpty(category))
                {
                    query += " AND Category = '" + category + "'";
                }

                var command = new SqlCommand(query, connection);
                var reader = command.ExecuteReader();  // ❌ Should be async

                while (reader.Read())
                {
                    products.Add(new Product
                    {
                        ProductId = reader.GetInt32(0),
                        Name = reader.GetString(1),
                        Price = reader.GetDecimal(2)
                    });
                }
            }
            finally
            {
                connection.Close();  // At least we close, but 'using' is better
            }

            return products;
        }

        /// <summary>
        /// 🔴 CRITICAL: Multiple SQL Injections
        /// 🟡 HIGH: No transaction handling for related operations
        /// 🟡 HIGH: No retry logic
        /// </summary>
        public int InsertOrder(int customerId, int productId, int quantity)
        {
            using var connection = new SqlConnection(ConnectionString);
            connection.Open();

            // ❌ BAD: No transaction - partial failure possible!
            // ❌ BAD: SQL Injection!
            var insertOrderCommand = new SqlCommand(
                $"INSERT INTO Orders (CustomerID, OrderDate) VALUES ({customerId}, GETDATE())",
                connection);
            insertOrderCommand.ExecuteNonQuery();

            var getIdCommand = new SqlCommand("SELECT @@IDENTITY", connection);
            int orderId = Convert.ToInt32(getIdCommand.ExecuteScalar());

            // ❌ BAD: SQL Injection!
            var insertDetailsCommand = new SqlCommand(
                $"INSERT INTO OrderDetails (OrderID, ProductID, Quantity) VALUES ({orderId}, {productId}, {quantity})",
                connection);
            insertDetailsCommand.ExecuteNonQuery();

            // ❌ BAD: If this fails, order exists but inventory not updated!
            // ❌ BAD: SQL Injection!
            var updateStockCommand = new SqlCommand(
                $"UPDATE Products SET Stock = Stock - {quantity} WHERE ProductID = {productId}",
                connection);
            updateStockCommand.ExecuteNonQuery();

            return orderId;
        }

        /// <summary>
        /// 🟡 HIGH: Loop of individual queries instead of batch
        /// 🔴 CRITICAL: SQL Injection in loop
        /// </summary>
        public void BulkUpdatePrices(Dictionary<int, decimal> priceUpdates)
        {
            using var connection = new SqlConnection(ConnectionString);
            connection.Open();

            // ❌ BAD: Individual UPDATE per item - very slow!
            foreach (var update in priceUpdates)
            {
                // ❌ BAD: SQL Injection in each iteration!
                var command = new SqlCommand(
                    $"UPDATE Products SET Price = {update.Value} WHERE ProductID = {update.Key}",
                    connection);
                command.ExecuteNonQuery();
            }
        }

        /// <summary>
        /// 🔴 CRITICAL: Non-parameterized query
        /// 🔵 MEDIUM: Non-SARGable date filtering
        /// </summary>
        public DataTable GetReportData(int year, int month)
        {
            using var connection = new SqlConnection(ConnectionString);
            connection.Open();

            // ❌ BAD: Non-parameterized AND non-SARGable!
            var command = new SqlCommand(
                $"SELECT * FROM Orders WHERE YEAR(OrderDate) = {year} AND MONTH(OrderDate) = {month}",
                connection);

            var adapter = new SqlDataAdapter(command);
            var table = new DataTable();
            adapter.Fill(table);

            return table;
        }

        /// <summary>
        /// 🔴 CRITICAL: SQL Injection in DELETE - extremely dangerous!
        /// 🔵 MEDIUM: No soft delete, no audit trail
        /// </summary>
        public void DeleteUser(string userId)
        {
            using var connection = new SqlConnection(ConnectionString);
            connection.Open();

            // ❌ BAD: SQL Injection in DELETE!
            var command = new SqlCommand(
                $"DELETE FROM Users WHERE UserID = {userId}",  // Could delete multiple rows!
                connection);
            command.ExecuteNonQuery();
        }

        /// <summary>
        /// 🔴 CRITICAL: Stored procedure call with concatenated parameters
        /// </summary>
        public void CallStoredProc(string customerName, string status)
        {
            using var connection = new SqlConnection(ConnectionString);
            connection.Open();

            // ❌ BAD: Even stored proc calls can be vulnerable!
            var command = new SqlCommand(
                $"EXEC GetCustomersByStatus @CustomerName = '{customerName}', @Status = '{status}'",
                connection);
            command.ExecuteNonQuery();
        }
    }

    /// <summary>
    /// 🟡 HIGH: Repository without dependency injection
    /// 🟡 HIGH: Creates new connections instead of using injected DbContext
    /// </summary>
    public class UserRepository
    {
        private readonly string _connectionString = 
            "Server=myserver.database.windows.net;Database=mydb;User Id=admin;Password=Password123!";

        public List<User> GetAllUsers()
        {
            var users = new List<User>();
            using var connection = new SqlConnection(_connectionString);
            connection.Open();

            // ❌ BAD: SELECT *
            var command = new SqlCommand("SELECT * FROM Users", connection);
            var reader = command.ExecuteReader();

            while (reader.Read())
            {
                users.Add(MapUser(reader));
            }

            return users;
        }

        public User GetUser(int userId)
        {
            using var connection = new SqlConnection(_connectionString);
            connection.Open();

            // ❌ BAD: SQL Injection!
            var command = new SqlCommand(
                $"SELECT * FROM Users WHERE UserID = {userId}",
                connection);
            var reader = command.ExecuteReader();

            return reader.Read() ? MapUser(reader) : null;
        }

        private User MapUser(SqlDataReader reader)
        {
            return new User
            {
                UserId = reader.GetInt32(0),
                Name = reader.GetString(1),
                Email = reader.GetString(2)
            };
        }
    }

    // Model classes
    public class Product
    {
        public int ProductId { get; set; }
        public string Name { get; set; }
        public decimal Price { get; set; }
    }

    public class User
    {
        public int UserId { get; set; }
        public string Name { get; set; }
        public string Email { get; set; }
    }
}
