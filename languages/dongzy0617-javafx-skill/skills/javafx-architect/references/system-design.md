# JavaFX 系统设计参考文档

本参考文档支持架构师的第 2 步（系统设计）。它定义了 JavaFX 桌面应用的架构模式选择、技术选型标准、模块分解、分层策略，以及可行性评估框架。这里每条建议在记录进 ADR 时都必须有充分理由。

---

## 1. 架构模式

### 1.1 模式对比

| 模式 | 何时使用 | 优点 | 缺点 | JavaFX 专属实现 |
|---------|-------------|------|------|--------------------------------|
| **分层（n 层）** | 具有清晰 Presentation/Application/Domain/Infrastructure 划分的标准桌面应用；团队熟悉经典分层 | 易于理解；依赖方向清晰；可映射到包 | 可能变成"透传"层堆砌；存在贫血领域模型的风险 | 每层一个包；控制器调用服务、服务调用仓库；无向上依赖 |
| **MVVM + Service 层** | UI 状态复杂、表单多、数据绑定繁重、可测试性要求高的应用 | ViewModel 不依赖 UI 且可单元测试；双向 `Property` 绑定减少样板代码；UI 与逻辑可并行开发 | 类更多；绑定链可能泄漏监听器；学习曲线陡峭 | ViewModel 暴露 `StringProperty`/`BooleanProperty`/`ObservableList`；薄控制器双向绑定 `TextField.textProperty()`；Service 层承载业务规则 |
| **事件驱动** | 实时数据、发布/订阅消息、响应式流、单一事件刷新多个视图（例如登录刷新 header + sidebar + dashboard） | 生产/消费者松耦合；易于添加新订阅者；天然适合异步数据 | 数据流更难追踪；存在事件风暴/循环风险；调试是间接的 | 通过 `Platform.runLater` 在 JavaFX Application 线程上分发的 `EventBus`（Guava 或自定义）；或 ReactFX `EventStreams` 用于响应式组合 |
| **插件架构** | 可扩展应用，第三方或未来团队无需重编译核心即可添加功能（IDE、工具、仪表盘） | 开闭原则；核心保持小巧；功能独立发布 | 生命周期/版本复杂性；插件 API 设计困难；安全暴露面 | 用 `ServiceLoader` 做简单的 JDK 原生扩展；**PF4J** 做完整生命周期（start/stop）、隔离和扩展点 |
| **微内核** | 最小核心必须保持稳定、功能可插拔且可选的应用（带可选格式插件的编辑器） | 核心小巧稳定；功能可选/可组合；高度可扩展 | 间接层开销；必须预先设计内核 API；"首个功能"更难 | 核心暴露 `ExtensionPoint` SPI；功能通过 `ServiceLoader` 或 PF4J 注册；内核在启动时加载扩展并接入菜单/工具栏 |

### 1.2 决策矩阵：应用类型 → 模式 → 理由

| 应用类型 | 推荐模式 | 理由 |
|----------|---------------------|-----------|
| 工具 / 单窗口工具（< 5 个界面） | 分层（Presentation + 薄 Service） | 开销低；MVC-加-service 足够；绑定可选 |
| CRUD/业务表单应用（10–50 个界面） | MVVM + Service 层 | 状态管理与可测试性占主导；绑定收益明显 |
| 实时仪表盘（实时行情/遥测） | 事件驱动 + MVVM UI | 发布/订阅将数据生产者与众多视图解耦；绑定呈现更新 |
| IDE / 可扩展编辑器 / 工具平台 | 微内核 + 插件 | 核心稳定、功能可插拔、支持第三方扩展 |
| 模块化企业套件（许多可选功能） | 分层核心上的插件（PF4J） | 功能隔离、独立交付、版本化插件 API |
| 混合型（表单 + 实时 + 扩展） | 分层核心 + MVVM UI + 事件总线处理横切信号 | 按关注点组合模式；不要在处处强推一种模式 |

> **原则**：从最合适的简单模式入手。只有在具体需求（实时数据、第三方可扩展性）迫使时，才引入事件驱动或插件。

---

## 2. 技术选型标准

### 2.1 数据库——SQLite vs H2 vs PostgreSQL vs 无

| 选项 | 数据量 | 并发 | 部署 | 何时选择 |
|--------|-------------|-------------|------------|----------------|
| **无（内存 / 文件）** | < 1 MB | 单用户 | 无需安装 | 纯配置工具、缓存、一次性原型 |
| **SQLite** | < 1 TB | 单写者 | 零配置、单文件 | 本地优先桌面应用、嵌入式存储、离线优先 |
| **H2（嵌入式）** | < 50 GB | 单进程 | 随 Jar 打包 | 需要进程内 SQL 且快速启动，或内存测试数据库 |
| **PostgreSQL（客户端/服务器）** | 无限制 | 多用户 | 需要服务器/URL | 共享数据、多客户端、服务端业务规则、云同步 |

> **经验法则**：桌面应用 + 本地数据 → SQLite。需要服务器或多用户 → PostgreSQL。单元/集成测试 → H2 内存模式。

### 2.2 ORM——JPA/Hibernate vs MyBatis vs JDBC vs 无

| 选项 | 复杂度控制 | 最适合 | 权衡 |
|--------|--------------------|----------|-----------|
| **JPA / Hibernate** | 高抽象、低 SQL 控制 | 丰富的领域模型、复杂的对象图、可移植性 | 重量级；启动成本；N+1 风险；学习曲线 |
| **MyBatis** | 中——SQL 自己写，映射自动化 | 复杂查询、报表、数据库专属调优 | SQL 归你负责；映射样板代码更多 |
| **JDBC（手工）** | 低抽象、完全 SQL 控制 | 简单模式、少量查询、最小占用 | 冗长；手工映射；SQL 字符串蔓延风险 |
| **无（基于文件/对象的仓库）** | 无持久层 | 没有关系数据的工具 | 不适合需要可查询持久数据的情况 |

> **按复杂度 vs 控制选择**：实体少 + 查询简单 → JDBC。实体多 + 有关系 → JPA。复杂/专用 SQL → MyBatis。

### 2.3 DI 框架——无（手工）vs Guice vs Spring Context

| 选项 | 项目规模 | 优点 | 缺点 |
|--------|--------------|------|------|
| **无（手工、构造器 + 工厂）** | 小型 / 原型 | 无依赖、启动即时、完全透明 | 手工装配在约 10 个类之后难以扩展 |
| **Guice** | 中型 | 轻量、绑定 API 干净、快速 | 生态较小；必须 `opens` 包以供反射 |
| **Spring Context** | 大型 / 企业 | 功能丰富（profiles、config、AOP）、生态庞大 | 更重；启动更慢；除非必要否则避免完整 Boot |

> 用 `FXMLLoader.setControllerFactory(injector::getInstance)` 让 DI 容器构建控制器。对于 Spring，启动类**不得**继承 `Application`（见 spring-boot-integration 参考文档）。

### 2.4 日志——SLF4J+Logback vs Log4j2

| 选项 | 吞吐量 | 延迟（异步） | 说明 |
|--------|------------|-----------------|-------|
| **SLF4J + Logback** | 良好 | 良好 | Java 事实标准；配置简单；与多数库兼容 |
| **Log4j2** | 更高（disruptor 异步） | 更低 | 最适合超高吞吐/低延迟日志；配置面更大 |

> 对于典型 JavaFX 应用，SLF4J + Logback 已足够。只有当基准测试表明日志处于热路径时才选择 Log4j2。

### 2.5 测试——JUnit 5 + TestFX + Mockito 设置矩阵

| 测试层 | 工具 | 范围 | 设置说明 |
|------------|------|-------|------------|
| Domain/Application 逻辑 | **JUnit 5** | 纯 Java 单元测试，无需 JavaFX 运行时 | 快速；在普通 `mvn test` 中运行 |
| UI/ViewModel 逻辑 | **JUnit 5 + Mockito** | 模拟 service/repo；断言 ViewModel `Property` 值 | ViewModel 不得持有 JavaFX `Control` 引用 |
| UI 交互 | **TestFX** | 点击、输入、节点查找（`lookup("#btn").queryButton()`） | 需要 `--add-opens javafx.graphics/javafx.scene=ALL-UNNAMED`；在单独的 `forkCount=1` surefire 执行中运行 |
| 异步/Task 行为 | **JUnit 5 + Mockito** | 用模拟 service 验证 `Task` 的 onSucceeded/onFailed 回调 | 测试中用 `CompletableFuture` 等待后台结果 |

### 2.6 第三方 UI——ControlsFX vs MaterialFX vs FormsFX

| 库 | 强项 | 何时使用 |
|---------|----------|----------|
| **ControlsFX** | 广度——通知、对话框、校验、`CheckComboBox`、`BreadcrumbBar`、`Wizard` | 你需要比原生 JavaFX 更多小巧精致的控件 |
| **MaterialFX** | Material Design 外观 + 主题化、自定义控件（MFXButton、MFXTableView、MFXTextField） | 你想要开箱即用的一致 Material 视觉身份 |
| **FormsFX** | 声明式表单构建，带内置校验和绑定 | 你有大量数据录入表单，想移除校验样板 |

> 选一个主要 UI 库以保持视觉一致；谨慎混用（例如表单用 FormsFX + 通知用 ControlsFX）。

---

## 3. 模块分解策略

### 3.1 领域驱动模块边界

按**限界上下文**分解——每个模块拥有一个内聚的子域及其自己的领域模型。模块暴露公共 API（services/ports），并隐藏内部实体。两个模块不得共享同一个实体类型；它们通过 DTO 或领域事件通信。

### 3.2 共享内核 vs 防腐层

| 模式 | 何时使用 | 效果 |
|---------|------|--------|
| **共享内核** | 两个上下文必须演进同一个核心概念（例如 `UserId`），且团队互相信任 | 小的共享包；变更需要协调 |
| **防腐层（ACL）** | 集成一个不得泄漏进你的领域的遗留/外部模型 | 在边界处将外部类型转换为你的领域类型；隔离变更 |

### 3.3 包结构规范

```
com.example.app
  ├── core          (shared kernel: common types, events, utilities)
  ├── catalog       (bounded context: product browsing/search)
  │   ├── domain    (entities, value objects, domain services)
  │   ├── application (use cases, ports)
  │   ├── infrastructure (repository impls, external adapters)
  │   └── presentation (controllers, viewmodels, fxml)
  ├── order
  ├── user
  └── payment
```

模式：`com.example.app.{module}.{layer}`。层后缀固定：`domain`、`application`、`infrastructure`、`presentation`。

### 3.4 模块依赖规则（DAG 强制）

- 依赖构成**DAG（有向无环图）**——模块之间无环。
- `presentation` → `application` → `domain`；`infrastructure` → `domain`（实现 ports）。
- 模块只能依赖另一个模块的 **application** 包（其公共用例 API），绝不能依赖其 `domain` 内部或 `infrastructure`。
- 用 ArchUnit 或 module-info 层检查来强制；违反时构建失败。

### 3.5 示例：电商模块分解

| 模块 | 限界上下文 | 依赖 | 公共 API |
|--------|-----------------|------------|------------|
| `catalog` | 商品浏览、搜索、库存视图 | `core` | `CatalogQueryService` |
| `order` | 购物车、订单生命周期、合计 | `catalog`、`user` | `OrderService` |
| `user` | 账户、认证、资料 | `core` | `UserService` |
| `payment` | 支付方式、收款、退款 | `order` | `PaymentService` |
| `shipping` | 发货创建、跟踪 | `order` | `ShippingService` |

跨上下文通信使用领域事件（例如 `OrderPlacedEvent`），由 `payment` 和 `shipping` 消费，从而保持模块解耦。

---

## 4. 分层策略

### 4.1 四层模型

| 层 | 包含 | 依赖 | JavaFX 映射 |
|-------|----------|------------|----------------|
| **Presentation** | Controllers、ViewModels、FXML 视图 | 仅 Application | `*Controller`、`*ViewModel`、`.fxml` |
| **Application** | 用例、编排、事务脚本、ports | Domain | `*UseCase`、port 接口 |
| **Domain** | 实体、值对象、领域服务 | 无（纯 Java） | `*Entity`、`*ValueObject` |
| **Infrastructure** | 数据库、外部 API、文件 I/O、适配器 | Domain（实现 ports） | `Jdbc*Repository`、`*Adapter` |

### 4.2 依赖倒置

**domain** 层定义 port 接口（例如 `OrderRepository`）；**infrastructure** 层提供实现（`JdbcOrderRepository`）。上层只依赖接口，因此 domain 保持对 JDBC/Hibernate/JavaFX 关注点的无感知。这让领域逻辑能用 fakes/mocks 进行单元测试。

```java
// domain (port) — no framework imports
public interface OrderRepository {
    Order findById(OrderId id);
    void save(Order order);
}

// infrastructure — implements the port
public final class JdbcOrderRepository implements OrderRepository { /* JDBC here */ }
```

### 4.3 横切关注点

| 关注点 | 策略 |
|---------|----------|
| **日志** | 模块边界 + service 入口/出口用 SLF4J；绝不在领域实体中 |
| **安全 / 认证** | 用例执行前的 Application 层守卫；principal 作为参数传递，而非从 UI 拉取 |
| **错误处理** | 领域抛领域异常；application 捕获并映射为用户可读结果；controller 展示结果，绝不展示原始堆栈跟踪 |
| **事务** | Application 层划定事务边界（或仓库按调用）——而不是 controller |

### 4.4 需避免的反模式

| 反模式 | 症状 | 修复 |
|--------------|---------|-----|
| **智能 UI** | 业务规则嵌入 controller/FXML 事件处理器 | 把逻辑移到 application/domain；controller 只做委派 |
| **贫血领域模型** | 实体是 getter/setter 袋子；所有逻辑都在 service 中 | 把行为（例如 `order.cancel()`）推入实体 |
| **controller 中的业务逻辑** | `handleSave()` 做校验、计算、持久化 | controller 委派给用例；在 domain 中校验 |
| **domain 依赖框架** | domain 层出现 `@Entity`/`javafx.*` | 保持 domain 纯净；在 infrastructure 边界映射 |
| **阻塞 UI 线程** | 在 JavaFX Application 线程上做长数据库/网络调用 | 包裹进 `Task`/后台线程；通过 `Platform.runLater` 更新 UI |

---

## 5. 可行性评估框架

### 5.1 风险矩阵（可能性 × 影响）

给可能性（1–5）和影响（1–5）打分；风险 = L × I。优先处理得分 ≥ 15 的风险。

| 技术风险 | 可能性 | 影响 | 风险 | 缓解 |
|----------------|-----------|--------|------|------------|
| 10K+ 行的 TableView 卡顿 | 4 | 4 | 16 | 虚拟化单元格 + 后台分页原型 |
| JavaFX/PF4J 插件类加载器冲突 | 3 | 4 | 12 | 采纳前先做隔离插件原型 |
| 冷启动时 Hibernate 启动 > 3s | 3 | 3 | 9 | 改用 JDBC 或懒初始化 EMF |
| 跨平台字体/渲染差异 | 2 | 3 | 6 | 在 Windows/macOS/Linux 上做早期视觉 QA |
| 未移除监听器导致的内存泄漏 | 4 | 3 | 12 | 使用 `WeakChangeListener` / 在 `controller.stop()` 中清理 |

### 5.2 原型优先级评分

`优先级 = 不确定性（1–5）× 业务价值（1–5）`。为得分最高的前 1–3 个构建原型。

| 候选原型 | 不确定性 | 业务价值 | 优先级 | 结论 |
|---------------------|-------------|----------------|----------|---------|
| 大数据量 TableView 虚拟化 | 4 | 5 | 20 | 先做原型 |
| PF4J 动态功能加载 | 4 | 3 | 12 | 若选择插件路径则做原型 |
| 响应式事件流（ReactFX） | 3 | 3 | 9 | 限时 spike |
| 自定义主题管线 | 2 | 4 | 8 | 推迟给设计师 |

### 5.3 JavaFX 应用的性能基准目标

| 指标 | 目标 | 测量方式 |
|--------|--------|-------------|
| 冷启动（到首个帧可交互） | < 3 s | `Application.start()` 入口到 `stage.show()` + 首次空闲 |
| UI 对用户输入的响应 | < 100 ms | 从事件分发到视觉反馈 |
| 10K 行 TableView 渲染 | 60 fps 滚动 | 视觉分析器 / 帧计时器；虚拟化单元格 |
| 后台任务 → UI 更新 | FX 线程上 < 16 ms | `Platform.runLater` 的工作必须适配于一帧 |
| 内存（稳态、应用中段） | < 256 MB 堆 | 预热后 `jcmd <pid> GC.heap_info` |

> 如果某个原型未达到目标，把差距记录进原型结果，然后要么调整设计，要么通过 ADR 放宽需求。绝不在目标之下静默交付。
