# 使用 PlantUML 生成 UML 图

本参考文档定义了 JavaFX Architect 技能如何使用 PlantUML 语法生成 UML 图。它涵盖类图、时序图和部署图、命名规范、ADR 交叉引用，以及一个验证检查清单。所有图都以 `.puml` 文件的形式输出到 `architecture/uml/` 目录下。

## PlantUML 语法参考

每个图文件都以 `@startuml` 开头、以 `@enduml` 结尾。使用 `title` 指令进行文档标识。

### 类声明与可见性

| 关键字 | 含义 |
|---------|---------|
| `class C` | 具体类 |
| `abstract class C` | 抽象类（不能被实例化） |
| `interface I` | 纯契约 |
| `enum E` | 常量枚举 |

可见性前缀位于每个成员之前：

| 符号 | 可见性 |
|--------|-----------|
| `+` | public |
| `-` | private |
| `#` | protected |
| `~` | package-private |

```plantuml
abstract class Account {
  +id: Long
  -balance: BigDecimal
  #open: boolean
  +deposit(amount: BigDecimal): void
  {abstract} close(): void
}
```

### 关系

| 语法 | 关系 | 含义 |
|--------|--------------|---------|
| `A -- B` | 关联 | A 知道 B（无方向） |
| `A --> B` | 有向关联 | A 使用/持有 B |
| `A ..> B` | 依赖 | A 依赖 B（瞬时） |
| `A ..|> B` | 实现 | A 实现接口 B |
| `A --|> B` | 继承 | A 继承 B |
| `A *-- B` | 组合 | B 是 A 的一部分（强所有权） |
| `A o-- B` | 聚合 | B 是 A 的一部分（弱所有权） |

### 多重性

用基数标注关系末端，使所有权更明确。

| 记法 | 基数 |
|----------|-------------|
| `1` | 恰好一个 |
| `0..1` | 零或一个 |
| `*` | 零或多个 |
| `1..*` | 一个或多个 |

```plantuml
User "1" -- "0..*" Order : places
Order "1" *-- "1..*" OrderItem : contains
```

### 包与命名空间分组

使用 `package` 块按层或功能对类进行分组。包渲染为嵌套矩形，能让大型图保持可读。

```plantuml
package "com.example.app.model" {
  class User
  class Order
}
package "com.example.app.service" {
  class UserService
}
```

### 注释与标注

附加注释以澄清设计意图或链接到决策。支持的位置：`note left`、`note right`、`note top`、`note bottom`。

```plantuml
class OrderService
note right of OrderService
  See ADR-0007 for transaction
  boundary decisions.
end note
```

### 构造型

用尖括号引用的构造型标记元素超出其声明类型之外的角色。

| 构造型 | 应用于 |
|------------|-----------|
| `<<interface>>` | 接口 |
| `<<abstract>>` | 抽象类 |
| `<<enumeration>>` | 枚举 |
| `<<service>>` | 应用服务 |
| `<<repository>>` | 数据访问组件 |

```plantuml
interface UserRepository <<repository>>
```

## 类图最佳实践

- 只展示相关类：领域实体、关键服务和接口。省略每个 DTO、映射器和工具类。
- 用 `package` 块按包或层分组，使图与源码树对应。
- 用有向箭头（`-->`）展示依赖流，并且始终在组合/聚合末端加上多重性。
- 成员细节只保留公共 API；私有字段会弄乱图而不增加结构洞见。

```plantuml
@startuml
title JavaFX Application Class Diagram

package model {
  class User {
    +id: Long
    +name: String
    +email: String
  }
  class Order {
    +id: Long
    +placedAt: LocalDateTime
    +total: BigDecimal
  }
  class OrderItem {
    +quantity: int
    +unitPrice: BigDecimal
  }
}

package service {
  interface UserService <<service>>
  interface OrderService <<service>>
  class UserServiceImpl
  class OrderServiceImpl
}

package viewmodel {
  class UserViewModel
  class OrderViewModel
}

package controller {
  class UserController
}

User "1" -- "0..*" Order : places
Order "1" *-- "1..*" OrderItem : contains
UserServiceImpl ..|> UserService
OrderServiceImpl ..|> OrderService
UserController --> UserViewModel
UserViewModel --> UserService
OrderViewModel --> OrderService
@enduml
```

### 常见错误

- 包含太多类，直到图变成一面盒子墙。
- 服务与其接口之间缺少关系。
- 命名不一致：混用 `UserServiceImpl` 与 `userServiceImpl`，或缺少包限定符。

## 时序图最佳实践

- 用简短别名（`participant U as User`）保持消息行简短可读。
- 对阻塞调用优先使用同步 `->`，对返回值用 `-->`；仅在 fire-and-forget 时用无返回的 `->`。
- 用 `alt/else`、`opt`、`loop` 和 `par` 块显式建模分支与并发。
- 用 `==` 分隔符划分阶段，用 `ref` 复用共享的交互片段。

```plantuml
@startuml
title Save User — CRUD Sequence

actor User as U
participant UserController as UC
participant UserViewModel as VM
participant UserService as US
participant UserRepository as Repo
database SQLite as DB

U -> UC : clickSave(form)
UC -> VM : save(form)
VM -> US : create(dto)
US -> Repo : save(entity)
Repo -> DB : INSERT INTO users
DB --> Repo : rowId
Repo --> US : userId
US --> VM : userId
VM --> UC : success
UC --> U : show toast

alt validation fails
  VM --> UC : error list
  UC --> U : highlight fields
end
@enduml
```

### 常见错误

- 参与者太多，使图比页面还宽。
- 同步调用缺少返回箭头（`<--`），让流程变得含糊。
- 嵌套过深的 `alt` 块隐藏了快乐路径；嵌套保持两层以内。

## 部署图最佳实践

- 建模物理与逻辑运行时节点：`node`、`cloud`、`database`、`component`、`artifact`。
- 为每条连接标注其承载的协议（HTTPS、JDBC、文件系统）。
- 对于 JavaFX 桌面应用，展示 JVM 进程、本地数据库，以及应用访问的任何云服务。

```plantuml
@startuml
title JavaFX Desktop Deployment

node "Client Workstation" {
  node "JVM 21" {
    component [JavaFX App] as App
    artifact "app.jar" as Jar
  }
  database "SQLite (local)" as LocalDB
}

cloud "Cloud Services" {
  component [Auth Service] as Auth
  component [Update Server] as Update
}

[App] ..> LocalDB : JDBC (file)
[App] ..> Auth : HTTPS
[App] ..> Update : HTTPS
App *-- Jar
@enduml
```

## 命名规范

| 规则 | 模式 | 示例 |
|------|---------|---------|
| 文件命名 | `{type}-diagram.puml` | `class-diagram.puml` |
| 包内类 | 在 `package` 块中完全限定 | `com.example.app.model.User` |
| 块内类 | 简单名 | `User` |
| 文档标题 | `title` 指令 | `title User Module Class Diagram` |

### ADR 交叉引用

添加一个 `note`，将图的元素链接到相关的架构决策记录，使设计理由可追溯。

```plantuml
class OrderService
note right of OrderService
  Transaction boundary defined in
  architecture/adr/0007-transaction-scope.md
end note
```

## 验证检查清单

- [ ] 所有 `.puml` 文件都以 `@startuml` 开头、以 `@enduml` 结尾。
- [ ] 每个图都有 `title` 指令。
- [ ] 所有类都属于某个 `package` 块。
- [ ] 所有关系在适用处都有方向和多重性。
- [ ] 时序图对同步调用包含返回箭头（`-->`）。
- [ ] 部署图为所有连接标注协议。
- [ ] 无语法错误——用 `plantuml -checkonly diagram.puml` 验证。
- [ ] ADR 关联的 note 引用 `architecture/adr/` 下存在的文件。

## 工作流示例（来自 SKILL.md 第 3 步）

以下示例从 SKILL.md 第 3 步移出，展示三类 UML 图的最小可用模板。

### 类图示例

```plantuml
@startuml
package "com.example.app.domain" {
  class User {
    -id: Long
    -name: String
    -email: String
    +validate(): boolean
  }
  class Order {
    -id: Long
    -status: OrderStatus
    -items: List<OrderItem>
    +addItem(product: Product, qty: int): void
    +calculateTotal(): BigDecimal
  }
  class OrderItem {
    -product: Product
    -quantity: int
    -price: BigDecimal
  }
}

package "com.example.app.service" {
  interface OrderService {
    +createOrder(userId: Long, items: List<OrderItem>): Order
    +cancelOrder(orderId: Long): boolean
  }
  class OrderServiceImpl {
    -orderRepository: OrderRepository
  }
}

User "1" -- "*" Order
Order "1" -- "*" OrderItem
OrderService ..> Order
OrderServiceImpl ..|> OrderService
@enduml
```

### 时序图示例

```plantuml
@startuml
actor User
participant "MainController" as UI
participant "OrderService" as SVC
participant "OrderRepository" as REPO
database "Database" as DB

User -> UI: clickSave()
UI -> SVC: createOrder(items)
SVC -> SVC: validate(items)
alt items valid
  SVC -> REPO: save(order)
  REPO -> DB: INSERT
  DB --> REPO: orderId
  REPO --> SVC: order
  SVC --> UI: Success(orderId)
  UI --> User: showConfirmation()
else items invalid
  SVC --> UI: ValidationError
  UI --> User: showError()
end
@enduml
```

### 部署图示例

```plantuml
@startuml
node "Client Machine" {
  [JavaFX Application] as App
  database "Local SQLite" as DB
  App --> DB : JDBC
}

cloud "Cloud Services" {
  [Update Server] as US
  [Auth Service] as AS
}

App --> US : HTTPS (update check)
App --> AS : HTTPS (authentication)
@enduml
```
