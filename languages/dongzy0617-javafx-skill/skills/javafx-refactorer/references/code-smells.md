# 代码坏味道参考（Code Smells Reference）

本文档是 `javafx-refactorer` 技能检测到的代码坏味道（code smell）的权威目录。它定义了标准 Fowler 坏味道、JavaFX 特有坏味道、定量检测启发式规则、严重程度分级以及端到端检测工作流。这些启发式规则的输出会填充 `refactor-handoff.json` 中的 `smell_catalog[]` 数组。

---

## 1. 代码坏味道目录（Code Smell Catalog）

下表列出了 12 种标准代码坏味道。分类遵循 Fowler/Beck：**膨胀类（Bloaters）**（过度臃肿的构造）、**面向对象滥用者（Object-Oriented Abusers）**（滥用 OO）、**阻碍变更者（Change Preventers）**（阻碍变更的耦合）、**冗余物（Dispensables）**（无意义的代码）和**耦合者（Couplers）**（过度的类间耦合）。

| # | 名称 | 分类 | 定义 | 检测启发式 | JavaFX 示例 | 严重程度 |
|---|------|----------|------------|---------------------|----------------|----------|
| 1 | God Class | Bloaters | 类知道/做得太多，内聚度低 | 行数 > 500 或方法数 > 20 或字段数 > 15 或 LCOM > 0.8 | `UserController` 有 850 行、35 个方法、22 个字段，处理 CRUD + 校验 + PDF 导出 | Critical |
| 2 | Long Method | Bloaters | 方法做得太多，难以理解 | 行数 > 50 或圈复杂度 > 10 | `handleSave()` 跨越 120 行，混合校验、数据库写入和 UI 刷新 | Major |
| 3 | Long Parameter List | Bloaters | 方法参数过多，难以调用/测试 | 参数个数 > 5 | `createUser(String, String, int, String, boolean, LocalDate)`（6 个参数） | Minor |
| 4 | Duplicated Code | Dispensables | 不同位置存在相同/相似的代码块 | 标记相似行数 > 6（> 20 时为 Critical） | 相同的校验代码块被复制粘贴到 `UserController` 和 `OrderController` | Major |
| 5 | Circular Dependency | Change Preventers | 包/类形成导入环 | 有向导入图中存在环 | `controller` 导入 `service`，`service` 导入 `controller` | Critical |
| 6 | Feature Envy | Couplers | 方法使用另一个类的成员多于自身 | 外来字段访问次数 > 自身字段访问次数 | `ReportService.format()` 读取 `User` 的 6 个字段，却不读 `ReportService` 的任何字段 | Major |
| 7 | Data Class | Dispensables | 只有字段 + getter/setter，没有行为 | 除访问器外方法数为 0 | `UserDTO` 有 10 个字段，只有 getter/setter | Minor |
| 8 | Shotgun Surgery | Change Preventers | 一个逻辑变更散布到多个文件 | 一次变更导致修改的文件数 > 5 | 增加一个 `phone` 字段涉及 7 个文件（实体、DTO、控制器、FXML、CSS、service、DAO） | Major |
| 9 | Primitive Obsession | Dispensables | 本应使用值对象的地方却使用基本类型 | 字段中缺失领域类型的基本类型占比 > 40% | 用 `String` 表示 `email`、`phoneNumber`、`postalCode`，而不是使用值对象 | Minor |
| 10 | Dead Code | Dispensables | 不可达/未使用的代码 | 不可达的方法、未使用的字段/导入 | `legacyExport()` 从未被调用；`oldDateFormat` 导入未使用 | Minor |
| 11 | Inappropriate Intimacy | Couplers | 类窥探另一类的内部实现 | 直接访问另一类的 private/protected 字段 | `OrderController` 直接访问 `UserPane` 的 `private TextField nameField` | Major |
| 12 | Message Chain | Couplers | `a.getB().getC().getD()` 违反迪米特法则 | 链长度 > 2（对返回对象的连续调用） | `app.getMainWindow().getUserPane().getNameField().setText(...)` | Major |

> **阈值语义**：“OR”阈值在满足任意一个条件时触发；组合指标（例如同时满足尺寸与 LCOM 的 God Class）会提升严重程度。LCOM 和圈复杂度按第 3 节的定义计算。

### 代表性示例（Representative Examples）

**God Class**（Bloaters，Critical）：
```java
// God Class — CRUD + validation + export + UI all in one
public class UserController {
    @FXML private TableView<User> table;
    private final UserRepository repo = new UserRepository();
    // ... 22 fields total ...
    public void saveUser(User u) { /* validate + persist + refresh table */ }
    public void exportPdf(List<User> users) { /* 80 lines of PDF logic */ }
    // ... 35 methods total, 850 lines, LCOM 0.82 ...
}
```

**Long Method**（Bloaters，Major）-> 修复方式：提取方法（Extract Method）：
```java
// BEFORE: 120-line handler mixing concerns, CC 14
@FXML
private void handleSave() {
    // validate (30 lines) ... persist (40 lines) ... refresh UI (50 lines) ...
}

// AFTER: each sub-task is a named method; handleSave becomes a readable outline
@FXML
private void handleSave() {
    ValidationResult vr = validateInput();
    if (!vr.isValid()) { showError(vr.getMessage()); return; }
    User saved = userRepository.save(buildUserFromInput());
    refreshTable(saved);
}
```

**Message Chain**（Couplers，Major）-> 修复方式：隐藏委托（Hide Delegate）/ 迪米特法则：
```java
// BEFORE: chain length 4 — brittle to intermediate structure changes
app.getMainWindow().getUserPane().getNameField().setText(name);

// AFTER: delegate through a purposeful method
app.setUserName(name);
```

---

## 2. JavaFX 特有代码坏味道（JavaFX-Specific Code Smells）

除标准 Fowler 坏味道之外，JavaFX 项目还会出现 UI 框架特有的坏味道。这些是坏味道目录中的一等条目，使用无前缀的描述性名称（例如 `ui_logic_in_controller`、`blocking_ui_thread`）。

| # | 坏味道 | 定义 | 检测启发式 | 示例 | 修复建议 |
|---|-------|------------|---------------------|---------|--------------------|
| 1 | UI Logic in Controller | 控制器包含业务逻辑而非委托给 service | 控制器方法包含数据库/I/O 调用，或业务判定分支 > 3 | `handleSave()` 在控制器内部直接写 JDBC | 将逻辑移动到 `Service`；控制器仅将 UI 连接到 service |
| 2 | FXML God File | FXML 文件过大且嵌套过深 | FXML 行数 > 300 或嵌套深度 > 6 | `main-view.fxml` 有 450 行、8 层 `VBox>ScrollPane>VBox>HBox>...` | 按视图区域拆分为 `fx:include` 子 FXML 文件 |
| 3 | CSS Class Explosion | 一个样式表中 CSS 类过多 | 一个 `.css` 中不同的 `.class` 选择器 > 50 | `app.css` 定义了 72 个互不相关的样式类 | 按模块/场景拆分；复用类；采用 BEM 风格命名 |
| 4 | Tight UI Coupling | 控制器直接引用另一个控制器的 UI 控件 | 控制器引用另一控制器的 `@FXML` 控件 | `Dashboard` 直接访问 `UserPane.tableView` | 通过共享 ViewModel 或事件总线通信，而非控件引用 |
| 5 | Blocking UI Thread | 长任务在 JavaFX 应用线程上运行 | 事件处理器或 `initialize()` 内存在 I/O/数据库/`Thread.sleep` | `handleLoad()` 在 FX 线程上执行 `repo.findAll()`（UI 冻结） | 包装为 `Task` + `ExecutorService`；通过 `updateValue` 更新 UI |
| 6 | Property Misuse | 对非 UI 业务状态使用 `SimpleStringProperty` | 非 UI 的 model/service 类中存在 `SimpleXxxProperty` 字段 | `User` 模型用 `SimpleStringProperty` 存储 `name` 而非 `String` | 在模型中用普通字段；仅在 ViewModel 中暴露 Properties |
| 7 | Listener Leak | 长生命周期应用中监听器只添加从不移除 | 长生命周期节点中 `addListener` 没有对应的 `removeListener` | `tableView` 每次刷新添加 `ChangeListener` 却从不移除 | 保存监听器引用；在 `dispose()`/视图销毁时移除 |

### 阻塞 UI 线程示例（Blocking UI Thread Example）

```java
// BAD: DB call on the FX Application Thread freezes the UI
@FXML
private void handleLoad() {
    List<User> users = userRepository.findAll(); // blocks UI thread
    table.getItems().setAll(users);
}

// GOOD: offload to a background Task
@FXML
private void handleLoad() {
    Task<List<User>> task = new Task<>() {
        @Override protected List<User> call() { return userRepository.findAll(); }
    };
    task.setOnSucceeded(e -> table.getItems().setAll(task.getValue()));
    new Thread(task).start();
}
```

---

## 3. 检测启发式详解（Detection Heuristics Detail）

定量启发式让坏味道检测在多次运行之间保持客观且可复现。

### 3.1 行数指标（Line Count Metrics）
- 只统计语句与声明的**物理源码行数**。
- **排除**：空行、单行/多行注释（`//`、`/* */`）以及 Javadoc。
- 类行数从类声明 `class X {` 一直到其闭合 `}`（嵌套类计入其所在的外层类）。
- 方法行数从方法签名一直到其闭合 `}`。

### 3.2 圈复杂度（Cyclomatic Complexity，CC）
- 公式：`CC = decision_points + 1`。
- 判定点：`if`、`else if`、`for`、`while`、`do`、`case` 标签、`catch`、`&&`、`||`、三元运算符 `?:` 以及每个 `switch` 分支。
- 无任何判定的直线型方法其 `CC = 1`。
- 阈值：`CC > 10` 标记为 Long Method；`CC > 20` 升级为 Critical。

### 3.3 LCOM（方法内聚缺失度，Lack of Cohesion in Methods）
- LCOM（Chidamber-Kemerer）：对于含 `m` 个方法的类，考察所有方法对。
  - `P` = 不共享任何字段的方法对的数量。
  - `Q` = 至少共享一个字段的方法对的数量。
  - `LCOM = max(0, P - Q)`。
- 归一化到 `[0,1]`：`LCOM_norm = LCOM / (m * (m - 1) / 2)`（方法对总数）。
- 解释：LCOM 高 = 内聚度低（方法聚集在互不相交的字段上）。
- 阈值：`LCOM_norm > 0.8` 表示 God Class 候选。

### 3.4 用于重复检测的基于 Token 的相似度（Token-Based Similarity for Duplicate Detection）
1. **归一化**：合并空白，去除注释，可选地将标识符转为小写。
2. **分词**：拆分为 token 流（关键字、标识符、运算符、字面量）。
3. **滑动窗口**：滑动一个 N 行窗口（默认 6 行）；对每个窗口计算哈希（Rabin-Karp / winnowing）。
4. **比较**：若 token 序列相等，或相似度比率 > 0.85，则两个窗口为重复。
5. **合并**：将相邻的重复窗口合并为一个代码块；报告代码块起止行与文件。
- 阈值：代码块 > 6 行 => Major；代码块 > 20 行 => Critical。

### 3.5 用于循环依赖的导入图分析（Import Graph Analysis for Circular Dependencies）
1. **构建有向图** `G`：节点 = 类（或包）；若 `A` 导入 `B`（解析为项目类，而非库），则存在边 `A -> B`。
2. **通过 DFS 检测环**，使用递归栈（白/灰/黑染色）。再次访问灰色节点 => 回边 => 存在环。
3. **Tarjan 的 SCC 算法**得出所有强连通分量；任何大小 > 1 的 SCC（或自环）即循环依赖。
4. **报告**参与的节点，以及移除后能打破环的最小边集合（移动类 Move Class / 引入接口 Introduce Interface 的候选）。

**循环依赖示例（Circular Dependency Example）**：
```
// controller/UserController.java   -> imports service.UserService
// service/UserService.java         -> imports controller.UserController  (CYCLE)
//
// Detection: DFS coloring revisits gray node UserService => back edge.
// Fix: introduce interface IUserCallback in a shared package;
//      UserService depends on the interface, breaking the concrete cycle.
```

### 指标汇总（Metric Collection Summary）

| 指标 | 范围 | 粒度 | 用于的坏味道 |
|--------|-------|-------------|---------------|
| 行数（排除注释/空行） | 类、方法 | 计数 | God Class、Long Method、FXML God File |
| 方法数 | 类 | 计数 | God Class |
| 字段数 | 类 | 计数 | God Class、Primitive Obsession |
| 圈复杂度 | 方法 | 整数 | Long Method |
| LCOM_norm | 类 | [0,1] | God Class |
| 参数个数 | 方法 | 整数 | Long Parameter List |
| 字段访问比率（外来 vs 自身） | 方法 | 比率 | Feature Envy |
| Token 相似度比率 | 代码块 | [0,1] | Duplicated Code |
| 导入边 | 项目 | 图 | Circular Dependency |
| `.class` 选择器 | 样式表 | 计数 | CSS Class Explosion |
| 监听器 添加/移除 差值 | 节点 | 计数 | Listener Leak |

---

## 4. 严重程度分级框架（Severity Classification Framework）

| 严重程度 | 标准 | 需要采取的行动 |
|----------|----------|-----------------|
| Critical | 阻塞功能或导致 bug/运行时故障；必须在交付前修复 | 立即处理；在任何新功能开发之前 |
| Major | 拖慢开发、抬高变更成本；在当前迭代内修复 | 当前迭代 |
| Minor | 降低可读性/可维护性；伺机修复 | 伺机处理；在触碰/评审时 |

### 严重程度矩阵（坏味道 -> 按阈值范围的默认严重程度）

| 坏味道 | Minor | Major | Critical |
|-------|-------|-------|----------|
| God Class | — | 500-1000 行 / 20-30 个方法 | > 1000 行 / > 30 个方法 / LCOM > 0.9 |
| Long Method | — | 51-100 行 / CC 11-20 | > 100 行 / CC > 20 |
| Long Parameter List | 6-7 个参数 | 8-10 个参数 | > 10 个参数 |
| Duplicated Code | — | 7-20 行相似 | > 20 行相似 |
| Circular Dependency | — | — | 任意环 |
| Feature Envy | — | 外来访问 > 自身访问 | — |
| Data Class | 总是 | — | — |
| Shotgun Surgery | — | 6-8 个文件 | > 8 个文件 |
| Primitive Obsession | 总是 | — | — |
| Dead Code | 总是 | — | — |
| Inappropriate Intimacy | — | 私有读访问 | 私有写访问 |
| Message Chain | 长度为 3 | 长度为 4 | 长度 > 4 |
| UI Logic in Controller | — | 处理器中的数据库/I/O | — |
| FXML God File | — | 300-500 行 | > 500 行 |
| CSS Class Explosion | 51-80 个类 | > 80 个类 | — |
| Tight UI Coupling | — | 跨控制器控件引用 | — |
| Blocking UI Thread | — | — | FX 线程上任意阻塞 I/O |
| Property Misuse | 总是 | — | — |
| Listener Leak | — | — | 长生命周期视图中的泄漏 |

> 严重程度可由上下文**升级/降级**（例如，长生命周期主窗口中的 God Class 保持 Critical；短生命周期对话框中的重复代码块可降级为 Minor）。

---

## 5. 检测工作流（Detection Workflow）

检测过程作为确定性流水线运行，产出 `smell_catalog[]`。

1. **扫描文件**：遍历重构范围（`src/main/java`，外加针对 JavaFX 坏味道的 `*.fxml`/`*.css`）。为每个 Java 文件构建 AST，为每个 FXML/CSS 文件构建语法树。
2. **收集指标**：对每个类记录行数、方法、字段、LCOM；对每个方法记录行数和 CC；构建项目级导入图。
3. **应用启发式**：将每个坏味道的检测启发式（第 1 节和第 2 节的表）对照指标求值。基于 Token 的重复检测和 DFS 环检测作为独立 pass 运行。
4. **分级严重程度**：使用第 4 节矩阵将每个检测到的坏味道映射为严重程度，然后应用上下文性升级/降级。
5. **记录 AST 签名**：对每个坏味道捕获 `file`、`lines` 范围以及 `ast_node_signature`（全限定类 + 方法签名，例如 `com.example.controller.UserController#saveUser(User):void`），以便 `javafx-developer` 进行抗重构匹配。
6. **生成坏味道目录**：输出结构化 `smell_catalog[]`，包含 `smell_id`、`type`、`severity`、`file`、`lines`、`ast_node_signature`、`detail` 和 `recommended_refactoring` id。此目录输入重构器工作流的第 3 步（重构建议）和第 4 步（技术债管理）。

---

## 参考文档（Reference Documents）

- `refactoring-patterns.md` — 将每个坏味道映射到一个重构动作（提取类 Extract Class、提取方法 Extract Method、移动方法 Move Method 等），并给出前/后示例与安全的排序规则。
- `tech-debt.md` — 将本坏味道目录转换为带优先级、带工作量估算的技术债清单与分阶段偿还计划。
