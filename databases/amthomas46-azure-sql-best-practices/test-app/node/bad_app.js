/**
 * bad_app.js - Node.js Application with INTENTIONAL Azure SQL Best Practice Violations
 * 
 * This file demonstrates common mistakes in Node.js applications connecting to Azure SQL.
 * Use this to test the skill's ability to identify and fix these issues.
 * 
 * Violations:
 * 🔴 CRITICAL: SQL injection vulnerabilities
 * 🔴 CRITICAL: No parameterized queries
 * 🟡 HIGH: No connection pooling (creates new pool per request)
 * 🟡 HIGH: No retry logic for transient failures
 * 🔵 MEDIUM: Credentials in code
 * 🔵 MEDIUM: No proper error handling
 */

const sql = require('mssql');

// 🔵 MEDIUM: Hardcoded credentials (should use environment variables or Key Vault)
const config = {
    server: 'myserver.database.windows.net',
    database: 'mydb',
    user: 'admin',
    password: 'Password123!',
    options: {
        encrypt: true,
        trustServerCertificate: false
    }
};


/**
 * 🔴 CRITICAL: SQL Injection vulnerability - string interpolation
 * 🟡 HIGH: Creates new pool per call (no connection pooling)
 * 🔵 MEDIUM: SELECT * instead of explicit columns
 */
async function getUserById(userId) {
    // ❌ BAD: Creates new pool each time!
    const pool = await sql.connect(config);
    
    // ❌ BAD: SQL Injection vulnerable with template literal!
    const result = await pool.request()
        .query(`SELECT * FROM Users WHERE UserID = ${userId}`);
    
    pool.close();
    return result.recordset[0];
}


/**
 * 🔴 CRITICAL: SQL Injection in LIKE clause
 * 🟡 HIGH: New connection per request
 */
async function searchProducts(searchTerm, category) {
    const pool = await sql.connect(config);
    
    // ❌ BAD: SQL Injection with string concatenation!
    let query = `SELECT * FROM Products WHERE ProductName LIKE '%${searchTerm}%'`;
    if (category) {
        query += ` AND Category = '${category}'`;
    }
    
    const result = await pool.request().query(query);
    pool.close();
    return result.recordset;
}


/**
 * 🔴 CRITICAL: SQL Injection with user input directly in query
 * 🔵 MEDIUM: No input validation
 */
async function getUserOrders(email) {
    const pool = await sql.connect(config);
    
    // ❌ BAD: Direct user input in query!
    const result = await pool.request()
        .query(`
            SELECT * FROM Orders o
            INNER JOIN Users u ON o.UserID = u.UserID
            WHERE u.Email = '${email}'
        `);
    
    // ❌ BAD: Pool never closed if error occurs
    return result.recordset;
}


/**
 * 🟡 HIGH: No retry logic for transient failures
 * 🔵 MEDIUM: No transaction handling for multiple operations
 */
async function insertOrder(customerId, productId, quantity) {
    const pool = await sql.connect(config);
    
    try {
        // ❌ BAD: No transaction - partial failure possible
        // ❌ BAD: SQL Injection
        await pool.request().query(
            `INSERT INTO Orders (CustomerID, OrderDate) VALUES (${customerId}, GETDATE())`
        );
        
        const orderIdResult = await pool.request().query('SELECT @@IDENTITY AS OrderID');
        const orderId = orderIdResult.recordset[0].OrderID;
        
        await pool.request().query(
            `INSERT INTO OrderDetails (OrderID, ProductID, Quantity) VALUES (${orderId}, ${productId}, ${quantity})`
        );
        
        // ❌ BAD: If this fails, order and details exist but inventory not updated
        await pool.request().query(
            `UPDATE Products SET Stock = Stock - ${quantity} WHERE ProductID = ${productId}`
        );
        
        return orderId;
        
    } catch (error) {
        // No rollback! Partial data committed
        console.error('Error:', error);
        throw error;
    } finally {
        pool.close();
    }
}


/**
 * 🟡 HIGH: Individual queries in loop instead of batch
 * 🔴 CRITICAL: SQL Injection in loop
 */
async function bulkUpdatePrices(priceUpdates) {
    const pool = await sql.connect(config);
    
    // ❌ BAD: Individual UPDATE per item - very slow!
    for (const { productId, newPrice } of priceUpdates) {
        // ❌ BAD: SQL Injection in each iteration!
        await pool.request().query(
            `UPDATE Products SET Price = ${newPrice} WHERE ProductID = ${productId}`
        );
    }
    
    pool.close();
}


/**
 * 🔴 CRITICAL: Non-parameterized dynamic SQL
 * 🔵 MEDIUM: Non-SARGable date filtering
 */
async function getReportData(year, month) {
    const pool = await sql.connect(config);
    
    // ❌ BAD: String interpolation AND non-SARGable query
    const result = await pool.request()
        .query(`
            SELECT * FROM Orders
            WHERE YEAR(OrderDate) = ${year}
              AND MONTH(OrderDate) = ${month}
        `);
    
    pool.close();
    return result.recordset;
}


/**
 * Express.js route handlers with vulnerabilities
 */
const express = require('express');
const app = express();

// 🔴 CRITICAL: SQL Injection through URL parameter
app.get('/api/users/:id', async (req, res) => {
    try {
        // ❌ BAD: URL param directly in SQL!
        const user = await getUserById(req.params.id);
        res.json(user);
    } catch (error) {
        // ❌ BAD: Exposing internal error to client
        res.status(500).json({ error: error.message });
    }
});

// 🔴 CRITICAL: SQL Injection through query string
app.get('/api/products/search', async (req, res) => {
    const { term, category } = req.query;
    
    // ❌ BAD: Query params directly used in SQL!
    const products = await searchProducts(term, category);
    res.json(products);
});

// 🔴 CRITICAL: SQL Injection through request body
app.post('/api/orders', async (req, res) => {
    const { customerId, productId, quantity } = req.body;
    
    // ❌ BAD: No validation, body params in SQL!
    const orderId = await insertOrder(customerId, productId, quantity);
    res.json({ orderId });
});

// 🔵 MEDIUM: DELETE without proper authorization check
app.delete('/api/users/:id', async (req, res) => {
    const pool = await sql.connect(config);
    
    // ❌ BAD: SQL Injection AND no auth check!
    await pool.request().query(`DELETE FROM Users WHERE UserID = ${req.params.id}`);
    
    pool.close();
    res.status(204).send();
});


/**
 * UserRepository class with issues
 * 🟡 HIGH: Creates new connection for each method call
 */
class UserRepository {
    constructor() {
        // ❌ BAD: Config stored in instance with password
        this.config = config;
    }
    
    async getAllUsers() {
        const pool = await sql.connect(this.config);
        const result = await pool.request()
            .query('SELECT * FROM Users');  // ❌ SELECT *
        pool.close();
        return result.recordset;
    }
    
    async getUser(userId) {
        const pool = await sql.connect(this.config);
        // ❌ BAD: SQL Injection!
        const result = await pool.request()
            .query(`SELECT * FROM Users WHERE UserID = ${userId}`);
        pool.close();
        return result.recordset[0];
    }
    
    async deleteUser(userId) {
        const pool = await sql.connect(this.config);
        // ❌ BAD: SQL Injection in DELETE - extremely dangerous!
        await pool.request()
            .query(`DELETE FROM Users WHERE UserID = ${userId}`);
        pool.close();
    }
}


module.exports = {
    getUserById,
    searchProducts,
    getUserOrders,
    insertOrder,
    bulkUpdatePrices,
    getReportData,
    UserRepository
};
