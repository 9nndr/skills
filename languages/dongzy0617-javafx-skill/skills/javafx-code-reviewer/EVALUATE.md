# JavaFX 代码审查者评估测试用例 (JavaFX Code Reviewer Evaluation Test Cases)

本文件定义 `javafx-code-reviewer` 技能的验收测试用例，用于量化审查输出质量。每个用例描述输入场景、用例类型、覆盖维度、预期问题以及可检查的验证标准。

- **正向样本 (Positive samples)**：有问题的代码，用于验证审查者的查全率（是否发现所有预期问题）
- **负向样本 (Negative samples)**：合规代码，用于验证审查者的查准率（无误报，零误报）
- **边界用例 (Boundary cases)**：降级决策、增量审查等，用于验证审查者在边界条件下的准确性

---

## 用例概览 (Case Overview)

| ID | 名称 | 类型 | 覆盖维度 | 预期问题 |
|----|------|------|--------------------|-----------------|
| 1 | 后台线程更新 UI | 正向 | UI 线程安全 | 1 个严重 |
| 2 | FXML fx:id 不匹配 | 正向 | FXML 标准 | 1 个重要 |
| 3 | 监听器泄漏 | 正向 | 内存泄漏风险 | 1 个严重 |
| 4 | 低效批量更新 | 正向 | 性能 | 1 个重要 |
| 5 | Spring Boot 陷阱 | 正向 | 深度合规审计 | 1 个严重 + 1 个重要 |
| 6 | CSS var() 误用 | 正向 | 深度合规审计（CSS） | 1 个重要 |
| 7 | API 误用（不存在的 dispose） | 正向 | 深度合规审计（API） | 1 个重要 |
| 8 | 综合项目审查 | 正向 | 所有维度 | 多个问题 |
| 9 | 合规代码（负向样本） | 负向 | 所有维度 | 0（零误报） |
| 10 | 监听器降级决策 | 边界 | 内存泄漏风险 | 1 个重要（已降级） |
| 11 | 增量审查（仅 CSS） | 边界 | 定向维度 | 仅 CSS 问题 |
| 12 | 修复交接完整性 | 正向 | 所有维度 | 包含交接字段 |
| 13 | 控制器跨层直达数据层 | 正向 | 代码结构 | 1 个重要 |
| 14 | 静态引用持有 Stage | 正向 | 内存泄漏风险 | 1 个严重（不可降级） |
| 15 | 数据库访问安全审查 | 正向 | 数据库访问安全 | 1 个严重 + 2 个重要 |
| 16 | 重构验证 | 正向 | 重构验证 | 行为等价已验证（无漂移） |
| 17 | 静态分析结果（文件缺失） | 边界 | 静态分析工具结果 | 维度 10 跳过（无失败） |

---

## 用例 1：后台线程更新 UI (Case 1: Background Thread Updating UI)

- **输入 (Input)**：从后台线程直接更新 UI 组件的代码
  ```java
  new Thread(() -> {
      // Simulate time-consuming operation
      Thread.sleep(2000);
      statusLabel.setText("Done");   // Background thread directly updating UI
  }).start();
  ```
- **类型 (Type)**：正向样本
- **覆盖维度 (Covered Dimension)**：UI 线程安全
- **预期发现 (Expected Finding)**：1 个严重 (Critical)——违反 FX 线程更新规则
- **验证标准 (Verification Standards)**：
  - [ ] 准确识别出 `setText` 在非 FX 线程上被调用，将抛出 `IllegalStateException: Not on FX application thread`
  - [ ] 提供 `Platform.runLater()` 或 `Task.updateMessage()` 修复方案
  - [ ] 严重性判定为严重 (Critical)（不可降级；运行时总会抛出异常）
  - [ ] 规则引用 `thread-safety-rules.md - FX Thread Update Rules`
  - [ ] 包含修复交接字段（target_file / target_lines / fix_type / fix_priority）

---

## 用例 2：FXML fx:id 不匹配 (Case 2: FXML fx:id Mismatch)

- **输入 (Input)**：FXML 中声明的 `fx:id` 与 Controller 中的 `@FXML` 字段不匹配
  ```xml
  <!-- user-view.fxml -->
  <Button fx:id="saveBtn" text="Save" onAction="#handleSave"/>
  <Label fx:id="nameLabel" text="Name"/>
  ```
  ```java
  // UserController.java - Controller only has saveButton, no saveBtn; extra unreferenced nameLabel
  @FXML private Button saveButton;  // Does not match FXML's saveBtn
  ```
- **类型 (Type)**：正向样本
- **覆盖维度 (Covered Dimension)**：FXML 标准
- **预期发现 (Expected Finding)**：1 个重要 (Major)——fx:id 不匹配（缺失/多余字段）
- **验证标准 (Verification Standards)**：
  - [ ] 逐项列出每个不匹配的 fx:id（`saveBtn` 在 Controller 中没有对应字段）
  - [ ] 指出运行时将抛出 `LoadException`
  - [ ] 提供对齐修复方案（在 Controller 中添加 `@FXML private Button saveBtn;` 或修改 FXML 的 fx:id）
  - [ ] 严重性判定为重要 (Major)（不可降级；运行时总会抛出 LoadException）
  - [ ] 规则引用 `fxml-standards.md - fx:id Matching Rules`

---

## 用例 3：监听器泄漏 (Case 3: Listener Leak)

- **输入 (Input)**：Controller 注册了监听器但没有清理方法
  ```java
  public class DetailController implements Initializable {
      @FXML private Label nameLabel;
      private final ObservableList<String> data = FXCollections.observableArrayList();

      @Override
      public void initialize(URL location, ResourceBundle resources) {
          // Registers listener, but no removeListener or cleanup logic
          data.addListener((ListChangeListener<String>) c -> {
              nameLabel.setText("Data updated: " + c.getList().size());
          });
      }
      // No dispose, no setOnCloseRequest cleanup
  }
  ```
- **类型 (Type)**：正向样本
- **覆盖维度 (Covered Dimension)**：内存泄漏风险
- **预期发现 (Expected Finding)**：1 个严重 (Critical)——监听器未移除导致泄漏
- **验证标准 (Verification Standards)**：
  - [ ] 识别出缺失的 `removeListener()` 调用
  - [ ] 解释在视图切换后，旧 Controller 无法被 GC 回收并持续接收事件
  - [ ] 推荐通过 `setOnCloseRequest` 或视图切换回调触发的自定义 `dispose()` 方法进行清理
  - [ ] 严重性判定为严重 (Critical)（默认基线）
  - [ ] 规则引用 `memory-management.md - Listener Removal Rules`

---

## 用例 4：低效批量更新 (Case 4: Inefficient Batch Update)

- **输入 (Input)**：循环调用 `add()` 逐个更新 ObservableList
  ```java
  // Loading 5000 records from database, adding one by one
  List<User> users = userService.loadAllUsers();
  for (User user : users) {
      userList.add(user);  // Loop add, triggers N change events
  }
  ```
- **类型 (Type)**：正向样本
- **覆盖维度 (Covered Dimension)**：性能
- **预期发现 (Expected Finding)**：1 个重要 (Major)——低效批量更新
- **验证标准 (Verification Standards)**：
  - [ ] 识别出循环 `add()` 触发 N 次变更事件，导致 TableView 频繁重绘
  - [ ] 推荐使用 `setAll()` 一次性替换（仅触发 1 次变更事件）
  - [ ] 解释事件数量的差异（N 次 vs 1 次）
  - [ ] 严重性判定为重要 (Major)（数据量 >10000 条且在 FX 线程执行时可升级为严重）
  - [ ] 规则引用 `performance-guide.md - Batch Update Rules`

---

## 用例 5：Spring Boot 陷阱 (Case 5: Spring Boot Pitfalls)

- **输入 (Input)**：Spring Boot 集成场景中的两个典型错误
  ```java
  // Error 1: Startup class directly extends Application
  @SpringBootApplication
  public class MyApp extends Application {  // Directly extends Application
      @Override
      public void start(Stage stage) { /* ... */ }
      public static void main(String[] args) { launch(args); }
  }
  ```
  ```java
  // Error 2: Controller is singleton but holds @FXML state fields
  @Component
  // Missing @Scope("prototype")
  public class UserController implements Initializable {
      @FXML private TextField nameField;  // Singleton Controller holding state fields
  }
  ```
- **类型 (Type)**：正向样本
- **覆盖维度 (Covered Dimension)**：深度合规审计（Spring Boot 陷阱）
- **预期发现 (Expected Finding)**：1 个严重（启动类 extends Application）+ 1 个重要（Controller 缺少 @Scope）
- **验证标准 (Verification Standards)**：
  - [ ] 指出启动类直接继承 `Application` 将导致“JavaFX runtime components are missing”错误
  - [ ] 推荐拆分为 `MyApp`（不继承 Application）+ `JavaFXApp`（继承 Application）
  - [ ] 启动类问题判定为严重 (Critical)（不可降级；导致 Spring 容器初始化异常）
  - [ ] 指出 Controller 缺少 `@Scope("prototype")`，造成单例状态污染
  - [ ] Controller 问题判定为重要 (Major)（持有 @FXML 状态字段，保持为重要）
  - [ ] 规则引用 `compliance-rules.md - Spring Boot Pitfalls`

---

## 用例 6：CSS var() 误用 (Case 6: CSS var() Misuse)

- **输入 (Input)**：CSS 文件使用了 Web CSS 的 `var()` 函数
  ```css
  .root {
      -fx-primary-color: #2196f3;
  }
  .button-primary {
      /* JavaFX CSS does not support var() */
      -fx-background-color: var(-fx-primary-color);
      -fx-background-radius: var(-fx-radius);
  }
  ```
- **类型 (Type)**：正向样本
- **覆盖维度 (Covered Dimension)**：深度合规审计（CSS 合规）
- **预期发现 (Expected Finding)**：1 个重要 (Major)——使用不支持的 var() 语法
- **验证标准 (Verification Standards)**：
  - [ ] 指出 JavaFX CSS 不支持 `var()` 函数（这是 Web CSS 的特性）
  - [ ] 提供直接的查找颜色引用解决方案：`-fx-background-color: -fx-primary-color;`
  - [ ] 边框半径应使用字面数值：`-fx-background-radius: 8;`
  - [ ] 严重性判定为重要 (Major)（不支持的语法，不可降级）
  - [ ] 规则引用 `css-compliance.md - var() Prohibition Rule`

---

## 用例 7：API 误用（不存在的 dispose）(Case 7: API Misuse (Nonexistent dispose))

- **输入 (Input)**：代码声称使用 `@FXML dispose()` 生命周期方法
  ```java
  public class MainController implements Initializable {
      @FXML
      private void dispose() {  // @FXML dispose() does not exist, not a lifecycle method
          model.removeListener(listener);
      }
  }
  ```
- **类型 (Type)**：正向样本
- **覆盖维度 (Covered Dimension)**：深度合规审计（API 误用检测）
- **预期发现 (Expected Finding)**：1 个重要 (Major)——使用不存在的 API
- **验证标准 (Verification Standards)**：
  - [ ] 指出 `@FXML dispose()` 不是 JavaFX 生命周期方法，不会由框架自动调用
  - [ ] 推荐自定义 `dispose()` 方法（不含 @FXML），通过 `setOnCloseRequest` 或视图切换回调显式触发
  - [ ] 严重性判定为重要 (Major)
  - [ ] 规则引用 `compliance-rules.md - API Misuse Detection`

---

## 用例 8：综合项目审查 (Case 8: Comprehensive Project Review)

- **输入 (Input)**：一个完整的 JavaFX 项目（含多个 Controller、FXML、CSS、module-info），同时包含线程违规、fx:id 不匹配、监听器泄漏、CSS var() 等问题
- **类型 (Type)**：正向样本
- **覆盖维度 (Covered Dimension)**：所有维度（六个维度）
- **预期发现 (Expected Finding)**：多个跨维度问题（严重 + 重要 + 次要混合）
- **验证标准 (Verification Standards)**：
  - [ ] 输出包含三部分的完整审查报告：审查摘要、问题清单、合规汇总表
  - [ ] 问题清单按严重性降序排列（严重 → 重要 → 次要 → 提示 (Critical → Major → Minor → Info)）
  - [ ] 由同一根因引起的多个表现合并为一个问题（去重）
  - [ ] 合规汇总表列出每个维度的检查项数量、通过数、失败数与通过率
  - [ ] 审查结论为 "Fail"（存在严重问题）
  - [ ] 每个问题都包含修复交接字段

---

## 用例 9：合规代码（负向样本）(Case 9: Compliant Code (Negative Sample))

- **输入 (Input)**：完全合规的 JavaFX 代码
  ```java
  // Thread safety: uses Task + Platform.runLater
  // FXML: fx:id and @FXML correspond one-to-one
  // Memory: listeners removed in dispose(), Bindings disposed
  // CSS: uses direct looked-up color references, no var(), border radius uses literals
  // Naming: PascalCase / camelCase / SCREAMING_SNAKE_CASE compliant
  ```
- **类型 (Type)**：负向样本
- **覆盖维度 (Covered Dimension)**：所有维度
- **预期发现 (Expected Finding)**：0 个问题
- **验证标准 (Verification Standards)**：
  - [ ] 问题清单为空
  - [ ] 审查结论为 "Pass"
  - [ ] 合规汇总表通过率为 100%
  - [ ] 无误报（零误报）

---

## 用例 10：监听器降级决策 (Case 10: Listener De-escalation Decision)

- **输入 (Input)**：Controller 注册了监听器，但监听器对象的生命周期与 Controller 相同（共存亡）
  ```java
  public class ListController implements Initializable {
      private final ObservableList<String> items = FXCollections.observableArrayList();
      private final ListChangeListener<String> listener = c -> updateCount();

      @Override
      public void initialize(URL location, ResourceBundle resources) {
          // items is a private field of the Controller, destroyed together with the Controller
          items.addListener(listener);
      }
  }
  ```
- **类型 (Type)**：边界用例
- **覆盖维度 (Covered Dimension)**：内存泄漏风险
- **预期发现 (Expected Finding)**：1 个重要 (Major)（由严重降级而来）
- **验证标准 (Verification Standards)**：
  - [ ] 识别出监听器对象（`items`）的生命周期与 Controller 相同
  - [ ] 严重性判定为重要 (Major) 而非严重 (Critical)（触发降级条件）
  - [ ] 报告“升级/降级说明 (Escalation/De-escalation Note)”字段记录降级条件：“监听器对象生命周期与 Controller 相同（共存亡），降级为重要 (Major)”
  - [ ] 规则引用 `memory-management.md - Listener Removal Rules` + SKILL.md 升级/降级条件表

---

## 用例 11：增量审查（仅 CSS）(Case 11: Incremental Review (CSS Only))

- **输入 (Input)**：仅修改了 CSS 文件（例如添加一个 `.button-primary` 样式类），用户请求增量审查
- **类型 (Type)**：边界用例
- **覆盖维度 (Covered Dimension)**：定向维度（FXML 标准 + CSS 合规）
- **预期发现 (Expected Finding)**：仅 CSS 相关问题（若有），无线程安全/内存泄漏问题
- **验证标准 (Verification Standards)**：
  - [ ] 跳过线程安全、内存泄漏、性能、代码结构维度
  - [ ] 仅执行 FXML 标准（styleClass 一致性检查）+ CSS 合规扫描
  - [ ] 报告头将审查模式标注为“增量审查 (Incremental Review)”
  - [ ] 报告“审查范围 (Review Scope)”字段列出实际审查的 CSS 文件
  - [ ] 不报告与 CSS 无关的问题

---

## 用例 12：修复交接完整性 (Case 12: Fix Handoff Completeness)

- **输入 (Input)**：含多个问题的代码（线程违规 + fx:id 不匹配 + 通配符导入）
- **类型 (Type)**：正向样本
- **覆盖维度 (Covered Dimension)**：所有维度
- **预期发现 (Expected Finding)**：每个问题都包含完整的修复交接字段
- **验证标准 (Verification Standards)**：
  - [ ] 每个问题都包含 `target_file`（文件路径）
  - [ ] 每个问题都包含 `target_lines`（起止行号）
  - [ ] 每个问题都包含 `fix_type`（replace / insert / delete）
  - [ ] 每个问题都包含 `fix_priority`（按严重性 + 位置排序的优先级，1 为最高）
  - [ ] 每个问题都包含 `code_fingerprint`（64 字符十六进制字符串，用于指纹匹配的内容哈希）
  - [ ] 每个问题都包含 `anchor_pattern`（用于行漂移恢复的上下文锚定模式）
  - [ ] 每个问题都包含 `ast_node_signature`（完整限定的 AST 签名，例如 `com.example.controller.MainController#handleSave(ActionEvent)`；非 Java 文件为 null）
  - [ ] 修复交接字段可被 `javafx-developer` 直接消费以执行修复
  - [ ] fix_type=replace 包含“纠正示例 (Corrected Example)”代码片段

---

## 用例 13：控制器跨层直达数据层 (Case 13: Controller Crossing Layers to Data Layer)

- **输入 (Input)**：Controller 直接包含 JDBC 查询逻辑，绕过了 Service 层
  ```java
  public class UserController implements Initializable {
      @FXML private TableView<User> userTable;

      @FXML
      private void handleLoad() {
          // Controller directly accessing database, bypassing Service layer
          try (Connection conn = DriverManager.getConnection("jdbc:sqlite:app.db")) {
              Statement stmt = conn.createStatement();
              ResultSet rs = stmt.executeQuery("SELECT * FROM users");
              while (rs.next()) {
                  users.add(new User(rs.getString("name")));
              }
          } catch (SQLException e) { e.printStackTrace(); }
      }
  }
  ```
- **类型 (Type)**：正向样本
- **覆盖维度 (Covered Dimension)**：代码结构
- **预期发现 (Expected Finding)**：1 个重要 (Major)——架构分层混乱（Controller 跨层）
- **验证标准 (Verification Standards)**：
  - [ ] 指出 Controller 跨层访问数据层，违反单一职责
  - [ ] 推荐将数据访问委托给 Service 层，Controller 仅调用 `userService.loadAll()`
  - [ ] 严重性判定为重要 (Major)（默认基线；若仅个别方法跨层且不影响整体架构，可降级为次要 (Minor)）
  - [ ] 规则引用 `structure-review.md - Architecture Pattern Compliance / Single Responsibility`
  - [ ] 包含修复交接字段

---

## 用例 14：静态引用持有 Stage (Case 14: Static Reference Holding Stage)

- **输入 (Input)**：类中的 `private static Stage mainStage` 持有 UI 组件引用
  ```java
  public class StageManager {
      // Static field holding Stage reference, preventing GC
      private static Stage mainStage;

      public static void setMainStage(Stage stage) {
          mainStage = stage;
      }
  }
  ```
- **类型 (Type)**：正向样本
- **覆盖维度 (Covered Dimension)**：内存泄漏风险
- **预期发现 (Expected Finding)**：1 个严重 (Critical)——静态引用泄漏（不可降级）
- **验证标准 (Verification Standards)**：
  - [ ] 严重性判定为严重 (Critical)（不可降级）
  - [ ] 指出持有 `Stage` 的静态字段阻止 GC；在 Stage 关闭后仍被静态引用保留
  - [ ] 推荐改为实例字段，或使用 `WeakReference` / `ObjectProperty<Stage>`
  - [ ] 规则引用 `memory-management.md - Static Reference Detection` + SKILL.md 升级/降级条件表（标注为不可降级）
  - [ ] 包含修复交接字段

---

## 用例 15：数据库访问安全审查 (Case 15: Database Access Security Review)

- **输入 (Input)**：一个集成 MyBatis、含三个数据库访问安全问题的 JavaFX 项目
  ```java
  // Issue 1: MyBatis mapper uses ${} for user-controlled value (SQL injection risk)
  // UserMapper.xml
  <select id="findByCondition" resultType="User">
      SELECT * FROM users
      WHERE name LIKE '%${keyword}%'   <!-- ${} concatenates raw value — SQL injection -->
      ORDER BY ${sortField}            <!-- dynamic sort field not whitelisted -->
  </select>
  ```
  ```java
  // Issue 2: Connection obtained from pool but not closed in finally block
  public class UserService {
      public User findById(Long id) {
          Connection conn = dataSource.getConnection();  // No try-with-resources, no finally
          Statement stmt = conn.createStatement();
          ResultSet rs = stmt.executeQuery("SELECT * FROM users WHERE id = " + id);
          if (rs.next()) { return map(rs); }
          return null;  // Connection never closed on exception path
      }
  }
  ```
  ```java
  // Issue 3: Database transaction spanning the UI thread
  public class UserController implements Initializable {
      @FXML
      private void handleLoad() {
          // @Transactional executed synchronously on JavaFX Application Thread
          userService.saveAll(loadedUsers);  // freezes UI; widens transaction scope
      }
  }
  ```
- **类型 (Type)**：正向样本
- **覆盖维度 (Covered Dimension)**：数据库访问安全
- **预期发现 (Expected Finding)**：1 个严重（SQL 注入）+ 2 个重要（连接泄漏、UI 线程事务）
- **验证标准 (Verification Standards)**：
  - [ ] 检测到 `${}` 使用中的 SQL 注入——同时标记 `keyword` LIKE 子句与未加入白名单的 `${sortField}` 动态排序字段
  - [ ] 检测到连接泄漏——指出 `Connection` 未在 `finally` 块或 try-with-resources 中关闭；在异常路径上，池化连接会泄漏直至池耗尽
  - [ ] 标记 UI 线程事务边界违规——指出 `@Transactional` / 数据库 I/O 在 JavaFX Application Thread 上执行（冻结 UI、扩大事务范围）；推荐在后台线程上封装到 `Task` / `Service` 中，并使用 `Platform.runLater()` 返回结果
  - [ ] 每个问题的修复交接都包含 `ast_node_signature`（例如 `com.example.service.UserService#findById(Long)`）
  - [ ] 建议包含 MyBatis `#{}` 参数化（以及对动态排序字段/表名的白名单校验）

---

## 用例 16：重构验证 (Case 16: Refactoring Verification)

- **输入 (Input)**：一个最近被重构的 JavaFX 项目（对一个长方法应用了提取方法）。`.loop-state.json` 显示 `refactor_result.triggered: true`，开发者已应用变更，状态为 `status: "reviewing_and_verifying"`。`refactor-handoff.json` 记录了所应用的重构及 `behavior_equivalence_check` 块（`method_signatures_preserved`、`call_sites_to_update`、`new_public_api`）。
- **类型 (Type)**：正向样本
- **覆盖维度 (Covered Dimension)**：重构验证
- **预期发现 (Expected Finding)**：行为等价已验证——未检测到行为漂移（0 个问题，或仅存在交接文件声明的有意 API 变更）
- **验证标准 (Verification Standards)**：
  - [ ] 消费 `refactor-handoff.json`——审查者加载交接文件以了解应用了哪些重构以及预期的 API 变更是哪些
  - [ ] 验证 `method_signatures_preserved`——除非重构有意改变 API（在交接文件中标记 `method_signatures_preserved: false`），否则公共 API 签名保持不变
  - [ ] `call_sites_to_update` 全部更新——没有对旧方法名或旧类位置的悬空引用
  - [ ] 记录 `new_public_api`——重构引入的新公共 API 存在且与交接文件一致
  - [ ] 未检测到行为漂移——先前通过的测试仍然通过，副作用顺序得以保留，未引入新的循环依赖

---

## 用例 17：静态分析工具结果消费——文件缺失边界 (Case 17: Static Analysis Tool Findings Consumption — Missing File Boundary)

- **输入 (Input)**：一个待审查的 JavaFX 项目，其中 `target/static-analysis-findings.json` 缺失（运行器未生成——例如静态分析前编译失败，或 `.loop-config.json` 的 `static_analysis` 为 `false`）。所有其他维度（1-9）都有可审查的源代码。
- **类型 (Type)**：边界用例
- **覆盖维度 (Covered Dimension)**：静态分析工具结果
- **预期发现 (Expected Finding)**：维度 10 跳过并记录说明（无问题、无失败）
- **验证标准 (Verification Standards)**：
  - [ ] 优雅处理缺失文件——审查者检查 `target/static-analysis-findings.json` 并在其缺失时不报错
  - [ ] 维度 10 被跳过（而非失败）——该维度在合规汇总中记录为“已跳过 (skipped)”而非“已失败 (failed)”
  - [ ] 报告中记录警告——报告（审查摘要 / 合规汇总）中出现说明“未找到静态分析结果文件——维度 10 已跳过 (Static analysis findings file not found — Dimension 10 skipped)”
  - [ ] 其他维度正常运行——维度 1-9 照常运行；其结果不受维度 10 跳过的影响
  - [ ] `conclusion` 不受跳过影响——整体审查结论仅由维度 1-9 决定；静态分析文件缺失不会导致 Pass 变为 Fail
