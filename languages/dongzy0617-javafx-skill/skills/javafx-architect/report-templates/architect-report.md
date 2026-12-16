# 架构设计报告（Architecture Design Report）

> **项目**：[project-name]
> **架构师版本（Architect Version）**：1.1
> **日期**：[YYYY-MM-DD]
> **范围**：[full | system_design_only | uml_only | adr_only | threat_modeling_only]
> **结论**：[通过 / 有条件通过 / 不通过]

---

## 1. 执行摘要（Executive Summary）

[架构设计的简要总结——分析了什么、选择了何种模式、创建了多少条 ADR，以及原型验证是否通过。]

## 2. 架构范围（Architecture Scope）

| 维度 | 是否启用 | 产出工件数 |
|-----------|-----------|-------------------|
| 系统设计 | [是/否] | [数量] |
| UML 生成 | [是/否] | [数量] 张图 |
| ADR 管理 | [是/否] | [数量] 条 ADR |
| 数据库 Schema 设计 | [是/否] | [数量] 张表，[数量] 个迁移文件 |
| 威胁建模（STRIDE） | [是/否] | [数量] 个威胁，[数量] 条安全 ADR |
| 原型验证 | [是/否] | [数量] 个原型 |

## 3. 系统设计（System Design）

### 3.1 架构模式（Architecture Pattern）

**选定模式**：[例如，MVVM + Service 层]

**选择理由**：[为何为本项目选择该模式]

### 3.2 技术选型矩阵（Technology Selection Matrix）

| 类别 | 候选方案 | 推荐方案 | 选择理由 |
|----------|-----------|-------------|-----------|
| JavaFX 版本 | [候选] | [选定] | [理由] |
| 构建工具 | [候选] | [选定] | [理由] |
| 数据库 | [候选] | [选定] | [理由] |
| ORM | [候选] | [选定] | [理由] |
| 依赖注入框架 | [候选] | [选定] | [理由] |
| 日志 | [候选] | [选定] | [理由] |
| 测试 | [候选] | [选定] | [理由] |
| 第三方 UI | [候选] | [选定] | [理由] |

### 3.3 模块划分（Module Decomposition）

| 模块 | 包 | 职责 | 依赖 |
|--------|---------|---------------|--------------|
| [模块名] | [包] | [职责] | [依赖项] |

### 3.4 分层策略（Layering Strategy）

| 层 | 包含内容 | 依赖 |
|-------|---------|------------|
| 表现层 | Controllers、ViewModels、FXML | 应用层 |
| 应用层 | 用例、编排 | 领域层 |
| 领域层 | 实体、值对象 | （无） |
| 基础设施层 | 数据库、外部 API | 领域层（实现其接口） |

## 4. UML 图（UML Diagrams）

### 4.1 类图（Class Diagram）

- **文件**：`architecture/uml/class-diagram.puml`
- **展示的类数量**：[数量]
- **包**：[列表]
- **关键关系**：[摘要]

### 4.2 时序图（Sequence Diagrams）

> 针对**每个关键用例**各生成一张时序图（参见 `references/uml-generation.md` § "时序图最佳实践" 及 `SKILL.md` 步骤 3.2）。按以下方式为每个用例重复行；每个文件命名为 `sequence-{use-case-slug}.puml`（当只有一个主用例时为 `sequence-diagram.puml`）。

| 用例 | 文件 | 参与者 |
|----------|------|-------------|
| [用例-1] | `architecture/uml/sequence-[用例-1].puml` | [列表] |
| [用例-2] | `architecture/uml/sequence-[用例-2].puml` | [列表] |
| ... | `architecture/uml/sequence-[用例-N].puml` | [列表] |

### 4.3 部署图（Deployment Diagram）

- **文件**：`architecture/uml/deployment-diagram.puml`
- **节点**：[列表]
- **外部连接**：[列表]

## 5. 架构决策记录（Architecture Decision Records）

| ADR # | 标题 | 状态 | 文件 |
|-------|-------|--------|------|
| ADR-001 | [标题] | 已接受 | `architecture/adr/ADR-001-[标题].md` |
| ADR-002 | [标题] | 已接受 | `architecture/adr/ADR-002-[标题].md` |

## 6. 数据库 Schema 设计（Database Schema Design）

> *条件章节——仅在 `system_design.technology_stack.database` 不为 "none" 时呈现。*

### 6.1 ER 图（ER Diagram）

- **文件**：`architecture/uml/er-diagram.puml`
- **表**：[数量]
- **关系**：[外键关系摘要]

### 6.2 Schema 定义（Schema Definition）

| 表 | 说明 | 列 | 索引 | 外键 |
|-------|-------------|---------|---------|--------------|
| [表名] | [说明] | [数量] | [数量] | [数量] |

### 6.3 迁移计划（Migration Plan）

- **迁移工具**：[Flyway / Liquibase / 无]
- **迁移路径**：`src/main/resources/db/migration`
- **初始迁移**：[数量] 个文件
- **种子数据**：[数量] 张表已填充

## 7. 威胁建模（Threat Modeling，STRIDE）

> *条件章节——仅在执行了威胁建模时呈现。*

### 7.1 数据流图（Data Flow Diagram，DFD）

- **文件**：`architecture/uml/threat-model-dfd.puml`
- **信任边界**：[数量]
- **攻击面**：[数量]

### 7.2 威胁目录（Threat Catalog）

| 威胁 ID | STRIDE 类别 | 说明 | 风险评级 | 缓解措施 |
|-----------|----------------|-------------|-------------|------------|
| TM-001 | [类别] | [说明] | [严重/高/中/低] | [缓解措施] |

### 7.3 安全 ADR（Security ADRs）

| ADR # | 标题 | 状态 | 文件 |
|-------|-------|--------|------|
| ADR-SEC-001 | [标题] | 已接受 | `architecture/adr/ADR-SEC-001-[标题].md` |

### 7.4 威胁-测试可追溯性（Threat-Test Traceability）

| 威胁 ID | 测试用例 ID | 覆盖状态 |
|-----------|-------------|-----------------|
| TM-001 | SEC-TM-001 | 已覆盖 |

## 8. 原型验证（Prototype Validation）

| # | 风险领域 | 原型文件 | 结果 | 详情 |
|---|----------|---------------|--------|--------|
| 1 | [风险] | `architecture/prototype/[名称]/` | [通过/失败] | [详情] |

## 9. 开发者说明（Developer Instructions）

### 9.1 包结构（Package Structure）
```
[包模式，例如 com.example.app.{module}]
```

### 9.2 分层规则（Layering Rule）
[分层依赖规则]

### 9.3 命名约定（Naming Convention）
| 类型 | 模式 | 示例 |
|------|---------|---------|
| Controller | {Entity}Controller | UserController |
| ViewModel | {Entity}ViewModel | UserViewModel |
| Service | {Entity}Service / {Entity}ServiceImpl | UserService |
| Repository | {Entity}Repository | UserRepository |

### 9.4 关键约束（Key Constraints）
1. [约束 1]
2. [约束 2]
3. [约束 3]

## 10. 警告与风险（Warnings and Risks）

[列出任何警告、未解决的风险或需要进一步调查的领域]

## 11. 交接（Handoff）

- **交接文件**：`architecture/architecture-handoff.json`
- **消费方**：`javafx-developer` 步骤 4
- **循环状态**：`.loop-state.json` 中的 `architect_result`

---

> **说明（Notes）**：
> - 本报告由 `javafx-architect` 生成，供干系人审阅
> - 机器可读的 JSON 版本（`architecture-report.json`）由 `javafx-developer` 消费
> - 架构交接是可选的——若缺少 `architecture-handoff.json`，开发者将采用默认架构决策
