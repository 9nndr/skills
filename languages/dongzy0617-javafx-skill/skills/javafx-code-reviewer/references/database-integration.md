# 数据库集成审查标准（Database Integration Review Standards）

本文档定义 `javafx-code-reviewer` 中"数据库访问安全"维度（维度 7）的审查标准。它规范 JavaFX 桌面应用中的 SQL 注入防护、连接池管理、事务处理、ORM 实体映射与数据库资源清理。默认严重度基线：重要。

本文档交叉引用 `javafx-architect` 在 `references/database-design.md` 中定义的数据库模式，以及 `architecture-handoff.json` 的 `database_schema` 部分。

---

## 检查项 1：SQL 注入防护（SQL Injection Prevention）

**聚焦**：所有数据库查询是否使用参数化语句（PreparedStatement / 命名参数），是否未通过用户输入拼接 SQL。

**通过标准**：
- 所有 SQL 查询使用带 `?` 占位符的 `PreparedStatement`，或 MyBatis `#{param}` 命名参数
- 不针对包含用户输入的查询使用 `Statement`（不含 "Prepared"）
- SQL 构建中不使用字符串拼接（`"SELECT ... WHERE name = '" + userInput + "'"`）
- 动态表名或列名（无法参数化）通过白名单校验
- 带动态列名的 `ORDER BY` 子句使用白名单校验，而非直接使用用户输入

**常见违规**：
```java
// CRITICAL: String concatenation — SQL injection
String sql = "SELECT * FROM user WHERE username = '" + username + "'";
Statement stmt = conn.createStatement();
ResultSet rs = stmt.executeQuery(sql);

// Pass: Parameterized query
String sql = "SELECT * FROM user WHERE username = ?";
PreparedStatement stmt = conn.prepareStatement(sql);
stmt.setString(1, username);
ResultSet rs = stmt.executeQuery(sql);

// Pass: MyBatis named parameter
// Mapper XML: SELECT * FROM user WHERE username = #{username}

// CRITICAL: Dynamic column name without whitelist
String sql = "SELECT * FROM user ORDER BY " + sortColumn; // injection if sortColumn is user input

// Pass: Dynamic column name with whitelist
List<String> allowedColumns = List.of("username", "email", "created_at");
if (!allowedColumns.contains(sortColumn)) {
    throw new IllegalArgumentException("Invalid sort column");
}
String sql = "SELECT * FROM user ORDER BY " + sortColumn;
```

**严重度指引**：
- SQL 中使用用户输入拼接 → 严重（直接 SQL 注入）
- 对用户输入使用 `Statement` → 严重
- 动态列/表名无白名单 → 重要
- 非用户输入 SQL 中的字符串拼接（如硬编码常量）→ 次要

---

## 检查项 2：连接池管理（Connection Pool Management）

**聚焦**：数据库连接是否从连接池获取（而非临时创建），并在使用后正确关闭。

**通过标准**：
- 已配置连接池（HikariCP、c3p0 或 Spring 管理的 DataSource）
- 生产代码中无 `DriverManager.getConnection()` 调用（仅在测试工具中可接受）
- 从池中获取的连接始终归还（关闭）——通过 try-with-resources 或 try-finally 验证
- 连接池配置合理（最大池大小、空闲超时、泄漏检测）

**常见违规**：
```java
// CRITICAL: Ad-hoc connection creation (bypasses pool)
Connection conn = DriverManager.getConnection(url, user, pass);
// ... use connection ...
// Missing close — connection leak!

// Pass: Try-with-resources ensures auto-close
try (Connection conn = dataSource.getConnection();
     PreparedStatement stmt = conn.prepareStatement(sql)) {
    stmt.setString(1, username);
    try (ResultSet rs = stmt.executeQuery()) {
        // process result
    }
}

// Major: Connection obtained but not in try-with-resources
Connection conn = dataSource.getConnection();
PreparedStatement stmt = conn.prepareStatement(sql);
// ... if exception thrown here, conn is never closed ...
stmt.close();
conn.close();

// Pass: Try-finally fallback (when try-with-resources is not possible)
Connection conn = null;
try {
    conn = dataSource.getConnection();
    // ... use connection ...
} finally {
    if (conn != null) {
        try { conn.close(); } catch (SQLException ignored) {}
    }
}
```

**JavaFX 桌面应用的 HikariCP 配置**：
```yaml
# application.yml
spring:
  datasource:
    hikari:
      maximum-pool-size: 5        # Desktop apps: small pool (3-10)
      minimum-idle: 1             # Keep 1 idle connection
      idle-timeout: 300000        # 5 min idle timeout
      connection-timeout: 30000   # 30s connection timeout
      max-lifetime: 1800000       # 30 min max connection lifetime
      leak-detection-threshold: 60000  # 1 min leak detection
```

> **桌面应用说明**：桌面应用的连接池应较小（最大 3-10 个连接）。与处理数百个并发请求的 Web 服务器不同，桌面应用通常同时只有 1-2 个活动数据库会话。过度扩大池会浪费内存，且若同一台机器上运行多个应用实例，可能耗尽数据库连接。

**严重度指引**：
- 生产代码中使用 `DriverManager.getConnection()` → 重要
- 连接未关闭（泄漏）→ 严重
- 连接已关闭但未使用 try-with-resources → 次要（有风险但可用）
- 桌面应用池大小 > 20 → 次要（浪费但无危险）

---

## 检查项 3：事务管理（Transaction Management）

**聚焦**：必须原子的数据库操作是否包裹在事务中，事务是否正确提交或回滚。

**通过标准**：
- 必须原子的多语句操作包裹在事务中
- 操作成功后显式提交事务
- 异常时回滚事务
- 多语句事务禁用自动提交（`conn.setAutoCommit(false)`）
- 事务范围最小化（不在事务内包含非数据库操作）

**常见违规**：
```java
// CRITICAL: Multi-statement operation without transaction
public void createOrder(Order order, List<OrderItem> items) {
    orderDao.insert(order);
    for (OrderItem item : items) {
        itemDao.insert(item);  // If this fails, order is created without items
    }
}

// Pass: Transaction wrapping
public void createOrder(Order order, List<OrderItem> items) {
    try (Connection conn = dataSource.getConnection()) {
        conn.setAutoCommit(false);
        try {
            orderDao.insert(conn, order);
            for (OrderItem item : items) {
                itemDao.insert(conn, item);
            }
            conn.commit();
        } catch (SQLException e) {
            conn.rollback();
            throw new DataAccessException("Failed to create order", e);
        }
    }
}

// Pass: Spring @Transactional annotation (if using Spring)
@Transactional
public void createOrder(Order order, List<OrderItem> items) {
    orderDao.insert(order);
    for (OrderItem item : items) {
        itemDao.insert(item);
    }
}

// Major: Transaction includes non-DB operations
@Transactional
public void createOrder(Order order, List<OrderItem> items) {
    orderDao.insert(order);
    for (OrderItem item : items) {
        itemDao.insert(item);
    }
    // Non-DB operation inside transaction — holds DB connection unnecessarily
    sendNotificationEmail(order.getUserEmail());  // Move outside transaction!
    exportOrderPdf(order);                         // Move outside transaction!
}
```

**严重度指引**：
- 无事务的多语句写入 → 严重（数据不一致）
- 异常时事务未回滚 → 严重
- 事务内包含非数据库操作 → 重要（连接持有过久）
- 不必要的只读操作放入事务 → 次要

---

## 检查项 4：ORM 实体映射校验（ORM Entity Mapping Verification）

**聚焦**：ORM 实体（JPA/Hibernate 或 MyBatis mapper）是否正确匹配 `architecture-handoff.json` 的 `database_schema` 部分中定义的数据库模式。

**通过标准**：
- 实体表名与模式表名匹配（`@Table(name = "user")` 匹配 `user` 表）
- 实体字段名映射到正确的列（通过 `@Column` 或 MyBatis `resultMap`）
- 实体字段类型与模式列类型匹配（`String` ↔ `VARCHAR`、`Long` ↔ `BIGINT`、`BigDecimal` ↔ `DECIMAL`）
- 可空列映射到可空实体字段（使用对象包装类型，而非基本类型：用 `Integer` 而非 `int`）
- 外键关系正确注解（`@ManyToOne`、`@OneToMany`、`@JoinColumn`）
- 主键生成策略与模式匹配（自增用 `@GeneratedValue(strategy = IDENTITY)`）
- 模式中的唯一约束在实体注解或校验中体现

**交叉引用**：对照 `architecture-handoff.json` → `database_schema.tables[]` 校验每个实体类。

**常见违规**：
```java
// Major: Type mismatch — BigDecimal for DECIMAL is correct, but Double is wrong
@Column(name = "total_amount")
private Double totalAmount;  // Should be BigDecimal for DECIMAL(10,2)

// Major: Nullable column mapped to primitive (NPE risk on null DB value)
@Column(name = "last_login_at")
private long lastLoginAt;  // Should be Long (nullable) since column is nullable

// Pass: Nullable column mapped to wrapper type
@Column(name = "last_login_at")
private LocalDateTime lastLoginAt;  // Object type, nullable

// Minor: Missing @Table annotation (defaults to class name, which may not match)
@Entity
public class UserEntity {  // Table is "user", not "user_entity"
    // Should be: @Table(name = "user")
}
```

**严重度指引**：
- 类型不匹配（DECIMAL ↔ Double）→ 重要（精度丢失）
- 可空列映射到基本类型 → 重要（NPE 风险）
- 表/列名不匹配 → 重要（运行时 SQL 错误）
- 缺少外键关系注解 → 次要（可用但失去导航能力）
- 缺少 @GeneratedValue → 重要（插入失败——无 ID 生成）

---

## 检查项 5：数据库资源清理（Database Resource Cleanup）

**聚焦**：所有数据库资源（Connection、PreparedStatement、ResultSet）是否正确关闭，包括在错误场景下。

**通过标准**：
- `ResultSet` 使用后关闭（通过 try-with-resources 或 finally）
- `PreparedStatement` 使用后关闭（通过 try-with-resources 或 finally）
- `Connection` 使用后归还连接池（通过 try-with-resources 或 finally）
- 错误路径无资源泄漏——异常不会跳过清理代码
- `ResultSet` 与 `Statement` 不跨方法边界保持打开

**常见违规**：
```java
// CRITICAL: ResultSet never closed
public User findByUsername(String username) {
    PreparedStatement stmt = conn.prepareStatement("SELECT * FROM user WHERE username = ?");
    stmt.setString(1, username);
    ResultSet rs = stmt.executeQuery();  // rs never closed!
    if (rs.next()) {
        return mapUser(rs);
    }
    return null;
    // stmt never closed either!
}

// Pass: All resources in try-with-resources
public User findByUsername(String username) throws SQLException {
    String sql = "SELECT * FROM user WHERE username = ?";
    try (Connection conn = dataSource.getConnection();
         PreparedStatement stmt = conn.prepareStatement(sql)) {
        stmt.setString(1, username);
        try (ResultSet rs = stmt.executeQuery()) {
            if (rs.next()) {
                return mapUser(rs);
            }
        }
    }
    return null;
}
```

**严重度指引**：
- ResultSet 或 Statement 从未关闭 → 严重（游标泄漏、内存泄漏）
- 连接未归还连接池 → 严重（连接池耗尽）
- 资源在正常路径关闭但错误路径未关闭 → 重要
- 资源跨方法边界传递 → 次要（所有权不明确）

---

## 检查项 6：迁移文件合规（Migration File Compliance）

**聚焦**：数据库迁移文件是否遵循 `javafx-architect` 的 `database-design.md` 定义的约定。

**通过标准**：
- 迁移文件遵循命名约定：`V{version}__{description}.sql`（Flyway）或正确的 changeset ID（Liquibase）
- 迁移文件仅向前（生产路径中无 "undo" 迁移）
- 每个迁移文件包含一个逻辑变更（而非多个不相关变更）
- 迁移文件使用 `IF NOT EXISTS` / `IF EXISTS` 保护以实现幂等性
- 任何迁移文件在应用于任何环境后都未被修改
- 迁移文件路径与 `architecture-handoff.json` → `database_schema.migration_path` 匹配

**交叉引用**：对照 `architecture-handoff.json` → `database_schema.migration_path` 与 `database_schema.migration_tool` 校验。

**严重度指引**：
- 部署后修改迁移文件 → 严重（迁移历史损坏）
- 版本号不连续 → 重要（Flyway 将拒绝）
- 一个文件包含多个不相关变更 → 次要（可维护性问题）
- 缺少 IF NOT EXISTS 保护 → 次要（幂等性风险）
- 迁移文件位于预期路径之外 → 重要

---

## 检查项 7：模式与代码一致性（Schema-to-Code Consistency）

**聚焦**：实际数据库模式（由迁移定义）是否与 `architecture-handoff.json` → `database_schema` 中指定的模式匹配。

**通过标准**：
- `database_schema.tables[]` 中的所有表都有对应的迁移文件
- 迁移中的列定义与 `database_schema` 匹配（名称、类型、可空性、约束）
- `database_schema.tables[].indexes[]` 中指定的索引在迁移中创建
- `database_schema.tables[].foreign_keys[]` 中指定的外键在迁移中创建
- 无"漂移"——迁移中没有模式定义中不存在的表/列（或将其记录为额外的实现细节）

**交叉引用**：将迁移 SQL 文件与 `architecture-handoff.json` → `database_schema` 进行比对。

**严重度指引**：
- 模式中有表但无迁移 → 严重（表将不存在）
- 模式与迁移之间列类型不匹配 → 重要
- 模式中指定的索引缺失 → 重要（性能回退）
- 迁移中存在模式外的多余表 → 次要（未记录的额外项）
- 模式中指定的外键约束缺失 → 重要（数据完整性风险）

---

## 交叉引用

- `../javafx-architect/references/database-design.md` -- 模式设计约定、ER 图、迁移规划
- `security-checklist.md` -- SQL 注入（应用层输入校验的交叉引用）
- `../javafx-developer/references/architecture-patterns.md` -- Repository 模式、DAO 分层
- `../javafx-developer/references/networking-retrofit.md` -- API 层（远程数据访问与本地数据库的交叉引用）
