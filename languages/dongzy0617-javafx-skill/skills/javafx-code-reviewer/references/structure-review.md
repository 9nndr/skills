# 代码结构审查标准（Code Structure Review Standards）

本文档是"代码结构"维度的判定标准，涵盖 5 个检查项（对应设计规格 3.1 节）。它审查 JavaFX 代码的架构分层、职责划分、包结构、模块配置与依赖方向。默认严重度基线：重要。与 `javafx-developer` 的 `architecture-patterns.md` 同源。

---

## 检查项 1：架构模式合规（Architecture Pattern Compliance）

**聚焦**：MVC / MVVM / MVP 分层是否清晰，View 层是否混入业务逻辑，Controller 是否仅处理 UI 事件。

**通过标准**：
- 采用清晰的架构模式（MVC / MVVM / MVP），各层职责明确
- Controller 仅处理 UI 事件与视图状态编排，不含业务规则、数据访问或校验逻辑
- 视图（FXML）为纯声明式，不含业务逻辑或脚本
- 业务逻辑委托给 Service 层，数据访问委托给 Repository / DAO 层

**失败标准**（任一即失败）：
- Controller 直接包含数据库访问（JDBC / JPA / MyBatis 调用）
- Controller 包含复杂业务规则计算（应在 Service 层）
- FXML 通过 `<fx:script>` 嵌入业务逻辑
- View 层直接操作 Model 的持久化方法

**严重度基线**：重要
- 降级条件：仅个别方法跨层，不影响整体架构 → 次要
- 升级条件：阻碍独立测试或存在多处循环依赖 → 严重

**错误示例**：
```java
// Controller directly accessing database, bypassing Service layer
@FXML
private void handleLoad() {
    try (Connection conn = DriverManager.getConnection("jdbc:sqlite:app.db")) {
        Statement stmt = conn.createStatement();
        ResultSet rs = stmt.executeQuery("SELECT * FROM users");
        while (rs.next()) {
            users.add(new User(rs.getString("name")));
        }
    } catch (SQLException e) { e.printStackTrace(); }
}
```

**正确示例**：
```java
// Controller only delegates to Service
@FXML
private void handleLoad() {
    List<User> loaded = userService.loadAll();  // Delegate to Service layer
    users.setAll(loaded);
}
```

---

## 检查项 2：单一职责（Single Responsibility）

**聚焦**：Controller 是否承担过多职责（上帝类），Service 层是否得到合理委托。

**通过标准**：
- 每个 Controller 有单一职责，对应一个视图或一组紧密相关的视图
- Controller 行数适中（建议 < 400 行），无上帝 Controller
- Service 层得到合理委托，承载业务逻辑与事务边界
- 每个类遵循单一职责原则，只有一个变更理由

**失败标准**（任一即失败）：
- 单个 Controller 管理多个不相关的功能模块（如同时管理用户、订单、设置）
- Controller 行数过大（> 500 行）且职责混杂
- 缺少 Service 层，Controller 直接访问 Repository / DAO
- 存在上帝 Controller（一个管理所有功能的全能类）

**严重度基线**：重要
- 降级条件：仅个别方法跨层，不影响整体架构 → 次要

**错误示例**：
```java
// God Controller: a single class managing all functionality
public class MainController {
    @FXML private void handleUser() { /* user management */ }
    @FXML private void handleOrder() { /* order management */ }
    @FXML private void handleSettings() { /* system settings */ }
    @FXML private void handleReport() { /* report generation */ }
    // ... over 1000 lines
}
```

**正确示例**：
```java
// Split into multiple Controllers by function, each delegating to its corresponding Service
public class UserController { /* user management only */ }
public class OrderController { /* order management only */ }
```

---

## 检查项 3：包结构约定（Package Structure Conventions）

**聚焦**：`model / view / controller / viewmodel / service` 分层是否一致，包路径是否与目录结构匹配。

**通过标准**：
- 包结构按职责组织，如 `com.example.app.model`、`com.example.app.view`、`com.example.app.controller`、`com.example.app.service`
- 包路径与物理目录结构一一对应
- 同类文件放在同一包中（所有 Controller 在 controller 包，所有 Model 在 model 包）
- 包名全部小写，不含下划线或特殊字符

**失败标准**（任一即失败）：
- 包结构混乱（Controller 与 Model 放在同一包中）
- 包路径与目录结构不匹配
- 缺少分层，所有类堆在默认包或单个包中
- 包命名不规范（含大写字母、下划线）

**严重度基线**：重要
- 降级条件：仅个别文件放错包，整体结构清晰 → 次要

**正确示例**：
```
src/main/java/com/example/app/
├── model/          # 数据模型
│   └── User.java
├── view/           # FXML 视图
│   └── user-view.fxml
├── controller/     # 控制器
│   └── UserController.java
├── viewmodel/      # ViewModel（MVVM 模式）
│   └── UserViewModel.java
└── service/        # 业务服务
    └── UserService.java
```

---

## 检查项 4：模块配置（Module Configuration）

**聚焦**：`module-info.java` 的 `requires` / `exports` / `opens` 是否完整且正确。

**通过标准**：
- `module-info.java` 声明所有必需的 `requires`（javafx.controls、javafx.fxml 等）
- `exports` 正确导出公共 API 包
- 需要反射访问的包通过 `opens` 暴露给对应模块
- 特别地：使用 `PropertyValueFactory` 反射访问 Model 属性时，需要 `opens model to javafx.controls`

**失败标准**（任一即失败）：
- 缺少 `requires javafx.fxml`，导致 FXMLLoader 失败
- 使用 `PropertyValueFactory` 但未将 model 包 `opens` 给 `javafx.controls`，导致运行时反射失败
- `exports` 过度暴露内部实现包（如导出 controller 包）
- 缺少 `module-info.java` 但项目使用模块化构建

**严重度基线**：重要

**错误示例**：
```java
// Missing opens, PropertyValueFactory reflection will fail
module com.example.app {
    requires javafx.controls;
    requires javafx.fxml;
    exports com.example.app.model;  // exports alone is not enough, reflection requires opens
}
```

**正确示例**：
```java
// Correctly opens model package to javafx.controls to support reflection
module com.example.app {
    requires javafx.controls;
    requires javafx.fxml;
    exports com.example.app.model;
    opens com.example.app.model to javafx.controls;  // PropertyValueFactory reflection requires this
    opens com.example.app.controller to javafx.fxml; // FXMLLoader reflection requires this
}
```

> **需要进行运行时验证**
> - 静态分析将缺失 `opens` 检测为警告；运行时崩溃于 `LoadException` / `IllegalAccessException`
> - 动态检查：开发者的 TestFX 脚手架（`mvn test`）加载 FXML 场景时动态捕获反射访问失败
> - 若静态结果仅为警告，触发 `mvn test` 动态验证以确认是否发生运行时崩溃
> - 动态结论与静态启发式判断冲突时，以动态结论为准

---

## 检查项 5：依赖方向（Dependency Direction）

**聚焦**：是否存在循环依赖，View 层是否反向依赖 Controller 实现细节。

**通过标准**：
- 依赖方向单向：View → Controller → Service → Repository → Model
- 无循环依赖（A 依赖 B，B 依赖 A）
- Controller 依赖 Service 接口而非具体实现（依赖倒置）
- View 层（FXML）不直接引用 Controller 内部方法，仅通过 `fx:controller` 与 `onAction` 绑定

**失败标准**（任一即失败）：
- 存在循环依赖（Controller A 依赖 Controller B，B 又依赖 A）
- Controller 直接 `new` 具体依赖类，无法替换或测试
- View 层反向依赖 Controller 实现细节
- Service 层反向依赖 Controller（业务层不应了解 UI 层）

**严重度基线**：重要
- 降级条件：仅个别方法跨层，不影响整体架构 → 次要
- 升级条件：存在多处循环依赖阻碍独立测试 → 严重

**错误示例**：
```java
// Tight coupling: Controller directly new's concrete implementation, with circular dependency
public class OrderController {
    private MySQLDatabase db = new MySQLDatabase();  // Hardcoded dependency
    private ReportController reportCtrl;             // Inter-Controller circular dependency
}
```

**正确示例**：
```java
// Dependency inversion: via interface + constructor injection
public class OrderController {
    private final Database db;           // Depends on interface
    private final OrderService service;  // Depends on Service interface

    public OrderController(Database db, OrderService service) {
        this.db = db;
        this.service = service;
    }
}
```
