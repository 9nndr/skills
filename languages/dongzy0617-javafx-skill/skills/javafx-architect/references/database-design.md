# 数据库模式设计规则

本文档定义了 JavaFX 桌面应用的数据库模式设计方法论。它涵盖使用 PlantUML 的实体关系（ER）建模、模式设计规范、索引策略、迁移规划（Flyway/Liquibase），以及向 `javafx-developer` 的交接协议。它作为 `javafx-architect` 的数据库设计维度的参考文档。

## 1. 概述

大多数 JavaFX 桌面应用需要本地或远程数据持久化。常见选择包括：

| 数据库 | 何时选择 | ORM 搭配 |
|----------|---------------|-------------|
| **SQLite** | 单用户桌面应用、嵌入式、零配置、基于文件 | JDBC、MyBatis |
| **H2（嵌入式）** | 内存或文件型，测试时比 SQLite 更快 | JPA/Hibernate、JDBC |
| **PostgreSQL** | 带远程服务器的多用户应用、复杂查询、JSON 支持 | JPA/Hibernate、MyBatis |
| **MySQL/MariaDB** | 带远程服务器的多用户应用、部署广泛 | JPA/Hibernate、MyBatis |
| **None** | 仅使用基于文件的存储（JSON/XML）或远程 API 的应用 | — |

架构师必须在系统设计（第 2 步）期间做出数据库选择，然后在数据库设计步骤中设计模式。

## 2. ER 图生成（PlantUML）

### 2.1 PlantUML ER 图语法

PlantUML 没有原生的 ER 图类型，但可以使用 `entity` 关键字（IE 记法）或带关系箭头的类图来表达实体图。推荐的方法是使用实体块的 **IE（Crow's Foot）记法**：

```plantuml
@startuml
!define ENTITY(name) entity name

ENTITY(User) {
  * id : bigint <<PK>>
  --
  * username : varchar(50) <<UNIQUE>>
  * password_hash : varchar(255)
  * email : varchar(100)
  * created_at : timestamp
  * updated_at : timestamp
  --
  status : varchar(20)
  last_login_at : timestamp
}

ENTITY(Role) {
  * id : bigint <<PK>>
  --
  * name : varchar(50) <<UNIQUE>>
  * description : varchar(200)
}

ENTITY(UserRole) {
  * user_id : bigint <<PK, FK>>
  * role_id : bigint <<PK, FK>>
  --
  * assigned_at : timestamp
}

ENTITY(Order) {
  * id : bigint <<PK>>
  --
  * user_id : bigint <<FK>>
  * status : varchar(20)
  * total_amount : decimal(10,2)
  * created_at : timestamp
}

ENTITY(OrderItem) {
  * id : bigint <<PK>>
  --
  * order_id : bigint <<FK>>
  * product_name : varchar(100)
  * quantity : int
  * unit_price : decimal(10,2)
}

' Relationships (Crow's Foot notation)
User ||--o{ UserRole : "has"
Role ||--o{ UserRole : "assigned to"
User ||--o{ Order : "places"
Order ||--|{ OrderItem : "contains"
@enduml
```

### 2.2 记法指南

| 符号 | 含义 |
|--------|---------|
| `*`（字段名之前） | NOT NULL 约束 |
| `<<PK>>` | 主键 |
| `<<FK>>` | 外键 |
| `<<UNIQUE>>` | 唯一约束 |
| `<<INDEX>>` | 已建索引（非唯一） |
| `\|\|` | 恰好一个（强制） |
| `o{` | 零或多个（可选） |
| `\|\|{` | 一个或多个（强制） |
| `\|\|o` | 零或一个（可选） |

### 2.3 图文件位置

ER 图保存到：`architecture/uml/er-diagram.puml`

## 3. 模式设计规范

### 3.1 命名规范

| 元素 | 规范 | 示例 |
|---------|-----------|---------|
| 表名 | snake_case、单数 | `user`、`order_item`、`user_role` |
| 列名 | snake_case | `created_at`、`password_hash`、`total_amount` |
| 主键 | `id` | `id` |
| 外键 | `{被引用表名_单数}_id` | `user_id`、`order_id` |
| 连接表 | `{表A}_{表B}`（按字母序） | `user_role`、`order_product` |
| 索引名 | `idx_{表}_{列}` | `idx_user_email`、`idx_order_user_id_status` |
| 唯一索引名 | `uk_{表}_{列}` | `uk_user_username`、`uk_user_email` |
| 布尔列 | `is_` 或 `has_` 前缀 | `is_active`、`has_notification` |
| 时间戳列 | `_at` 后缀 | `created_at`、`updated_at`、`deleted_at` |

### 3.2 标准审计列

每张表都应包含标准审计列：

| 列 | 类型 | 默认值 | 说明 |
|--------|------|---------|-------------|
| `id` | `BIGINT` / `INTEGER` | 自增 / 自动生成 | 主键 |
| `created_at` | `TIMESTAMP` | `CURRENT_TIMESTAMP` | 记录创建时间 |
| `updated_at` | `TIMESTAMP` | `CURRENT_TIMESTAMP`（更新时） | 最后修改时间 |
| `deleted_at` | `TIMESTAMP` | NULL | 软删除时间戳（可空；如果使用了软删除） |

### 3.3 数据类型选择

| JavaFX/Java 类型 | SQL 类型 | 说明 |
|------------------|----------|-------|
| `String`（短，≤ 50） | `VARCHAR(50)` | 用户名、代码、状态 |
| `String`（中，≤ 255） | `VARCHAR(255)` | 邮箱、哈希、标题 |
| `String`（长，可变） | `TEXT` / `CLOB` | 描述、备注、内容 |
| `Long` / `long` | `BIGINT` | ID、计数器 |
| `Integer` / `int` | `INTEGER` | 数量、状态码 |
| `Boolean` / `boolean` | `BOOLEAN` / `SMALLINT` | 标志位（SQLite 用 INTEGER 表示布尔） |
| `BigDecimal` | `DECIMAL(p, s)` | 金额（始终用 DECIMAL，绝不用 FLOAT） |
| `LocalDateTime` | `TIMESTAMP` | 不带时区的日期时间 |
| `LocalDate` | `DATE` | 仅日期 |
| `byte[]` | `BLOB` | 二进制数据（文件内容、图片） |

> **金额列**：货币值始终使用 `DECIMAL(precision, scale)`。绝不要使用 `FLOAT` 或 `DOUBLE`——浮点舍入误差会导致记账差异。对于 JavaFX 桌面应用，`DECIMAL(10, 2)` 对大多数货币足够（共 10 位数字，小数点后 2 位）。

### 3.4 约束设计

1. **主键**：每张表都必须有一个单列自增主键（SQLite 用 `id BIGINT PRIMARY KEY AUTOINCREMENT`，PostgreSQL 用 `id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY`）
2. **外键**：所有外键都必须有 `ON DELETE` 和 `ON UPDATE` 动作：
   - `ON DELETE RESTRICT`：若被引用则阻止删除（关键关系的默认选项）
   - `ON DELETE CASCADE`：删除依赖记录（用于 Order→OrderItem 这类父子关系）
   - `ON DELETE SET NULL`：将外键置为 NULL（用于可选关系）
3. **NOT NULL**：对所有必填列应用 `NOT NULL`——不要只依赖应用层的校验
4. **UNIQUE**：应用于业务唯一列（用户名、邮箱、代码）——在数据库层面强制
5. **CHECK**：对枚举类值使用 CHECK 约束：`CHECK (status IN ('PENDING', 'ACTIVE', 'CLOSED'))`

### 3.5 软删除策略

对于数据恢复很重要的桌面应用：

```sql
-- Add deleted_at column
ALTER TABLE user ADD COLUMN deleted_at TIMESTAMP NULL;

-- All queries must filter: WHERE deleted_at IS NULL
-- Or create a view:
CREATE VIEW active_user AS
SELECT * FROM user WHERE deleted_at IS NULL;
```

> **软删除的权衡**：软删除能保留数据，但会使查询复杂化（每个查询都需要 `WHERE deleted_at IS NULL`），也会使唯一约束复杂化（被软删除的用户名会阻止重新注册）。可考虑使用部分唯一索引：`CREATE UNIQUE INDEX uk_user_username ON user(username) WHERE deleted_at IS NULL`（PostgreSQL）。

## 4. 索引策略

### 4.1 何时建索引

| 场景 | 索引建议 |
|----------|---------------------|
| 列频繁用于 `WHERE` 子句 | 创建索引 |
| 列用于 `JOIN ON` 条件 | 创建索引（外键列应建立索引） |
| 列频繁用于 `ORDER BY` | 创建索引 |
| 列频繁用于 `GROUP BY` | 创建索引 |
| 低基数列（≤ 10 个不同值） | 跳过索引（全表扫描可能更快） |
| 小表（< 100 行） | 跳过索引（全表扫描足够快） |

### 4.2 索引类型

| 索引类型 | 何时使用 | SQL 示例 |
|-----------|-------------|-------------|
| 单列 | 简单的等值/范围查找 | `CREATE INDEX idx_user_email ON user(email)` |
| 组合 | 多列 WHERE 子句 | `CREATE INDEX idx_order_user_status ON order(user_id, status)` |
| 唯一 | 业务唯一性强制 | `CREATE UNIQUE INDEX uk_user_username ON user(username)` |
| 覆盖 | 所有查询列都在索引中（避免回表） | PostgreSQL：`CREATE INDEX idx_covering ON order(user_id) INCLUDE (status, total_amount)` |

### 4.3 外键索引

**每个外键列都必须建立索引。** 这对连接性能至关重要，却常常被忽视：

```sql
-- Foreign keys don't automatically get indexes in most databases
CREATE INDEX idx_order_user_id ON order(user_id);
CREATE INDEX idx_order_item_order_id ON order_item(order_id);
CREATE INDEX idx_user_role_user_id ON user_role(user_id);
CREATE INDEX idx_user_role_role_id ON user_role(role_id);
```

### 4.4 组合索引的列顺序

对于组合索引，列顺序很重要。请遵循以下规则：

1. **等值列在前**：使用 `=` 的列放在使用范围（`>`、`<`、`BETWEEN`）的列之前
2. **高选择性在前**：选择性更高的列（更多不同值）放在前面
3. **排序列放最后**：用于 `ORDER BY` 的列放在最后

```sql
-- Good: user_id (equality, high selectivity) then status (equality, low selectivity) then created_at (range/sort)
CREATE INDEX idx_order_user_status_created ON order(user_id, status, created_at);
```

## 5. 迁移规划

### 5.1 Flyway（JavaFX 桌面应用的推荐方案）

Flyway 轻量，且与 Spring Boot + JavaFX 集成良好：

**Maven 依赖**：
```xml
<dependency>
    <groupId>org.flywaydb</groupId>
    <artifactId>flyway-core</artifactId>
    <version>10.20.1</version>
</dependency>
```

**迁移文件命名规范**：
```
src/main/resources/db/migration/
├── V1.0.0__create_user_table.sql
├── V1.0.1__create_role_table.sql
├── V1.0.2__create_user_role_table.sql
├── V1.0.3__create_order_table.sql
├── V1.1.0__add_soft_delete_to_user.sql
├── V1.2.0__add_index_on_order_created_at.sql
└── V2.0.0__refactor_order_status_enum.sql
```

**命名规则**：
- `V{主版本}.{次版本}.{补丁}__{snake_case_描述}.sql`
- 版本号必须连续，绝不复用
- 每个迁移文件只包含一个逻辑变更
- 一旦应用于任何数据库，迁移文件就绝不能修改

**示例迁移**（V1.0.0__create_user_table.sql）：
```sql
-- User table
CREATE TABLE user (
    id BIGINT PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(50) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    email VARCHAR(100) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE', 'INACTIVE', 'LOCKED')),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE UNIQUE INDEX uk_user_username ON user(username);
CREATE UNIQUE INDEX uk_user_email ON user(email);
```

### 5.2 Liquibase（备选方案）

适用于偏好 XML/YAML changelog 的团队：

**Maven 依赖**：
```xml
<dependency>
    <groupId>org.liquibase</groupId>
    <artifactId>liquibase-core</artifactId>
    <version>4.29.1</version>
</dependency>
```

**Changelog 结构**（`src/main/resources/db/changelog/db.changelog-master.yaml`）：
```yaml
databaseChangeLog:
  - changeSet:
      id: 1.0.0-create-user-table
      author: architect
      changes:
        - createTable:
            tableName: user
            columns:
              - column:
                  name: id
                  type: bigint
                  autoIncrement: true
                  constraints:
                    primaryKey: true
                    nullable: false
              - column:
                  name: username
                  type: varchar(50)
                  constraints:
                    nullable: false
                    unique: true
              - column:
                  name: created_at
                  type: timestamp
                  defaultValueComputed: CURRENT_TIMESTAMP
                  constraints:
                    nullable: false
  - changeSet:
      id: 1.0.1-create-index-user-email
      author: architect
      changes:
        - createIndex:
            tableName: user
            indexName: uk_user_email
            unique: true
            columns:
              - column:
                  name: email
```

### 5.3 迁移最佳实践

1. **仅向前（Forward-only）**：迁移只会向前推进——绝不要为生产环境编写"撤销"迁移。如果某个变更错了，就编写一个新的前向迁移来纠正它
2. **每文件一个变更**：每个迁移文件恰好包含一个逻辑模式变更（一张表、一个索引、一列新增）
3. **原子性**：每个迁移必须是原子的——要么完整应用，要么完全不应用（Flyway/Liquibase 通过事务包装处理这一点）
4. **幂等检查**：对可能冲突的 DDL 使用 `IF NOT EXISTS` / `IF EXISTS` 保护：
   ```sql
   -- SQLite
   CREATE TABLE IF NOT EXISTS user (...);
   CREATE INDEX IF NOT EXISTS idx_user_email ON user(email);

   -- PostgreSQL
   CREATE TABLE IF NOT EXISTS user (...);
   ```
5. **数据迁移与模式分离**：如果某迁移同时包含 DDL 和 DML，拆分成两个迁移文件（先模式、后数据）
6. **为既有数据库建立基线**：对于没有迁移历史记录的既有数据库，使用 Flyway 的 `baselineOnMigrate: true` 或 Liquibase 的 `preconditions` 来建立基线

## 6. 数据库模式交接

### 6.1 architecture-handoff.json 中的模式定义

架构师在架构交接 JSON 中放入一个 `database_schema` 小节：

```json
{
  "database_schema": {
    "database_type": "SQLite",
    "orm": "JDBC (lightweight)",
    "migration_tool": "Flyway",
    "er_diagram": "architecture/uml/er-diagram.puml",
    "migration_path": "src/main/resources/db/migration",
    "tables": [
      {
        "name": "user",
        "description": "Application users with authentication credentials",
        "columns": [
          {
            "name": "id",
            "type": "BIGINT",
            "nullable": false,
            "primary_key": true,
            "auto_increment": true,
            "description": "Primary key"
          },
          {
            "name": "username",
            "type": "VARCHAR(50)",
            "nullable": false,
            "unique": true,
            "description": "Login username, unique"
          },
          {
            "name": "password_hash",
            "type": "VARCHAR(255)",
            "nullable": false,
            "description": "BCrypt hashed password"
          },
          {
            "name": "email",
            "type": "VARCHAR(100)",
            "nullable": false,
            "unique": true,
            "description": "User email for notifications"
          },
          {
            "name": "status",
            "type": "VARCHAR(20)",
            "nullable": false,
            "default": "'ACTIVE'",
            "check": "status IN ('ACTIVE', 'INACTIVE', 'LOCKED')",
            "description": "Account status"
          },
          {
            "name": "created_at",
            "type": "TIMESTAMP",
            "nullable": false,
            "default": "CURRENT_TIMESTAMP",
            "description": "Record creation timestamp"
          },
          {
            "name": "updated_at",
            "type": "TIMESTAMP",
            "nullable": false,
            "default": "CURRENT_TIMESTAMP",
            "description": "Last modification timestamp"
          }
        ],
        "indexes": [
          { "name": "uk_user_username", "columns": ["username"], "unique": true },
          { "name": "uk_user_email", "columns": ["email"], "unique": true }
        ],
        "foreign_keys": []
      },
      {
        "name": "order",
        "description": "Customer orders",
        "columns": [
          { "name": "id", "type": "BIGINT", "nullable": false, "primary_key": true, "auto_increment": true },
          { "name": "user_id", "type": "BIGINT", "nullable": false, "description": "FK to user.id" },
          { "name": "status", "type": "VARCHAR(20)", "nullable": false, "default": "'PENDING'", "check": "status IN ('PENDING', 'CONFIRMED', 'SHIPPED', 'DELIVERED', 'CANCELLED')" },
          { "name": "total_amount", "type": "DECIMAL(10,2)", "nullable": false, "description": "Order total" },
          { "name": "created_at", "type": "TIMESTAMP", "nullable": false, "default": "CURRENT_TIMESTAMP" }
        ],
        "indexes": [
          { "name": "idx_order_user_id", "columns": ["user_id"], "unique": false },
          { "name": "idx_order_user_status", "columns": ["user_id", "status"], "unique": false }
        ],
        "foreign_keys": [
          { "column": "user_id", "references_table": "user", "references_column": "id", "on_delete": "RESTRICT", "on_update": "CASCADE" }
        ]
      }
    ],
    "seed_data": [
      { "table": "role", "description": "Default roles: ADMIN, USER, GUEST", "migration_file": "V1.0.4__seed_roles.sql" }
    ]
  }
}
```

### 6.2 开发者消费

`javafx-developer` 在第 4 步消费 `database_schema` 小节，以：
1. 生成与表定义匹配的 JPA 实体 / MyBatis 映射器
2. 在指定路径生成 Flyway/Liquibase 迁移文件
3. 生成 Repository 接口及实现
4. 应用模式定义中的命名规范与约束

### 6.3 评审者消费

`javafx-code-reviewer` 的维度 7（数据库访问安全）交叉引用 `database_schema`，以验证：
- 生成的实体与模式匹配（列名、类型、约束）
- 外键关系在 ORM 中被正确映射
- 索引按指定要求应用
- 迁移文件遵循命名规范并且仅向前推进

## 7. 数据库设计检查清单

架构师在完成数据库设计步骤前必须验证以下各项：

- [ ] ER 图已生成为 `architecture/uml/er-diagram.puml`，包含所有表与关系
- [ ] 所有表都有 `id` 主键、`created_at` 和 `updated_at` 审计列
- [ ] 所有外键都有显式的 `ON DELETE` 和 `ON UPDATE` 动作
- [ ] 所有外键列都已建立索引
- [ ] 货币值使用 `DECIMAL(p, s)`，而非 `FLOAT`/`DOUBLE`
- [ ] 枚举类列使用 `CHECK` 约束或引用表
- [ ] 遵循命名规范（snake_case、单数表名、外键 `_id` 后缀）
- [ ] 已选择迁移工具（推荐 Flyway），并将依赖加入技术栈
- [ ] 已定义迁移文件路径（`src/main/resources/db/migration/`）
- [ ] `architecture-handoff.json` 中包含 `database_schema` 小节
- [ ] 已识别种子数据需求（如有）

## 8. 交叉引用

- `../javafx-developer/references/architecture-patterns.md` -- Repository 模式、DAO 分层
- `../javafx-code-reviewer/references/security-checklist.md` -- SQL 注入防护（模式级约束的交叉引用）
- `../javafx-code-reviewer/references/database-integration.md` -- 数据库访问评审标准（连接池、事务、实体序列化）
- `system-design.md` -- 技术选型（数据库、ORM、迁移工具选择）
- `uml-generation.md` -- PlantUML 语法参考
