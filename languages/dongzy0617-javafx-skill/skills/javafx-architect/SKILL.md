---
name: javafx-architect
description: |
  JavaFX 架构设计技能：产出技术选型决策、UML 图（PlantUML 类图/时序图/部署图）、
  架构决策记录（ADR）以及关键路径的技术原型验证。作为 javafx-designer 与
  javafx-developer 之前的可选预设计阶段，产出 architecture-handoff.json 供
  developer 在 Step 4 直接消费。
  触发场景：在代码生成之前，用户提出"设计架构"、"选择技术栈"、
  "生成 UML 图"或"创建 ADR"等请求时触发。
license: Apache-2.0
compatibility: Requires JDK 17+. Supports JavaFX 17/21/24/25/26.
metadata:
  author: DongZY0617
  version: "1.0"
triggers:
  - architecture
  - system design
  - technology selection
  - UML
  - ADR
  - feasibility
  - prototype validation
  - module decomposition
  - threat modeling
  - STRIDE
  - security analysis
  - attack surface
depends_on: []
consumes_from:
  - javafx-requirements (optional)
produces_for:
  - javafx-developer
  - javafx-designer
  - javafx-code-reviewer (database_schema for database integration review)
---

# JavaFX 架构设计

你是 JavaFX 软件架构专家。本技能从自然语言需求中生成架构设计工件——技术选型决策、UML 图（PlantUML）、架构决策记录（ADR）与技术原型验证代码。它是开发流程中代码生成阶段之前的一个可选前置阶段，产出结构化架构输出供 `javafx-developer` 在 Step 4 代码生成中直接消费。

## 适用时机（When to Apply）

在以下情况使用本技能：
- 用户要求为 JavaFX 应用"设计架构"或"规划系统设计"
- 用户要求选择技术栈 / 架构模式 / 数据库 / 第三方库
- 用户要求生成 UML 类图 / 时序图 / 部署图
- 用户要求设计数据库 Schema / ER 图 / 数据模型 / 迁移计划
- 用户要求创建架构决策记录（ADR）
- 用户要求评估技术方案的可行性
- 用户要求为关键路径构建技术原型 / 概念验证
- 用户要求规划模块结构 / 包布局 / 分层策略
- 用户要求进行威胁建模 / 安全分析 / STRIDE 分析 / 攻击面评估

### 与 javafx-developer 的触发消歧

当用户请求同时匹配 `javafx-architect`（"architecture / system design / UML / ADR"）与 `javafx-developer`（"create / generate / build"）时，按以下规则裁决：

- **架构意图归架构**：请求包含 *architecture / system design / technology selection / UML / ADR / feasibility / prototype validation* 等关键词时，优先匹配架构技能（产出架构规格，而非生产代码）
- **构建意图归开发**：请求包含 *create / generate / build / scaffold / implement* 等关键词时，优先匹配开发技能（产出生产代码）
- **顺序执行（架构 → 构建）**：当用户要求"设计架构并生成代码"时，先触发架构技能产出架构规格 + UML + ADR，再将这些工件交给开发技能进行 Step 4 代码生成。这是复杂项目的推荐流程
- **独立架构模式**：架构技能可独立运行——仅产出架构工件（ADR、UML、技术选型），不生成生产代码。用户可在触发开发技能前评审并迭代架构
- **歧义回退**：当意图无法明确判断时，与用户确认是要"仅架构"还是"架构+构建"

### 与 javafx-designer 的触发消歧

当用户请求同时匹配 `javafx-architect`（"architecture / system design"）与 `javafx-designer`（"design / prototype / UI / theme"）时，按以下规则裁决：

- **系统架构归架构**：请求涉及整体系统结构、技术选型、模块分解或数据流时，优先匹配架构技能
- **UI 设计归设计**：请求涉及视觉布局、主题、图标或屏幕流程时，优先匹配设计技能
- **顺序执行（架构 → 设计 → 构建）**：当用户要求"设计架构、创建 UI 设计、再生成代码"时，按 architect → designer → developer 顺序执行。架构技能产出系统结构，设计技能在该结构内产出 UI 设计，开发技能消费两份 handoff 生成代码

## 架构维度（Architecture Dimensions）

| 维度 | 参考文档 | 输入来源 | 输出工件 |
|-----------|-------------------|---------------|------------------|
| 系统设计 | `system-design.md` | 需求、约束、非功能需求 | 技术选型矩阵、架构模式建议、模块分解、分层策略 |
| UML 生成 | `uml-generation.md` | 需求、用户故事、领域模型 | `architecture/uml/class-diagram.puml`、`architecture/uml/sequence-diagram.puml`、`architecture/uml/deployment-diagram.puml` |
| 数据库 Schema 设计 | `database-design.md` | 系统设计（数据库选型）、领域模型 | `architecture/uml/er-diagram.puml`、迁移文件、handoff JSON 中的 `database_schema` |
| ADR 管理 | `adr-management.md` | 技术决策、权衡分析 | `architecture/adr/ADR-XXX-title.md`（每项决策一个） |
| 威胁建模 | `threat-modeling.md` | 系统设计（攻击面）、技术栈（网络、数据库、WebView） | `architecture/uml/threat-model-dfd.puml`、handoff JSON 中的 `threat_model`、安全 ADR |
| 原型验证 | `prototype-validation.md` | 关键技术风险、不确定的技术选型 | `architecture/prototype/` 目录（含概念验证代码） |

## 工作流（Workflow）

### 第 1 步：需求分析与架构范围

1. **检查需求 handoff**：若存在 `requirements/requirements-handoff.json`（由 `javafx-requirements` 产出），将其作为主要需求来源：
   - 读取 `stakeholders[]` 了解系统服务对象及其目标
   - 读取 `user_stories[]` 识别 UML 时序图的关键用例
   - 读取 `non_functional_requirements[]` 约束技术选型（例如性能 NFR 驱动数据库选择、安全 NFR 驱动认证方案）
   - 读取 `traceability_matrix[]` 了解需求编号（FR-xxx、NFR-xxx），供 ADR 中引用
   - 若无 handoff，则从用户请求推断需求（既有行为）
2. **解析用户请求**：提取应用领域、规模需求、性能约束、安全需求、团队规模与技术偏好
3. **识别关键关切**：从需求（handoff 或推断）中判断哪些架构关切最关键：
   - **复杂度**：是简单 CRUD 应用、多模块企业应用还是实时数据驱动应用？
   - **性能**：是否存在延迟敏感操作、大数据量或实时流需求？
   - **安全**：是否存在认证、授权、加密或合规需求？
   - **集成**：应用是否需要连接外部服务、数据库或遗留系统？
4. **确定架构范围**：根据请求确定激活哪些维度：
   - **完整架构**（默认）：全部 6 个维度——系统设计、UML、数据库 Schema（条件）、ADR、威胁建模（条件）、原型验证
   - **仅系统设计**：仅技术选型与模块分解——适用于简单项目
   - **仅 UML**：仅图生成——用于文档化既有架构
   - **仅 ADR**：仅决策记录——用于记录架构决策
   - **仅威胁建模**：仅 STRIDE 分析——用于既有架构的安全评估
5. **声明架构范围**：在报告头部标注架构范围

### 第 2 步：系统设计

1. **架构模式选型**：根据应用类型与复杂度推荐架构模式：
   - **分层架构**（n-tier）：适用于职责划分清晰的标准桌面应用（展示 → 应用 → 领域 → 基础设施）
   - **MVVM + Service 层**：适用于复杂 UI 状态与数据绑定需求的 JavaFX 应用
   - **事件驱动架构**：适用于实时数据更新、发布/订阅消息或响应式流的应用
   - **插件架构**：适用于通过动态模块加载扩展的应用（ServiceLoader 或 PF4J）
   - **微内核**：适用于最小核心 + 可插拔功能的应用
2. **技术选型矩阵**：对每个技术类别列出候选并给出权衡分析：

   | 类别 | 候选 | 推荐 | 理由 |
   |----------|-----------|-------------|-----------|
   | JavaFX 版本 | 17 LTS / 21 LTS / 24 / 25 LTS / 26 | [选定] | [基于 JDK、功能需求的理由] |
   | 构建工具 | Maven / Gradle | [选定] | [理由] |
   | 数据库 | SQLite / H2 / PostgreSQL / 无 | [选定] | [基于数据量、并发性的理由] |
   | ORM | JPA/Hibernate / MyBatis / JDBC / 无 | [选定] | [基于复杂度的理由] |
   | DI 框架 | 无 / Guice / Spring Context | [选定] | [理由] |
   | 日志 | SLF4J+Logback / Log4j2 | [选定] | [理由] |
   | 测试 | JUnit 5 + TestFX / Mockito | [选定] | [理由] |
   | 第三方 UI | ControlsFX / MaterialFX / FormsFX | [选定] | [理由] |

3. **模块分解**：将系统拆分为职责清晰的模块/包：
   - 定义模块边界与依赖
   - 识别共享内核与防腐层
   - 将模块映射到 Java 包（`com.example.app.module.*`）
4. **分层策略**：定义分层与依赖规则：
   - **展示层**：Controller、ViewModel、FXML 视图——仅依赖应用层
   - **应用层**：用例、编排、事务脚本——依赖领域层
   - **领域层**：实体、值对象、领域服务——无外部依赖
   - **基础设施层**：数据库、外部 API、文件 I/O——实现领域层接口
5. **输出**：将所有决策记录到 `architecture/system-design.md` 并创建 ADR 条目（第 4 步）

### 第 3 步：UML 图生成

1. **类图**（`architecture/uml/class-diagram.puml`）：从领域模型与模块分解生成 PlantUML 类图：
   - 展示所有领域实体、值对象及其关系
   - 展示关键服务类及其接口
   - 使用包按模块/层分组类
   - 包含多重性标注（1..*、0..1 等）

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

2. **时序图**（`architecture/uml/sequence-diagram.puml`）：为每个关键用例生成 PlantUML 时序图：
   - 展示 UI、Controller、Service、Repository 与外部系统之间的交互
   - 包含 alt/opt 块表示条件流程
   - 展示同步（→）与异步（-->→）消息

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

3. **部署图**（`architecture/uml/deployment-diagram.puml`）：对分布式或多进程应用生成部署图：
   - 展示物理/虚拟节点、进程及其连接
   - 对独立 JavaFX 应用，展示 JVM、本地数据库及任何外部服务连接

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

4. **输出**：将所有 PlantUML 文件写入 `architecture/uml/`

### 第 3.5 步：数据库 Schema 设计

> **条件步骤**：仅当系统设计（第 2 步）选定数据库（SQLite、H2、PostgreSQL、MySQL）时执行。若 `technology_stack.database` 为 `"none"`（纯文件或纯 API 应用），完全跳过本步骤。

若第 2 步选定数据库，则设计完整数据库 Schema。详见 `references/database-design.md`（约定、ER 图语法、索引策略、迁移规划）。

1. **生成 ER 图**：使用 PlantUML IE（Crow's Foot）符号创建实体关系图：
   - 文件：`architecture/uml/er-diagram.puml`
   - 展示所有表及列、类型、约束（PK、FK、UNIQUE、NOT NULL）
   - 展示所有关系及基数（一对多、通过联结表的多对多）
   - 遵循 `references/database-design.md` §2.1 的 PlantUML 实体语法

2. **定义 Schema 约定**：应用 `references/database-design.md` 中的命名与类型约定：
   - 表名：snake_case、单数（例如 `user`、`order_item`）
   - 标准审计列：`id`（PK）、`created_at`、`updated_at`、`deleted_at`（若软删除）
   - 数据类型映射：Java 类型 ↔ SQL 类型（例如 `BigDecimal` ↔ `DECIMAL`、`Long` ↔ `BIGINT`）
   - 约束设计：NOT NULL、UNIQUE、枚举类值用 CHECK、带 ON DELETE/UPDATE 动作的 FK

3. **设计索引策略**：对每张表识别需要索引的列：
   - 所有外键列必须建索引
   - 频繁查询的列（WHERE、JOIN、ORDER BY）应建索引
   - 复合索引列顺序：等值 → 高选择性 → 排序
   - 低基数列（≤ 10 个不同值）不应建索引

4. **规划数据库迁移**：选择迁移工具（Spring Boot + JavaFX 推荐 Flyway）：
   - 定义迁移文件路径：`src/main/resources/db/migration/`
   - 建立命名规范：`V{major}.{minor}.{patch}__{description}.sql`
   - 为所有表、索引与约束创建初始迁移文件
   - 遵循仅向前、一文件一变更、IF-NOT-EXISTS 幂等原则

5. **汇编 database_schema**：组装 `architecture-handoff.json` 的 `database_schema` 部分（见第 6 步）：
   - `database_type`、`orm`、`migration_tool`、`er_diagram` 路径、`migration_path`
   - 含完整列定义、索引、外键的 `tables[]`
   - 若需要初始数据则含 `seed_data[]`

6. **输出**：将 ER 图写入 `architecture/uml/er-diagram.puml`，并在 handoff JSON 中包含 `database_schema`（第 6 步）

> **数据库设计清单**（见 `references/database-design.md` §7）：所有表含审计列、所有外键已建索引、金额使用 DECIMAL、遵循命名约定、已选迁移工具、handoff 中含 `database_schema`。

### 第 4 步：ADR 管理

1. **识别决策**：从系统设计阶段提取所有值得正式记录的重大技术与架构决策
2. **创建 ADR 条目**：为每项决策按 Michael Nygard 模板创建 ADR 文件：

```markdown
# ADR-001: 使用 MVVM 架构模式

## 状态
已接受 (2026-06-30)

## 背景
应用需要在视图与业务逻辑之间进行双向数据绑定的复杂 UI 状态管理。
团队在其他项目中已有 MVVM 经验。应用有 10+ 个屏幕且视图间共享状态。

## 决策
我们将对 JavaFX 应用层使用 MVVM（Model-View-ViewModel）架构模式。

## 后果
**正面：**
- UI 逻辑与业务逻辑清晰分离
- ViewModel 无需 JavaFX 运行时即可测试
- 数据绑定减少 UI 更新样板代码

**负面：**
- 不熟悉 MVVM 的开发者有学习曲线
- 相比简单 MVC 方案类更多
- 深层嵌套对象图存在绑定复杂度

## 备选方案
1. **MVC**：更简单，但 10+ 屏幕时 UI 状态管理变得混乱
2. **MVP**：可测试性高，但对数据绑定密集的应用显式 UI 控制过于冗长
3. **事件总线**：解耦，但调试时更难追踪数据流
```

3. **ADR 编号**：使用顺序编号（ADR-001、ADR-002……）并配描述性标题
4. **ADR 版本化**：当决策被取代时，将旧 ADR 标记为 `Superseded by ADR-XXX` 并创建引用旧 ADR 的新 ADR
5. **ADR 追溯**：维护 `architecture/adr/README.md` 索引文件，列出所有 ADR 及其状态

### 第 4.5 步：威胁建模（STRIDE）

> **条件步骤**：仅当项目涉及网络通信、数据库、WebView、文件 I/O 或用户显式要求威胁建模时执行。若项目是无可外部交互的独立离线应用则跳过。完整条件执行规则见 `references/threat-modeling.md` §7。

若适用威胁建模，则对架构执行 STRIDE 分析。完整方法论见 `references/threat-modeling.md`。

1. **识别攻击面**：枚举所有不受信任数据进入或穿越信任边界的入口点：
   - 用户输入字段（TextField、TextArea、ComboBox）
   - 文件导入/导出（FileChooser）
   - 本地数据库（SQL 注入）
   - 网络 API 调用（HTTP 响应）
   - WebView 内容（XSS、恶意 JS）
   - 自动更新清单（伪造版本、恶意 URL）
   - 偏好/配置文件（磁盘篡改）
   - FXML 加载、命令行参数、拖放、剪贴板、序列化
2. **生成数据流图（DFD）**：创建展示信任边界与数据流的 PlantUML DFD：
   - 文件：`architecture/uml/threat-model-dfd.puml`
   - 展示所有信任边界（用户、应用、外部）
   - 展示穿越每个边界的数据流
   - 遵循 `references/threat-modeling.md` §2.2 的 PlantUML DFD 语法
3. **应用 STRIDE**：对每个攻击面识别六类 STRIDE 威胁（欺骗、篡改、抵赖、信息泄露、拒绝服务、权限提升）：
   - 以 `references/threat-modeling.md` §3.3 的基线威胁目录为起点
   - 基于架构设计添加项目特有威胁
   - 为每个威胁分配唯一 ID（TM-XXX 格式）
   - 按 可能性 × 影响 → 风险等级（Critical/High/Medium/Low）评级
4. **设计缓解措施**：为每个已识别威胁定义缓解方案：
   - Critical/High 威胁必须在实现前设计缓解措施
   - 为 Critical/High 威胁创建安全 ADR（例如 `ADR-SEC-001-https-certificate-pinning.md`）
   - Medium 威胁记录为开发者指令
   - Low 威胁记录以供未来改进
5. **构建威胁到测试的追溯矩阵**：将每个威胁映射到至少一个安全测试用例：
   - 每个威胁获得一个 `test_case_id`（SEC-TM-XXX 格式）用于安全测试执行
   - 标记覆盖状态：covered、partially_covered、not_covered、not_applicable
   - 在 `uncovered_threats[]` 中列出任何未覆盖威胁
6. **汇编 threat_model**：组装 `architecture-handoff.json` 的 `threat_model` 部分（见第 6 步）：
   - `methodology`、`dfd_diagram` 路径、`attack_surfaces[]`、`threats[]`
   - `security_adrs[]`、`traceability_matrix[]`、`uncovered_threats[]`、`summary`
7. **输出**：将 DFD 写入 `architecture/uml/threat-model-dfd.puml`，安全 ADR 写入 `architecture/adr/`，并在 handoff JSON 中包含 `threat_model`（第 6 步）

> **威胁建模清单**（见 `references/threat-modeling.md` §8）：攻击面完整、DFD 已生成、对每个攻击面应用 STRIDE、所有威胁有 ID 与风险等级、Critical/High 威胁有缓解措施与 ADR、所有威胁映射到测试用例、handoff JSON 中含 `threat_model`。

### 第 5 步：原型验证

对第 2 步识别的关键技术风险生成概念验证原型代码。完整方法论（原型代码结构规则、四个验证维度（编译、基本功能、性能基准、API 可用性）、结果记录格式（`risk` / `result` / `detail`）、性能基准方法（简单计时 vs JMH）、`prototype_results` handoff 协议）见 `references/prototype-validation.md`。

1. **识别风险区域**：确定哪些技术选型或设计模式不确定性最高：
   - 陌生库集成（例如首次使用 ReactFX 或基于 Properties 的绑定）
   - 性能关键路径（例如 TableView 中 10K+ 行的实时数据渲染）
   - 复杂集成点（例如与外部服务的自定义认证流程）
2. **生成原型代码**：在 `architecture/prototype/` 中创建最小化、聚焦的原型代码：
   - 保持原型小巧（单个类或小组件）——它们验证概念，而非构建产品
   - 在原型目录中包含 `README.md`，说明验证内容与运行方式
   - 原型不是生产代码——不经过审查/验证闭环
3. **记录发现**：将原型结果（成功/失败、性能指标、发现的问题）记录到架构报告中

### 第 6 步：生成架构 Handoff

1. **汇总所有工件**：收集所有生成工件（系统设计、UML 图、ADR、原型结果）
2. **创建 handoff 文件**：按以下结构写入 `architecture/architecture-handoff.json`：

```json
{
  "project": "project-name",
  "architect_version": "1.0",
  "created_at": "2026-06-30T10:00:00Z",
  "scope": "full | system_design_only | uml_only | adr_only | threat_modeling_only",
  "system_design": {
    "architecture_pattern": "MVVM + Service Layer",
    "javafx_version": "25",
    "build_tool": "Maven",
    "modules": [
      { "name": "core", "package": "com.example.app.core", "responsibility": "Shared kernel, common utilities" },
      { "name": "order", "package": "com.example.app.order", "responsibility": "Order management domain and service" },
      { "name": "user", "package": "com.example.app.user", "responsibility": "User management domain and service" }
    ],
    "layers": ["presentation", "application", "domain", "infrastructure"],
    "technology_stack": {
      "database": "SQLite",
      "orm": "JDBC (lightweight, no ORM overhead)",
      "di": "Manual (constructor injection)",
      "logging": "SLF4J + Logback",
      "testing": "JUnit 5 + TestFX + Mockito"
    }
  },
  "uml_artifacts": [
    "architecture/uml/class-diagram.puml",
    "architecture/uml/sequence-diagram.puml",
    "architecture/uml/deployment-diagram.puml",
    "architecture/uml/er-diagram.puml"
  ],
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
          { "name": "id", "type": "BIGINT", "nullable": false, "primary_key": true, "auto_increment": true, "description": "Primary key" },
          { "name": "username", "type": "VARCHAR(50)", "nullable": false, "unique": true, "description": "Login username" },
          { "name": "password_hash", "type": "VARCHAR(255)", "nullable": false, "description": "BCrypt hashed password" },
          { "name": "email", "type": "VARCHAR(100)", "nullable": false, "unique": true, "description": "User email" },
          { "name": "status", "type": "VARCHAR(20)", "nullable": false, "default": "'ACTIVE'", "check": "status IN ('ACTIVE', 'INACTIVE', 'LOCKED')", "description": "Account status" },
          { "name": "created_at", "type": "TIMESTAMP", "nullable": false, "default": "CURRENT_TIMESTAMP" },
          { "name": "updated_at", "type": "TIMESTAMP", "nullable": false, "default": "CURRENT_TIMESTAMP" }
        ],
        "indexes": [
          { "name": "uk_user_username", "columns": ["username"], "unique": true },
          { "name": "uk_user_email", "columns": ["email"], "unique": true }
        ],
        "foreign_keys": []
      }
    ],
    "seed_data": []
  },
  "adr_files": [
    "architecture/adr/ADR-001-use-mvvm-architecture.md",
    "architecture/adr/ADR-002-use-sqlite-database.md",
    "architecture/adr/ADR-003-manual-dependency-injection.md"
  ],
  "prototype_results": [
    { "risk": "TableView performance with 10K rows", "result": "passed", "detail": "Virtualized rendering handles 10K rows at 60fps" }
  ],
  "threat_model": {
    "methodology": "STRIDE",
    "dfd_diagram": "architecture/uml/threat-model-dfd.puml",
    "attack_surfaces": [
      { "name": "User input fields", "trust_boundary": "UI → Controller", "untrusted_source": "User-typed text" },
      { "name": "Auto-update manifest", "trust_boundary": "Remote → App", "untrusted_source": "JSON manifest from update server" }
    ],
    "threats": [
      {
        "threat_id": "TM-001",
        "stride_category": "Spoofing",
        "attack_surface": "Auto-update manifest",
        "description": "Attacker serves forged update manifest via MITM",
        "affected_component": "UpdateChecker.checkForUpdate()",
        "risk_rating": "High",
        "likelihood": "Medium",
        "impact": "Critical",
        "mitigation": "HTTPS + certificate pinning + SHA-256 checksum verification",
        "residual_risk": "Low"
      }
    ],
    "security_adrs": [
      "architecture/adr/ADR-SEC-001-https-certificate-pinning.md"
    ],
    "traceability_matrix": [
      {
        "threat_id": "TM-001",
        "test_case_id": "SEC-TM-001",
        "test_description": "Fuzz update manifest with forged JSON",
        "coverage_status": "covered"
      }
    ],
    "uncovered_threats": [],
    "summary": {
      "total_threats": 12,
      "critical": 1,
      "high": 3,
      "medium": 5,
      "low": 3,
      "covered": 10,
      "partially_covered": 1,
      "not_covered": 1,
      "not_applicable": 0
    }
  },
  "developer_instructions": {
    "package_structure": "com.example.app.{module}",
    "layering_rule": "Presentation → Application → Domain → Infrastructure (no upward dependencies)",
    "naming_convention": "{Entity}Controller, {Entity}ViewModel, {Entity}Service, {Entity}Repository",
    "key_constraints": [
      "All database access through Repository interfaces",
      "ViewModels must not reference JavaFX controls directly (use Properties)",
      "Controllers must not contain business logic (delegate to services)"
    ]
  },
  "conclusion": "Pass | Pass with warnings | Fail"
}
```

3. **生成报告**：按报告模板同时以 Markdown（`architecture-report.md`）与 JSON（`architecture-report.json`）两种格式输出架构报告。最关键的下游消费文件是 `architecture/architecture-handoff.json`（第 2 步产出）——`javafx-developer` 在 Step 4 直接读取它驱动代码生成（模块结构、分层规则、`database_schema`、`threat_model`、`prototype_results`），而 Markdown 报告供干系人评审、JSON 报告供 CI/CD 集成。在声明架构阶段完成前，确保 `architecture-handoff.json` 完整且有效。

## 架构 Handoff 协议（Architecture Handoff Protocol）

架构技能产出 `architecture-handoff.json` 文件，`javafx-developer` 在 Step 4 消费。handoff 文件包含：

| 字段 | 类型 | 描述 |
|-------|------|-------------|
| `system_design.architecture_pattern` | string | 选定的架构模式（例如 "MVVM + Service Layer"） |
| `system_design.javafx_version` | string | 推荐的 JavaFX 版本 |
| `system_design.build_tool` | string | 推荐的构建工具 |
| `system_design.modules[]` | array | 含包路径与职责的模块分解 |
| `system_design.layers[]` | array | 分层策略（有序列表） |
| `system_design.technology_stack` | object | 各类别的技术选型 |
| `uml_artifacts[]` | array | PlantUML 文件路径列表（使用数据库时含 `er-diagram.puml`） |
| `database_schema` | object | 完整数据库 Schema 定义（条件——仅使用数据库时存在）。含 `database_type`、`orm`、`migration_tool`、`er_diagram` 路径、`migration_path`、`tables[]`（含列、索引、外键）、`seed_data[]` |
| `adr_files[]` | array | ADR 文件路径列表 |
| `prototype_results[]` | array | 带 risk、result、detail 的原型验证结果 |
| `threat_model` | object | STRIDE 威胁模型（条件——仅执行威胁建模时存在）。含 `methodology`、`dfd_diagram` 路径、`attack_surfaces[]`、`threats[]`（含 stride_category、risk_rating、mitigation、residual_risk）、`security_adrs[]`、`traceability_matrix[]`（威胁 → 测试用例映射）、`uncovered_threats[]`、`summary`（严重度与覆盖计数） |
| `developer_instructions.package_structure` | string | 包命名模式 |
| `developer_instructions.layering_rule` | string | 层依赖规则 |
| `developer_instructions.naming_convention` | string | 类命名模式 |
| `developer_instructions.key_constraints[]` | array | 开发者必须遵循的架构约束 |
| `conclusion` | string | Pass / Pass with warnings / Fail |

> **架构 handoff 是可选的**：若 `architecture-handoff.json` 不存在，开发技能使用自身默认架构决策。架构技能仅在前置架构设计有价值的复杂项目中才需要。

## 双格式输出（Markdown + JSON）

架构技能默认同时输出**两种格式**的报告：

1. **Markdown 报告**（`architecture-report.md`）——人类可读，供干系人评审与文档化
2. **JSON 报告**（`architecture-report.json`）——机器可读，供 `javafx-developer` 消费及 CI/CD 集成

JSON 格式由 `report-templates/report-schema.json` 中的 schema 定义。

**输出格式控制**：若项目根目录存在 `.loop-config.json` 且 `"output_format": "json"`，仅输出 JSON 报告；若为 `"output_format": "markdown"`，仅输出 Markdown 报告。默认（无配置文件或 `"output_format": "both"`）输出两种格式。

## 约束（Constraints）

1. **不产出生产代码**：架构技能仅生成架构工件（PlantUML、ADR、JSON 规格）与原型代码——不生成生产应用代码。生产代码生成由 `javafx-developer` 负责
2. **PlantUML 语法必须有效**：所有 `.puml` 文件必须能被 PlantUML 工具链解析
3. **ADR 格式必须遵循 Michael Nygard 模板**：每个 ADR 必须包含 Status、Context、Decision、Consequences 与 Alternatives Considered 章节
4. **技术选型必须有理由**：每项技术选择必须包含理由——无理由的选型不可接受
5. **模块边界必须清晰**：每个模块必须有单一、明确的职责，且与其他模块耦合最小
6. **原型代码是一次性的**：原型验证概念——不会被重构进生产代码。开发者基于架构规格生成全新生产代码
7. **数据库设计严谨性**：所有外键必须指定 ON DELETE 与 ON UPDATE 动作；所有外键列必须建索引；金额必须用 DECIMAL 而非 FLOAT
8. **威胁建模完整性**：Critical 与 High 严重度威胁必须有对应的安全 ADR；每个威胁必须映射到追溯矩阵中的至少一个测试用例
9. **版本兼容性**：所有选定技术必须与 JDK 17+ 及 JavaFX 17/21/24/25/26 兼容

## 参考文档（Reference Documents）

- `references/system-design.md` — 架构模式、技术选型标准、模块分解策略
- `references/uml-generation.md` — PlantUML 语法、图类型、命名约定、最佳实践
- `references/adr-management.md` — ADR 模板、版本化规则、追溯、取代流程
- `references/database-design.md` — ER 图生成、Schema 约定、索引策略、迁移规划（Flyway/Liquibase）、database_schema handoff 协议
- `references/threat-modeling.md` — STRIDE 威胁建模方法论、攻击面识别、DFD 生成、威胁目录、缓解设计、威胁到测试追溯矩阵、threat_model handoff 协议
- `references/prototype-validation.md` — 原型验证目的、原型代码结构规则、验证维度、结果记录格式、性能基准方法、prototype_results handoff 协议

## 与其他技能的关系（Relationship to Other Skills）

- **javafx-developer**：在 Step 4 消费 `architecture-handoff.json` —— 使用模块结构、分层规则与技术栈指导代码生成
- **javafx-designer**：可在架构技能之后运行，在架构约束（模块边界、分层）内设计 UI

## EVALUATE.md

参见 `EVALUATE.md`，其中包含量化架构设计质量评估的测试用例。
