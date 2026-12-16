"""
bad_app.py - Python Application with INTENTIONAL Azure SQL Best Practice Violations

This file demonstrates common mistakes in Python applications connecting to Azure SQL.
Use this to test the skill's ability to identify and fix these issues.

Violations:
🔴 CRITICAL: SQL injection vulnerabilities
🔴 CRITICAL: No parameterized queries
🟡 HIGH: No connection pooling
🟡 HIGH: No retry logic for transient failures
🟡 HIGH: Synchronous database calls (should be async)
🔵 MEDIUM: Connection not properly closed
🔵 MEDIUM: Credentials in code
"""

import pyodbc
import time

# 🔵 MEDIUM: Hardcoded credentials (should use environment variables or Key Vault)
CONNECTION_STRING = "Driver={ODBC Driver 18 for SQL Server};Server=myserver.database.windows.net;Database=mydb;Uid=admin;Pwd=Password123!;Encrypt=yes;"


def get_user_by_id(user_id):
    """
    🔴 CRITICAL: SQL Injection vulnerability - string formatting
    🟡 HIGH: Creates new connection each call (no pooling)
    🔵 MEDIUM: SELECT * instead of explicit columns
    """
    conn = pyodbc.connect(CONNECTION_STRING)
    cursor = conn.cursor()
    
    # ❌ BAD: SQL Injection vulnerable!
    query = f"SELECT * FROM Users WHERE UserID = {user_id}"
    cursor.execute(query)
    
    result = cursor.fetchone()
    conn.close()
    return result


def search_products(search_term, category):
    """
    🔴 CRITICAL: SQL Injection in LIKE clause
    🟡 HIGH: No connection pooling
    """
    conn = pyodbc.connect(CONNECTION_STRING)
    cursor = conn.cursor()
    
    # ❌ BAD: SQL Injection vulnerable with string concatenation!
    query = "SELECT * FROM Products WHERE ProductName LIKE '%" + search_term + "%'"
    if category:
        query += " AND Category = '" + category + "'"
    
    cursor.execute(query)
    results = cursor.fetchall()
    conn.close()
    return results


def get_user_orders(email):
    """
    🔴 CRITICAL: SQL Injection with f-string
    🔵 MEDIUM: Connection not in try-finally
    """
    conn = pyodbc.connect(CONNECTION_STRING)
    cursor = conn.cursor()
    
    # ❌ BAD: SQL Injection with f-string!
    query = f"""
        SELECT * FROM Orders o
        INNER JOIN Users u ON o.UserID = u.UserID
        WHERE u.Email = '{email}'
    """
    cursor.execute(query)
    
    return cursor.fetchall()
    # Connection never closed if exception occurs!


def insert_order(customer_id, product_id, quantity):
    """
    🟡 HIGH: No retry logic for transient failures
    🔵 MEDIUM: No transaction handling
    """
    conn = pyodbc.connect(CONNECTION_STRING)
    cursor = conn.cursor()
    
    try:
        # No transaction - partial failure possible
        cursor.execute(
            f"INSERT INTO Orders (CustomerID, OrderDate) VALUES ({customer_id}, GETDATE())"
        )
        
        # Get the new order ID - this could fail
        cursor.execute("SELECT @@IDENTITY")
        order_id = cursor.fetchone()[0]
        
        cursor.execute(
            f"INSERT INTO OrderDetails (OrderID, ProductID, Quantity) VALUES ({order_id}, {product_id}, {quantity})"
        )
        
        # Update inventory - this could fail leaving inconsistent state
        cursor.execute(
            f"UPDATE Products SET Stock = Stock - {quantity} WHERE ProductID = {product_id}"
        )
        
        conn.commit()
        return order_id
        
    except Exception as e:
        # No rollback! Partial data may be committed
        print(f"Error: {e}")
        raise
    finally:
        conn.close()


def bulk_update_prices(price_updates):
    """
    🟡 HIGH: Individual queries in loop instead of batch
    🔵 MEDIUM: No progress tracking or error handling per item
    """
    conn = pyodbc.connect(CONNECTION_STRING)
    cursor = conn.cursor()
    
    # ❌ BAD: Individual UPDATE per item - very slow!
    for product_id, new_price in price_updates:
        query = f"UPDATE Products SET Price = {new_price} WHERE ProductID = {product_id}"
        cursor.execute(query)
    
    conn.commit()
    conn.close()


def get_report_data(year, month):
    """
    🔴 CRITICAL: String formatting for parameters
    🔵 MEDIUM: Non-SARGable date filtering
    """
    conn = pyodbc.connect(CONNECTION_STRING)
    cursor = conn.cursor()
    
    # ❌ BAD: String formatting AND non-SARGable query
    query = f"""
        SELECT * FROM Orders
        WHERE YEAR(OrderDate) = {year}
          AND MONTH(OrderDate) = {month}
    """
    cursor.execute(query)
    
    results = cursor.fetchall()
    conn.close()
    return results


class UserRepository:
    """
    🟡 HIGH: Creates new connection for each method call
    Should use connection pooling or dependency injection
    """
    
    def __init__(self):
        # ❌ BAD: Connection string stored in instance
        self.connection_string = CONNECTION_STRING
    
    def get_all_users(self):
        conn = pyodbc.connect(self.connection_string)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Users")  # ❌ SELECT *
        users = cursor.fetchall()
        conn.close()
        return users
    
    def get_user(self, user_id):
        conn = pyodbc.connect(self.connection_string)
        cursor = conn.cursor()
        # ❌ BAD: SQL Injection!
        cursor.execute(f"SELECT * FROM Users WHERE UserID = {user_id}")
        user = cursor.fetchone()
        conn.close()
        return user
    
    def delete_user(self, user_id):
        conn = pyodbc.connect(self.connection_string)
        cursor = conn.cursor()
        # ❌ BAD: SQL Injection in DELETE - extremely dangerous!
        cursor.execute(f"DELETE FROM Users WHERE UserID = {user_id}")
        conn.commit()
        conn.close()


def main():
    """Example usage showing all the problems"""
    
    # These would all be vulnerable to SQL injection:
    user = get_user_by_id("1 OR 1=1")  # Returns all users!
    products = search_products("'; DROP TABLE Products; --", None)  # SQL injection!
    
    repo = UserRepository()
    all_users = repo.get_all_users()  # Fetches all columns, no pagination
    
    # This would cause partial data if it fails:
    insert_order(1, 2, 5)


if __name__ == "__main__":
    main()
