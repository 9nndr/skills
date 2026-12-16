# EVALUATE.md — javafx-architect

> 29 个用于量化架构设计质量的评估测试用例。
> 每个测试用例包含：描述、输入、预期输出与通过标准。

## 测试用例 (Test Cases)

### TC-01：完整架构设计（默认范围）(Full Architecture Design (Default Scope))
**描述 (Description)**：用户为新的 JavaFX 电子商务桌面应用请求完整架构设计。
**输入 (Input)**：“为一个 JavaFX 电子商务应用设计架构，包含订单管理、库存与用户认证。使用 SQLite 和 MVVM。”
**预期输出 (Expected Output)**：激活全部 6 个维度。系统设计含技术矩阵、3+ 个 UML 图（类图/时序图/部署图 + 数据库的 ER 图）、3+ 个 ADR、数据库模式（表 + 迁移计划）、威胁模型（DFD + STRIDE 目录 + 安全 ADR）、architecture-handoff.json。
**通过标准 (Pass Criteria)**：`architecture-handoff.json` 存在，且 `scope: "full"`、`conclusion: "Pass"`，全部 6 个维度工件均存在。

### TC-02：仅系统设计范围 (System Design Only Scope)
**描述 (Description)**：用户仅请求技术选型与模块分解。
**输入 (Input)**：“为一个 JavaFX 库存应用选择技术栈并规划模块结构。”
**预期输出 (Expected Output)**：`scope: "system_design_only"`，技术选型矩阵已填充，模块分解表，无 UML/ADR/原型。
**通过标准 (Pass Criteria)**：`architecture-handoff.json` 的 `scope` 为 `"system_design_only"`，`uml_artifacts` 与 `adr_files` 数组为空。

### TC-03：仅 UML 范围 (UML Only Scope)
**描述 (Description)**：用户仅请求 UML 图生成。
**输入 (Input)**：“为我现有的 JavaFX 应用生成 UML 类图和时序图。”
**预期输出 (Expected Output)**：`scope: "uml_only"`，生成 class-diagram.puml 与 sequence-diagram.puml，无系统设计或 ADR。
**通过标准 (Pass Criteria)**：`.puml` 文件为有效的 PlantUML 语法，`system_design` 字段为最小化或缺失。

### TC-04：仅 ADR 范围 (ADR Only Scope)
**描述 (Description)**：用户仅请求架构决策记录 (ADR)。
**输入 (Input)**：“为我们的技术决策创建 ADR：JavaFX 25、SQLite、手动依赖注入。”
**预期输出 (Expected Output)**：`scope: "adr_only"`，创建 3 个符合 Michael Nygard 格式的 ADR 文件，创建 README.md 索引。
**通过标准 (Pass Criteria)**：每个 ADR 都含 Status/Context/Decision/Consequences/Alternatives 章节，索引文件列出所有 ADR。

### TC-05：PlantUML 类图语法验证 (PlantUML Class Diagram Syntax Validation)
**描述 (Description)**：验证生成的类图是有效的 PlantUML。
**输入 (Input)**：一个 CRUD 应用的需求，包含 User、Order、Product 实体。
**预期输出 (Expected Output)**：`class-diagram.puml` 含 @startuml/@enduml、类声明、关系、包。
**通过标准 (Pass Criteria)**：文件以 `@startuml` 开头并以 `@enduml` 结尾，所有类都在包块内，关系具有方向与多重性。

### TC-06：ADR Michael Nygard 格式合规 (ADR Michael Nygard Format Compliance)
**描述 (Description)**：验证 ADR 严格遵循 Nygard 模板。
**输入 (Input)**：“为选择 MVVM 架构创建一个 ADR。”
**预期输出 (Expected Output)**：含全部 5 个必需章节的 ADR 文件。
**通过标准 (Pass Criteria)**：文件包含 `## Status`、`## Context`、`## Decision`、`## Consequences`、`## Alternatives Considered` 标题。Status 为以下之一：Proposed/Accepted/Deprecated/Superseded。

### TC-07：技术选型理由 (Technology Selection Justification)
**描述 (Description)**：每个技术选择都必须包含理由。
**输入 (Input)**：“为一个 JavaFX 实时监控仪表盘选择技术。”
**预期输出 (Expected Output)**：技术选型矩阵的每个类别都填充了理由列。
**通过标准 (Pass Criteria)**：不存在空白的理由单元格。每个理由都引用项目特定需求（而非泛化理由）。

### TC-08：架构交接 JSON 结构 (Architecture Handoff JSON Structure)
**描述 (Description)**：验证交接 JSON 符合 architecture-handoff-schema.json。
**输入 (Input)**：完整架构设计请求。
**预期输出 (Expected Output)**：`architecture-handoff.json` 含所有必需字段。
**通过标准 (Pass Criteria)**：JSON 通过 `report-templates/architecture-handoff-schema.json` 验证。必需字段：project、architect_version、created_at、scope、system_design、developer_instructions、conclusion。

### TC-09：模块分解质量 (Module Decomposition Quality)
**描述 (Description)**：模块必须具有单一职责与清晰的边界。
**输入 (Input)**：一个多模块应用的需求（用户管理、订单处理、报表、通知）。
**预期输出 (Expected Output)**：4+ 个职责明确、具备包路径与依赖列表的模块。
**通过标准 (Pass Criteria)**：每个模块都具有独特职责（无重叠），依赖构成 DAG（无循环），包路径遵循 `com.example.app.{module}` 模式。

### TC-10：高风险技术的原型验证 (Prototype Validation for High-Risk Technology)
**描述 (Description)**：当选择不熟悉的技术时，应生成原型。
**输入 (Input)**：“在 TableView 中使用 ReactFX 进行响应式数据绑定——我们以前没用过。”
**预期输出 (Expected Output)**：`architecture/prototype/` 中的原型代码含 README.md，原型结果记录在交接文件中。
**通过标准 (Pass Criteria)**：`prototype_results` 数组非空，结果为 `passed`/`failed`/`inconclusive`，原型目录至少有一个 `.java` 文件与一个 `README.md`。

### TC-11：开发者指令完整性 (Developer Instructions Completeness)
**描述 (Description)**：交接文件必须包含可供开发者执行的指令。
**输入 (Input)**：完整架构设计。
**预期输出 (Expected Output)**：`developer_instructions` 含 package_structure、layering_rule、naming_convention、key_constraints。
**通过标准 (Pass Criteria)**：全部 4 个字段为非空字符串（key_constraints 为非空数组）。命名约定包含 Controller/ViewModel/Service/Repository 的模式。关键约束至少 2 条。

### TC-12：ADR 取代流程 (ADR Superseding Process)
**描述 (Description)**：当决策变更时，旧 ADR 会被正确取代。
**输入 (Input)**：现有 ADR-002（已接受：使用 SQLite）。用户说“我们将切换为 PostgreSQL。”
**预期输出 (Expected Output)**：ADR-002 状态改为 `Superseded by ADR-005`，新建 ADR-005 并在 Context 中包含 `Supersedes ADR-002`。
**通过标准 (Pass Criteria)**：ADR-002 状态为 `Superseded by ADR-005`，ADR-005 的 Context 提及 `Supersedes ADR-002`，ADR-002 的内容（除状态外）保持不变。

### TC-13：分层策略依赖规则 (Layering Strategy Dependency Rules)
**描述 (Description)**：分层必须强制实施禁止向上依赖的规则。
**输入 (Input)**：一个 4 层 JavaFX 应用的需求。
**预期输出 (Expected Output)**：依赖方向正确的分层表。
**通过标准 (Pass Criteria)**：Domain 层无依赖。Infrastructure 依赖 Domain（实现接口）。Application 依赖 Domain。Presentation 依赖 Application。没有任何层向上依赖。

### TC-14：独立模式（不触发开发者）(Standalone Mode (No Developer Trigger))
**描述 (Description)**：架构师可独立运行而不触发开发者。
**输入 (Input)**：“仅设计架构——暂不生成代码。”
**预期输出 (Expected Output)**：产出架构工件，`architecture-handoff.json` 不被开发者消费，不生成代码。
**通过标准 (Pass Criteria)**：`architecture-handoff.json` 存在，但未生成任何 Java 源文件。循环状态显示 `architect_result`，但没有 `rounds` 数组（开发者未被触发）。

### TC-15：双输出格式 (Dual Output Format)
**描述 (Description)**：默认同时生成 Markdown 与 JSON 报告。
**输入 (Input)**：完整架构设计请求（无 .loop-config.json）。
**预期输出 (Expected Output)**：`architecture-report.md`（人类可读）与 `architecture-report.json`（机器可读）。
**通过标准 (Pass Criteria)**：两个文件都存在。JSON 通过模式验证。Markdown 包含模板中的所有章节。当 `.loop-config.json` 的 `"output_format"` 为 `"json"` 时，仅生成 JSON。

### TC-16：数据库模式设计——ER 图生成 (Database Schema Design — ER Diagram Generation)
**描述 (Description)**：当系统设计中选择了数据库时，必须生成 ER 图。
**输入 (Input)**：“为一个带 SQLite 的 JavaFX 库存应用设计架构。包含用户管理、产品与订单。”
**预期输出 (Expected Output)**：`architecture/uml/er-diagram.puml` 使用 PlantUML 实体语法生成，展示所有表、列、PK/FK 标记以及 Crow's Foot 关系符号。
**通过标准 (Pass Criteria)**：
- [ ] `er-diagram.puml` 文件存在于 `architecture/uml/`
- [ ] 文件以 `@startuml` 开头并以 `@enduml` 结尾
- [ ] 所有实体块的主键 `id` 都标记为 `<<PK>>`
- [ ] 外键列标记为 `<<FK>>`
- [ ] 关系使用 Crow's Foot 符号（`||--o{`、`||--|{` 等）
- [ ] 交接 JSON 中的 `uml_artifacts` 数组包含 `er-diagram.puml` 路径

### TC-17：数据库模式设计——交接 JSON 结构 (Database Schema Design — Handoff JSON Structure)
**描述 (Description)**：`database_schema` 章节必须存在于交接 JSON 中且有效。
**输入 (Input)**：带数据库（SQLite + MyBatis）的完整架构设计请求。
**预期输出 (Expected Output)**：`architecture-handoff.json` 包含含完整表定义的 `database_schema` 对象。
**通过标准 (Pass Criteria)**：
- [ ] `database_schema` 字段存在于交接 JSON 中
- [ ] `database_schema.database_type` 为 "SQLite"
- [ ] `database_schema.orm` 为 "MyBatis"
- [ ] `database_schema.migration_tool` 为 "Flyway" 或 "Liquibase"
- [ ] `database_schema.migration_path` 为 "src/main/resources/db/migration"
- [ ] `database_schema.tables[]` 至少有一张表，且具备 columns、indexes 与 foreign_keys 数组
- [ ] 每张表都有 `id` 列，且 `primary_key: true`、`auto_increment: true`
- [ ] 每张表都有 `created_at` 与 `updated_at` 列
- [ ] 所有外键列都有对应的索引条目

### TC-18：数据库模式设计——无数据库（跳过条件）(Database Schema Design — No Database (Skip Condition))
**描述 (Description)**：当系统设计为数据库选择 "none" 时，跳过步骤 3.5 (Step 3.5)。
**输入 (Input)**：“为一个使用基于文件的 JSON 存储的 JavaFX 应用设计架构——无需数据库。”
**预期输出 (Expected Output)**：系统设计记录 `database: "none"`。不生成 ER 图。交接 JSON 中无 `database_schema`。
**通过标准 (Pass Criteria)**：
- [ ] `system_design.technology_stack.database` 为 "none"
- [ ] 未生成 `er-diagram.puml` 文件
- [ ] `architecture-handoff.json` 中不存在 `database_schema` 字段
- [ ] `uml_artifacts` 数组不包含 ER 图路径
- [ ] 未生成任何迁移文件

### TC-19：数据库模式设计——索引策略 (Database Schema Design — Indexing Strategy)
**描述 (Description)**：所有外键列都必须建立索引，复合索引遵循正确的列顺序。
**输入 (Input)**：“为一个含订单、订单项、用户与产品的订单管理系统设计模式。”
**预期输出 (Expected Output)**：`database_schema.tables[]` 为所有 FK 列包含索引，并包含适当的复合索引。
**通过标准 (Pass Criteria)**：
- [ ] 每张含外键的表都为其每个 FK 列包含索引条目
- [ ] `order.user_id` 有索引（例如 `idx_order_user_id`）
- [ ] `order_item.order_id` 有索引（例如 `idx_order_item_order_id`）
- [ ] 联结表 `user_role`（若为多对多）在两个 FK 列上都有索引
- [ ] 复合索引（若有）列顺序为：等值 → 高选择性 → 排序
- [ ] 索引命名遵循约定：`idx_{table}_{columns}` 或 `uk_{table}_{columns}`

### TC-20：数据库模式设计——迁移规划 (Database Schema Design — Migration Planning)
**描述 (Description)**：必须选择迁移工具并定义迁移文件路径。
**输入 (Input)**：“为一个多用户 JavaFX 应用设计带 PostgreSQL 与 Flyway 的架构。”
**预期输出 (Expected Output)**：配置迁移工具，定义文件路径，推荐 Flyway 依赖。
**通过标准 (Pass Criteria)**：
- [ ] `database_schema.migration_tool` 为 "Flyway"
- [ ] `database_schema.migration_path` 为 "src/main/resources/db/migration"
- [ ] 系统设计中的技术栈包含 Flyway 依赖
- [ ] 存在记录迁移工具选择的 ADR
- [ ] 种子数据（若需要）以迁移文件路径列在 `database_schema.seed_data[]` 中

### TC-21：威胁建模——DFD 生成 (Threat Modeling — DFD Generation)
**描述 (Description)**：验证架构师生成带信任边界的有效 PlantUML 数据流图。
**输入 (Input)**：“为一个含 REST API 集成、SQLite 数据库与 WebView 的 JavaFX 应用设计架构。包含威胁建模。”
**预期输出 (Expected Output)**：`architecture/uml/threat-model-dfd.puml` 包含信任边界矩形、数据流，并呈现所有攻击面。
**通过标准 (Pass Criteria)**：
- [ ] `threat-model-dfd.puml` 文件存在于 `architecture/uml/`
- [ ] 文件以 `@startuml` 开头并以 `enduml` 结尾
- [ ] DFD 至少包含 3 个信任边界矩形（用户、应用、外部）
- [ ] 系统设计中的所有攻击面都被呈现（UI、数据库、API、WebView）
- [ ] 数据流显示带标签的方向箭头
- [ ] 交接 JSON 中的 `threat_model.dfd_diagram` 指向该文件路径

### TC-22：威胁建模——STRIDE 覆盖 (Threat Modeling — STRIDE Coverage)
**描述 (Description)**：验证所有六个 STRIDE 类别都应用于识别出的攻击面。
**输入 (Input)**：“为我的含网络 API、本地 SQLite 与自动更新的 JavaFX 应用执行 STRIDE 威胁建模。”
**预期输出 (Expected Output)**：交接 JSON 中的 `threat_model.threats[]` 包含全部六个 STRIDE 类别的威胁（Spoofing、Tampering、Repudiation、Information Disclosure、Denial of Service、Elevation of Privilege）。
**通过标准 (Pass Criteria)**：
- [ ] `threat_model.threats[]` 数组至少包含 6 个条目
- [ ] 至少一个威胁的 `stride_category` 为 "Spoofing"
- [ ] 至少一个威胁的 `stride_category` 为 "Tampering"
- [ ] 至少一个威胁的 `stride_category` 为 "Repudiation"
- [ ] 至少一个威胁的 `stride_category` 为 "Information Disclosure"
- [ ] 至少一个威胁的 `stride_category` 为 "Denial of Service"
- [ ] 至少一个威胁的 `stride_category` 为 "Elevation of Privilege"
- [ ] 每个威胁都有符合 `^TM-` 模式的唯一 `threat_id`
- [ ] 每个威胁都有 `risk_rating`（Critical/High/Medium/Low）

### TC-23：威胁建模——可追溯性矩阵 (Threat Modeling — Traceability Matrix)
**描述 (Description)**：每个威胁都必须映射到可追溯性矩阵中的至少一个安全测试用例。
**输入 (Input)**：“为含用户认证与文件导入的 JavaFX 应用设计架构并进行威胁建模。”
**预期输出 (Expected Output)**：`threat_model.traceability_matrix[]` 包含将每个威胁映射到 `SEC-TM-XXX` 测试用例的条目。
**通过标准 (Pass Criteria)**：
- [ ] `traceability_matrix[]` 为每个已识别的威胁至少包含一个条目
- [ ] 每个条目的 `threat_id` 都匹配 `threats[]` 中的某个威胁
- [ ] 每个条目的 `test_case_id` 匹配 `^SEC-TM-` 模式
- [ ] 每个条目的 `coverage_status` 为（covered/partially_covered/not_covered/not_applicable）
- [ ] `coverage_status` 为 "not_covered" 的威胁被列在 `uncovered_threats[]` 中
- [ ] `summary.covered + summary.partially_covered + summary.not_covered + summary.not_applicable` 等于 `summary.total_threats`

### TC-24：威胁建模——严重/高危威胁的安全 ADR (Threat Modeling — Security ADRs for Critical/High Threats)
**描述 (Description)**：严重 (Critical) 与高危 (High) 风险的威胁必须有记录缓解措施的安全 ADR。
**输入 (Input)**：“为含自动更新与 REST API 的 JavaFX 应用设计架构并进行威胁建模。”
**预期输出 (Expected Output)**：为所有 Critical/High 威胁创建安全 ADR 文件，并列入 `threat_model.security_adrs[]`。
**通过标准 (Pass Criteria)**：
- [ ] 每个 `risk_rating` 为 "Critical" 或 "High" 的威胁都有对应的安全 ADR
- [ ] 安全 ADR 文件遵循 Michael Nygard 模板（Status、Context、Decision、Consequences）
- [ ] 每个安全 ADR 都包含列出威胁 ID 的“威胁处理 (Threats Addressed)”章节
- [ ] `threat_model.security_adrs[]` 列出所有安全 ADR 文件路径
- [ ] ADR 文件以 `ADR-SEC-` 前缀命名

### TC-25：威胁建模——跳过条件 (Threat Modeling — Skip Condition)
**描述 (Description)**：当项目没有网络、数据库、WebView 或文件 I/O 时，跳过威胁建模。
**输入 (Input)**：“为一个简单的独立 JavaFX 计算器应用设计架构——无网络、无数据库、无文件操作。”
**预期输出 (Expected Output)**：系统设计记录无外部交互。不生成威胁模型。交接 JSON 中无 `threat_model`。
**通过标准 (Pass Criteria)**：
- [ ] `architecture-handoff.json` 中不存在 `threat_model` 字段
- [ ] 未生成 `threat-model-dfd.puml` 文件
- [ ] 未创建任何安全 ADR 文件
- [ ] 架构报告注明“威胁建模已跳过：攻击面最小 (Threat modeling skipped: minimal attack surface)”
- [ ] `.loop-state.json` 中 `architect_result.threat_model` 为 `false`

### TC-26：拒绝无效 PlantUML 语法 (Invalid PlantUML Syntax Rejected)
**描述 (Description)**：当输入包含带语法错误的 PlantUML 图时，架构师必须检测并报告错误，而非静默生成畸形的工件。
**输入 (Input)**：一个带语法错误的现有 `class-diagram.puml`（例如缺少 `@enduml`、括号不匹配、无效关系箭头 `-->`（应为带多重性的 `-->`）、多余的 `}`）。
**预期输出 (Expected Output)**：架构师在验证期间检测到 PlantUML 语法错误，报告带行号的具体语法违规，并在纠正前暂停工件定稿。不将任何无效的 `.puml` 文件提交到 `architecture/uml/`。
**通过标准 (Pass Criteria)**：
- [ ] 架构师识别出语法错误并报告违规行
- [ ] 错误信息引用被违反的 PlantUML 语法规则
- [ ] 不向 `architecture/uml/` 写入任何畸形的 `.puml` 文件
- [ ] 交接 JSON 中的 `uml_artifacts` 数组不包含无效图的路径
- [ ] 架构报告在诊断/警告章节中记录验证失败
- [ ] 架构师提供纠正建议（例如“添加 `@enduml`”或“闭合未闭合的括号”）

### TC-27：失败结论处理 (Fail Conclusion Handling)
**描述 (Description)**：当架构设计无法满足需求（例如存在无法调和的冲突 NFR）时，`conclusion` 必须设置为 `Fail`，交接文件仍会生成但会标注失败原因。
**输入 (Input)**：“为一个 JavaFX 交易应用设计架构，该应用必须在 <10ms 内响应用户输入（实时 NFR），同时在 JavaFX Application Thread 上同步运行计算密集型的价格引擎。”——这两个 NFR（亚 10ms UI 响应与阻塞 UI 线程的计算）相互冲突，无法同时满足。
**预期输出 (Expected Output)**：仍会生成 `architecture-handoff.json`，其 `conclusion: "Fail"`。`failure_reason`（或等价）字段记录相互冲突的 NFR，以及为何无法找到可行的架构决策来调和它们。不触发开发者进行代码生成。
**通过标准 (Pass Criteria)**：
- [ ] `architecture-handoff.json` 存在且为有效 JSON
- [ ] `conclusion` 为 `"Fail"`
- [ ] 记录了失败原因（例如在 `failure_reason`、`warnings[]` 或专用字段中），指明冲突的 NFR
- [ ] 冲突的说明引用具体 NFR（例如实时响应 vs 阻塞计算）
- [ ] 任何会触发代码生成的 `developer_instructions` 都不可执行（缺失或明确标记为阻塞）
- [ ] `.loop-state.json` 将架构师结果记录为 `Fail`，且不转入开发者阶段
- [ ] 架构报告 Markdown 在其摘要中突出展示 `Fail` 结论

### TC-28：版本不匹配拒绝 (Version Mismatch Rejection)
**描述 (Description)**：当 `architecture-handoff.json` 中的 `architect_version` 与 `architecture-handoff-schema.json` 声明的 `const` 值不匹配时，验证必须拒绝该文件。
**输入 (Input)**：一个 `architecture-handoff.json`，其 `"architect_version": "2.0"`，而模式声明 `"architect_version": { "type": "string", "const": "1.0" }`。
**预期输出 (Expected Output)**：模式验证失败。架构师（或消费技能）报告版本不匹配错误，识别出预期版本（`1.0`）与实际版本（`2.0`）。交接文件不被下游消费。
**通过标准 (Pass Criteria)**：
- [ ] 针对 `architecture-handoff-schema.json` 的验证因版本不匹配错误而失败
- [ ] 错误信息识别出预期版本（`1.0`）与实际版本（`2.0`）
- [ ] 错误信息将 `architect_version` 字段指向为失败的属性
- [ ] 交接文件不被下游技能（开发者/设计者）消费
- [ ] 不产生任何源自不匹配交接文件的工件
- [ ] `.loop-state.json` 记录验证失败，且不推进到下一阶段

### TC-29：需求交接文件消费 (Requirements Handoff Consumption)
**描述 (Description)**：当存在 `requirements-handoff.json`（由 `javafx-requirements` 生成）时，架构师的步骤 1 (Step 1) 必须消费其中的 `stakeholders`、`user_stories` 与 `non_functional_requirements` 以驱动架构决策，而非重新获取需求或忽略上游交接文件。
**输入 (Input)**：一个存在 `requirements-handoff.json` 的项目，其中包含：3 个干系人（`SH-001`..`SH-003`）、5 个用户故事（`US-001`..`US-005`，映射到 `FR-001`..`FR-005`）以及 4 个 NFR（例如 `NFR-PERF-001`：启动 ≤ 3s、`NFR-SEC-001`：密码哈希、`NFR-REL-001`：99.9% 可用性、`NFR-UI-001`：WCAG AA 对比度）。随后用户请求：“基于这些需求设计架构。”
**预期输出 (Expected Output)**：架构师读取 `requirements-handoff.json` 并推导出：针对 NFR 论证的技术选型（例如为 `NFR-PERF-001` 选择 SQLite + 连接池）、覆盖所有功能需求的模块分解（`FR-001`..`FR-005`）、引用具体 NFR 的 ADR，以及由 `NFR-SEC-001` 驱动的威胁模型条目。architecture-handoff.json 可回溯到需求 ID。
**通过标准 (Pass Criteria)**：
- [ ] 架构师在步骤 1 (Step 1) 中检测并读取 `requirements-handoff.json`（不重新获取干系人/故事）
- [ ] `system_design` 模块分解覆盖 `user_stories[]` 中的所有 `FR-xxx` ID
- [ ] 技术选型理由至少按 ID 引用 2 个 NFR（例如 `NFR-PERF-001`、`NFR-SEC-001`）
- [ ] 至少一个 ADR 在其 Context/Decision 中引用具体 NFR ID
- [ ] `threat_model.threats[]`（若存在）映射到与安全相关的 NFR（例如 `NFR-SEC-001` 密码哈希 → Spoofing 威胁）
- [ ] `architecture-handoff.json` 的 `developer_instructions` 与 `requirements-handoff.json` 的 `developer_instructions` 保持一致（req_id_convention、annotation_format、test_naming_convention）
- [ ] `stakeholders[]` 中的干系人目标反映在架构的优先级中（例如高影响力干系人的目标驱动 Must 优先级架构决策）
- [ ] 可追溯性链被保留：`FR-xxx` / `NFR-xxx` → 架构决策 → ADR/交接字段
