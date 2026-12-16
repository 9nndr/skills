# 重构模式参考（Refactoring Patterns Reference）

本文档是 `javafx-refactorer` 技能所应用重构模式的权威目录。它将每个检测到的代码坏味道（参见 `code-smells.md`）映射到一个具体的重构动作，并给出前/后示例、工作量/风险估算、安全的排序规则以及一份校验清单。这些模式的输出会填充 `refactor-handoff.json` 中的 `refactoring_plan[]` 数组。

---

## 1. 重构模式目录（Refactoring Pattern Catalog）

下表列出了 12 种标准重构模式。每种模式解决一个或多个代码坏味道，并带有工作量估算（S/M/L）和风险等级（Low/Medium/High），其定义见第 4 节。

| # | 模式 | 解决的坏味道 | 描述 | 工作量 | 风险 |
|---|---------|---------------|-------------|--------|------|
| 1 | Extract Method | Long Method | 识别长方法内的一个子任务块，创建命名方法，传递参数并返回值 | S | Low |
| 2 | Extract Class | God Class | 识别一组内聚的字段/方法，创建新类，将其移入，并从原类委托 | M | Medium |
| 3 | Move Method | Feature Envy | 将产生嫉妒的方法移动到使用其字段最多的类中，更新所有调用点 | M | Medium |
| 4 | Move Class | Circular Dependency | 将类迁移到不同包以打破导入环 | M | Medium |
| 5 | Extract Interface | Circular Dependency | 在共享包中引入接口；依赖方依赖接口而非具体类 | M | Medium |
| 6 | Pull Up Method | Duplicated Code | 将相同的兄弟子类方法移动到它们的共同父类 | S | Low |
| 7 | Extract Method Object | Long Method（局部变量多） | 将含大量局部变量的长方法转换为类，其字段持有这些局部变量 | L | Medium |
| 8 | Introduce Parameter Object | Long Parameter List | 将重复的参数簇分组为单个按引用传递的值对象 | M | Low |
| 9 | Replace Conditional with Polymorphism | 长 if-else / switch | 用每分支一个 strategy/子类型替换类型 switch；通过多态进行分派 | L | High |
| 10 | Encapsulate Field | Data Class | 将公开/原始字段替换为属性访问器（JavaFX Property 或 getter/setter） | S | Low |
| 11 | Remove Dead Code | Dead Code | 在确认零引用后删除不可达方法、未使用字段和未使用导入 | S | Low |
| 12 | Replace Inheritance with Delegation | Inappropriate Inheritance | 用持有的引用替换子类关系（组合优于继承） | L | High |

### 前/后代码示例（Before/After Code Examples）

**1. Extract Method**（Long Method，S，Low）：
```java
// BEFORE: validation, persistence, and UI refresh all inline
public void saveUser(User u) {
    if (u.getName() == null || u.getName().isBlank()) { showError("Name required"); return; }
    if (u.getEmail() == null || !u.getEmail().contains("@")) { showError("Invalid email"); return; }
    repo.save(u); table.getItems().add(u);
}
// AFTER: each sub-task is a named method
public void saveUser(User u) {
    if (!validate(u)) return;
    repo.save(u); refreshTable(u);
}
```

**2. Extract Class**（God Class，M，Medium）：
```java
// BEFORE: UserController holds validation, persistence, and export
public class UserController { /* 35 methods, 22 fields, 850 lines */ }
// AFTER: cohesive groups split into separate classes
public class UserController { /* delegates to validator + service */ }
public class UserValidator { public ValidationResult validate(User u) { ... } }
public class UserService { public User save(User u) { ... } }
```

**3. Move Method**（Feature Envy，M，Medium）：
```java
// BEFORE: ReportService.format() reads 6 fields of User, 0 of its own
public class ReportService { String format(User u) { return u.getName() + " " + u.getEmail(); } }
// AFTER: method moved to the envied class
public class User { String formatForReport() { return name + " " + email; } }
public class ReportService { String format(User u) { return u.formatForReport(); } }
```

**4. Move Class**（Circular Dependency，M，Medium）：
```java
// BEFORE: controller pkg <-> service pkg cycle
//   com.app.controller.UserController  -> imports com.app.service.UserService
//   com.app.service.UserService        -> imports com.app.controller.UserController
// AFTER: move UserService into controller-shared package, cycle broken
//   com.app.controller.UserController  -> imports com.app.shared.UserService
//   com.app.shared.UserService         -> (no controller import)
```

**5. Extract Interface**（Circular Dependency，M，Medium）：
```java
// BEFORE: UserService imports UserController (concrete callback)
class UserService { void process(UserController cb) { cb.onDone(); } }
// AFTER: depend on an interface in a shared package
package com.app.shared; interface UserCallback { void onDone(); }
class UserService { void process(UserCallback cb) { cb.onDone(); } }
class UserController implements UserCallback { public void onDone() { ... } }
```

**6. Pull Up Method**（Duplicated Code，S，Low）：
```java
// BEFORE: identical validate() in AdminController and UserController
class AdminController { boolean validate(User u) { ... } }
class UserController  { boolean validate(User u) { ... } }
// AFTER: moved to shared parent
abstract class BaseController { boolean validate(User u) { ... } }
class AdminController extends BaseController { }
class UserController  extends BaseController { }
```

**7. Extract Method Object**（Long Method 含大量局部变量，L，Medium）：
```java
// BEFORE: 90-line method with 8 local variables, hard to sub-extract
public Invoice computeInvoice(Order o) { /* 8 locals, 90 lines */ }
// AFTER: method becomes a class; locals become fields
class InvoiceCalculator {
    private final Order order; private double subtotal, tax, discount; /* ... */
    Invoice compute() { calcSubtotal(); applyDiscount(); addTax(); return build(); }
}
```

**8. Introduce Parameter Object**（Long Parameter List，M，Low）：
```java
// BEFORE: 6 parameters repeated across create/update/import
User createUser(String name, String email, int age, String phone, String role, boolean active);
// AFTER: grouped into a value object
User createUser(UserRequest req);
record UserRequest(String name, String email, int age, String phone, String role, boolean active) {}
```

**9. Replace Conditional with Polymorphism**（长 if-else，L，High）：
```java
// BEFORE: switch on discount type
double applyDiscount(Order o) {
    switch (o.getType()) { case "VIP": return o.total() * 0.8; case "BULK": return o.total() * 0.9; default: return o.total(); }
}
// AFTER: strategy per type
interface DiscountStrategy { double apply(Order o); }
class VipDiscount implements DiscountStrategy { public double apply(Order o) { return o.total() * 0.8; } }
double applyDiscount(Order o) { return o.getStrategy().apply(o); }
```

**10. Encapsulate Field**（Data Class，S，Low）：
```java
// BEFORE: public mutable field
public class UserDTO { public String name; }
// AFTER: JavaFX Property accessor
public class UserDTO {
    private final StringProperty name = new SimpleStringProperty();
    public StringProperty nameProperty() { return name; }
    public String getName() { return name.get(); }
    public void setName(String v) { name.set(v); }
}
```

**11. Remove Dead Code**（Dead Code，S，Low）：
```java
// BEFORE: legacyExport() never called; unused import
import java.util.logging.Logger;  // unused
public void legacyExport() { /* 40 lines, zero callers */ }
// AFTER: deleted entirely
// (method and import removed; compiler confirms zero references)
```

**12. Replace Inheritance with Delegation**（Inappropriate Inheritance，L，High）：
```java
// BEFORE: Stack extends ArrayList (inherits 50+ unneeded methods)
public class StringStack extends ArrayList<String> { void push(String s) { add(s); } }
// AFTER: hold a reference, expose only stack methods
public class StringStack {
    private final List<String> items = new ArrayList<>();
    public void push(String s) { items.add(s); }
    public String pop() { return items.remove(items.size() - 1); }
}
```

---

## 2. JavaFX 特有重构模式（JavaFX-Specific Refactoring Patterns）

这些模式针对 JavaFX 项目特有的坏味道（参见 `code-smells.md` 第 2 节）。每种都包含一个 JavaFX 特有的前/后示例。

### 2.1 将控制器逻辑提取到 Service（Extract Controller Logic to Service）

解决 **UI Logic in Controller**。将业务逻辑（数据库/I/O/业务判定）从 FXML 控制器移动到 Service 类；控制器仅将 UI 事件连接到 service 调用。

```java
// BEFORE: JDBC call inside the FX Application Thread, inside controller
@FXML private void handleSave() {
    String name = nameField.getText();
    try (Connection c = DriverManager.getConnection(URL)) {
        PreparedStatement ps = c.prepareStatement("INSERT INTO users(name) VALUES(?)");
        ps.setString(1, name); ps.executeUpdate();
    } catch (SQLException e) { showError(e.getMessage()); }
    refreshTable();
}
// AFTER: controller delegates to an injected service
@FXML private void handleSave() {
    userService.save(nameField.getText());
    refreshTable();
}
// UserService.java — com.example.service
public void save(String name) { repository.insert(new User(name)); }
```

### 2.2 提取 FXML 组件（Extract FXML Component）

解决 **FXML God File**。将大型 FXML 文件拆分为更小的 `fx:include` 组件，每个组件有自己的控制器。

```xml
<!-- BEFORE: main-view.fxml 450 lines, 8-level nesting -->
<VBox>
  <ToolBar> ... </ToolBar>
  <TableView> <!-- 150 lines of columns --> </TableView>
  <HBox> <!-- 120 lines of filter controls --> </HBox>
</VBox>
<!-- AFTER: main-view.fxml delegates to includes -->
<VBox>
  <fx:include source="toolbar.fxml"/>
  <fx:include source="user-table.fxml"/>
  <fx:include source="filter-bar.fxml"/>
</VBox>
```

### 2.3 用纯 JavaFX 替换 SwingInterop（Replace SwingInterop with Pure JavaFX）

解决遗留的 `SwingNode`/`JFXPanel` 互操作。将嵌入的 Swing 组件迁移到原生 JavaFX 等价物，移除 Swing 依赖和线程桥接复杂度。

```java
// BEFORE: Swing JTable wrapped in SwingNode
SwingNode swingNode = new SwingNode();
JTable table = new JTable(data, cols);
swingNode.setContent(new JScrollPane(table));
// AFTER: native JavaFX TableView
TableView<User> table = new TableView<>();
TableColumn<User,String> nameCol = new TableColumn<>("Name");
nameCol.setCellValueFactory(new PropertyValueFactory<>("name"));
table.getColumns().add(nameCol);
table.setItems(FXCollections.observableArrayList(users));
```

### 2.4 从控制器提取 ViewModel（Extract ViewModel from Controller）

解决 **UI Logic in Controller** 和 **Tight UI Coupling**。将 UI 状态和展示逻辑从控制器移动到 ViewModel，从而在无需 FXML 的情况下支持 MVVM 与可测试性。

```java
// BEFORE: controller holds state + logic, untestable without FXML
public class LoginController {
    @FXML private TextField userField, passField;
    @FXML private Label errorLabel;
    @FXML private void handleLogin() {
        if (authService.login(userField.getText(), passField.getText())) { goToMain(); }
        else { errorLabel.setText("Invalid credentials"); }
    }
}
// AFTER: ViewModel holds observable state; controller only binds
public class LoginViewModel {
    private final StringProperty user = new SimpleStringProperty();
    private final StringProperty pass = new SimpleStringProperty();
    private final StringProperty error = new SimpleStringProperty();
    private final AuthService authService;
    public void login() {
        if (!authService.login(user.get(), pass.get())) error.set("Invalid credentials");
    }
    // ... property accessors ...
}
// Controller binds fields to ViewModel properties
```

### 2.5 替换 ObservableList 误用（Replace ObservableList Misuse）

解决不当的集合使用——在 JavaFX 数据绑定需要 `ObservableList` 的地方使用普通 `ArrayList`，导致 UI 无法自动更新。

```java
// BEFORE: ArrayList — TableView never refreshes on add
private List<User> users = new ArrayList<>();
users.add(newUser); table.getItems().setAll(users); // manual refresh needed
// AFTER: ObservableList — TableView auto-updates
private ObservableList<User> users = FXCollections.observableArrayList();
users.add(newUser); table.setItems(users); // UI updates automatically
```

### 2.6 提取 CSS 主题变量（Extract CSS Theme Variables）

解决 **CSS Class Explosion** 和硬编码颜色重复。将分散的硬编码 CSS 值替换为在单个 `.root` 规则中一次性定义的 JavaFX CSS 变量（`-fx-` 自定义属性）。

```css
/* BEFORE: hardcoded values repeated across 50+ rules */
.button-primary { -fx-background-color: #2563eb; -fx-text-fill: #ffffff; }
.button-danger  { -fx-background-color: #dc2626; -fx-text-fill: #ffffff; }
/* AFTER: variables defined once, referenced everywhere */
.root {
    -fx-primary-color: #2563eb;
    -fx-danger-color:  #dc2626;
    -fx-text-on-color: #ffffff;
}
.button-primary { -fx-background-color: -fx-primary-color; -fx-text-fill: -fx-text-on-color; }
.button-danger  { -fx-background-color: -fx-danger-color;  -fx-text-fill: -fx-text-on-color; }
```

---

## 3. 安全排序规则（Safe Sequencing Rules）

重构动作并非相互独立——某些动作必须先于其他动作，以便每一步都保持代码可编译且测试为绿。

### 3.1 依赖顺序（Dependency Ordering）

- **先 Extract Method 再 Extract Class**：先提取方法使内聚分组可见，从而简化决定将哪些内容移入新类。
- **先 Extract Interface 再 Move Class**：先引入接口让调用方针对抽象进行编译；随后可迁移具体类而不破坏导入。
- **先 Encapsulate Field 再 Move Method**：如果被移动的方法访问原始字段，先封装它们，使移动只触及访问器。
- **先 Extract Controller Logic to Service 再 Extract ViewModel**：先将业务逻辑移动到 Service；然后提取展示状态到调用该 Service 的 ViewModel。
- **先 Remove Dead Code**：删除死代码会减少噪声以及后续重构必须分析的表面区域。

### 3.2 独立性（可并行安全）

以下分组彼此无相互依赖，可并行应用（不同文件/包）：
- Remove Dead Code（任意范围）|| Encapsulate Field（不同类）|| Extract CSS Theme Variables（仅 CSS）
- 层级 A 中的 Pull Up Method || 层级 B 中的 Pull Up Method（互不相交的类型层级）

### 3.3 前置条件与后置条件检查（Precondition and Postcondition Checks）

| 模式 | 前置条件（进行前必须成立） | 后置条件（进行后必须验证） |
|---------|------------------------------------|-----------------------------------|
| Extract Method | 方法可编译；局部变量数据流已理解 | 所有调用点不变；测试通过 |
| Extract Class | LCOM 分析识别出一个内聚分组 | 原类通过委托可编译；新类可编译 |
| Move Method | 目标类拥有（或可接收）所需字段 | 所有调用点已更新；不再出现新的 Feature Envy |
| Move Class | 目标包存在；无命名冲突 | 导入图无环；所有导入已更新 |
| Extract Interface | 接口方法是被实现类方法的子集 | 依赖方针对接口编译；环已打破 |
| Pull Up Method | 兄弟类中的方法体完全相同 | 子类不再覆写；父类可编译 |
| Extract Method Object | 所有局部变量都能变为字段 | 原方法委托给新类；测试通过 |
| Introduce Parameter Object | 参数簇在各调用点稳定 | 所有调用点使用新对象；提供构造器 |
| Replace Conditional w/ Polymorphism | 每个分支映射到一种类型 | 不再存在 switch；通过子类型分派；测试通过 |
| Encapsulate Field | 不再有外部的直接字段写入 | 所有访问都通过访问器；绑定完好 |
| Remove Dead Code | 编译器 + 使用分析确认零调用者 | 编译成功；二进制体积减小 |
| Replace Inheritance w/ Delegation | 委托方持有全部所需行为 | 不再 `extends`；只暴露预期方法 |

### 3.4 依赖矩阵（Dependency Matrix）

| 模式 A | 关系 | 模式 B | 原因 |
|-----------|-------------|-----------|--------|
| Extract Method | 必须先于 | Extract Class | 方法在被移动前必须先作为单元存在 |
| Extract Interface | 必须先于 | Move Class | 接口让调用方在迁移期间仍可编译 |
| Encapsulate Field | 必须先于 | Move Method | 访问器是稳定的移动目标 |
| Remove Dead Code | 必须先于 | 其他任何 | 减少分析表面；避免重构死代码 |
| Extract Controller→Service | 必须先于 | Extract ViewModel | ViewModel 要调用就必须先有 Service |
| Extract Class | 必须先于 | Replace Inheritance w/ Delegation | 委托目标应当是一个干净提取出的类 |
| Extract Method | 可与 | Remove Dead Code（不同文件）并行 | 无共享范围 |
| Encapsulate Field | 可与 | Extract CSS Theme Variables 并行 | Java 与 CSS，互不相交 |
| Introduce Parameter Object | 必须先于 | Extract Method Object | 在转换为字段前先减少参数 |

---

## 4. 工作量与风险评估（Effort and Risk Assessment）

### 4.1 工作量估算指南（Effort Estimation Guide）

| 工作量 | 定义 | 典型模式 |
|--------|-----------|------------------|
| S | < 1 小时；机械化、局部化 | Extract Method、Pull Up Method、Encapsulate Field、Remove Dead Code |
| M | 1–4 小时；需要分析内聚/耦合 | Extract Class、Move Method、Move Class、Extract Interface、Introduce Parameter Object |
| L | > 4 小时；架构级或多文件 | Extract Method Object、Replace Conditional with Polymorphism、Replace Inheritance with Delegation |

### 4.2 风险评估标准（Risk Assessment Criteria）

| 风险 | 标准 | 典型模式 |
|------|----------|------------------|
| Low | 机械化变换，IDE/工具可支持，无公开 API 变更 | Extract Method、Pull Up Method、Encapsulate Field、Remove Dead Code、Introduce Parameter Object |
| Medium | 需要仔细的耦合/内聚分析；涉及多个类但 API 保持稳定 | Extract Class、Move Method、Move Class、Extract Interface、Extract Method Object |
| High | 改变公开 API、类层级或运行时调度；影响面大 | Replace Conditional with Polymorphism、Replace Inheritance with Delegation |

### 4.3 风险缓解策略（Risk Mitigation Strategy）

1. **始终在前后运行测试** —— 捕获重构前的基线（`mvn test`）；每个此前通过的测试在重构后都必须仍然通过。
2. **使用版本控制** —— 在每个重构动作前提交（或打标签），以便任何一步都能独立回滚。
3. **增量应用** —— 每次只应用一个模式；每个动作之后在进入下一步前编译（`mvn compile`）。
4. **优先采用低风险** —— 先安排 S/Low 模式再安排 M/Medium 与 L/High，以尽早建立信心并缩小分析表面。
5. **标记 API 变更** —— 任何改变公开 API 的高风险重构都必须在交接 JSON 的 `behavior_equivalence_check` 中显式记录。

---

## 5. 重构校验清单（Refactoring Validation Checklist）

`refactoring_plan[]` 中的每个重构动作在交给 `javafx-developer` 之前，都必须满足以下全部条件：

- [ ] 为每个动作提供前/后代码片段
- [ ] 识别所有调用点并提供更新计划（列出每个文件 + 方法）
- [ ] 列出新文件及其建议的包位置（全限定路径）
- [ ] 公开 API 变更（如有）在 `behavior_equivalence_check` 中显式标记
- [ ] 包含行为等价性检查计划（签名保持、调用点完整性、字段访问完整性、导入图无环）
- [ ] 为每个动作提供工作量估算（S/M/L）和风险等级（Low/Medium/High）
- [ ] 识别对其他重构的依赖（必须先做 / 可并行运行）
- [ ] 捕获重构前的测试基线（测试数、通过/失败）
- [ ] 列出针对具体模式的后置条件检查（参见第 3.3 节）
- [ ] 安全的应用顺序遵循依赖矩阵（参见第 3.4 节）

---

## 参考文档（Reference Documents）

- `code-smells.md` — 代码坏味道目录、检测启发式、严重程度分级、JavaFX 特有坏味道；本文档的模式解决这些坏味道。
- `tech-debt.md` — 将坏味道目录与重构计划转换为带优先级、带工作量估算的技术债清单与分阶段偿还计划。
