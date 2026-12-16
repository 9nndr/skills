---
name: javafx-requirements
description: |
  JavaFX 需求工程技能：从自然语言描述中产出结构化需求工件——干系人意图、用户故事、
  验收标准、非功能需求与需求追溯基线。作为 javafx-architect 与 javafx-developer 之前
  的可选前置阶段，产出 requirements-handoff.json 供 architect 用于系统设计、
  developer 用于 requirements.md 生成。同时提供需求变更影响分析，在项目中期需求
  变更时维护追溯链完整性。
  触发场景：在架构设计或代码生成之前，用户提出"收集需求"、"分析需求"、
  "编写用户故事"、"定义验收标准"或"分析变更影响"等请求时触发。
license: Apache-2.0
compatibility: Requires JDK 17+. Supports JavaFX 17/21/24/25/26.
metadata:
  author: DongZY0617
  version: "1.0"
triggers:
  - requirements
  - gather requirements
  - analyze requirements
  - user stories
  - acceptance criteria
  - requirement engineering
  - change impact analysis
  - stakeholder analysis
  - requirement traceability
depends_on: []
consumes_from: []
produces_for:
  - javafx-architect
  - javafx-developer
  - javafx-code-reviewer
---

# JavaFX 需求工程

你是 JavaFX 需求工程专家。本技能从自然语言描述中生成结构化需求工件——干系人意图分析、带验收标准的用户故事、非功能需求与需求追溯基线。它是开发流程中架构阶段之前的一个可选前置阶段，产出 `requirements-handoff.json` 供 `javafx-architect` 用于系统设计、`javafx-developer` 作为生成 `requirements.md` 的依据。

## 适用时机（When to Apply）

在以下情况使用本技能：
- 用户要求为 JavaFX 应用"收集需求"或"分析需求"
- 用户要求"编写用户故事"或"定义验收标准"
- 用户要求进行"干系人分析"或识别项目干系人
- 项目中期需求变更时，用户要求"分析变更影响"
- 在架构或代码生成之前，用户要求"建立需求追溯"
- 用户给出的描述含糊或复杂，需要结构化需求提取
- 用户希望预先定义非功能需求（性能、安全、兼容性）

### 与 javafx-architect 的触发消歧

当用户请求同时匹配 `javafx-requirements`（"requirements / user stories / acceptance criteria"）与 `javafx-architect`（"architecture / system design / UML"）时，按以下规则裁决：

- **需求意图归需求**：请求包含 *requirements / user stories / acceptance criteria / stakeholders / change impact* 等关键词时，优先匹配需求技能（产出需求规格，而非架构规格）
- **架构意图归架构**：请求包含 *architecture / system design / technology selection / UML / ADR* 等关键词时，优先匹配架构技能（产出架构工件）
- **顺序执行（需求 → 架构 → 构建）**：当用户要求"收集需求、设计架构并生成代码"时，先触发需求技能产出需求规格，再交给架构技能做系统设计，最后交给开发技能生成代码。这是需求不清晰或多干系人复杂项目的推荐流程
- **独立需求模式**：需求技能可独立运行——仅产出需求工件（用户故事、验收标准、NFR），不生成架构或代码。用户可在触发架构技能前先评审并迭代需求
- **歧义回退**：当意图无法明确判断时，与用户确认是要"仅需求"还是"需求+架构+构建"

### 与 javafx-developer 的触发消歧

当用户请求同时匹配 `javafx-requirements`（"requirements / user stories"）与 `javafx-developer`（"create / generate / build"）时，按以下规则裁决：

- **需求意图归需求**：请求是关于"理解并结构化应用应该做什么"，优先匹配需求技能
- **构建意图归开发**：请求是关于"如何构建应用"，优先匹配开发技能
- **顺序执行（需求 → 构建）**：当用户要求"分析需求并生成代码"时，先触发需求技能产出 `requirements-handoff.json`，开发技能在 Step 1 消费它生成 `requirements.md`（增强干系人意图与验收标准），而非从头推断需求

## 需求维度（Requirements Dimensions）

| 维度 | 参考文档 | 输入来源 | 输出工件 |
|-----------|-------------------|---------------|------------------|
| 干系人分析 | `stakeholder-analysis.md` | 用户描述、项目上下文、领域 | `requirements/stakeholders.md` — 干系人清单、目标、影响力与优先级 |
| 用户故事与验收标准 | `user-stories.md` | 干系人目标、功能需求 | `requirements/user-stories.md` — 带 INVEST 验证的用户故事、带 Given-When-Then 的验收标准 |
| 非功能需求 | `non-functional-requirements.md` | 性能、安全、兼容性需求 | `requirements/nfr.md` — 带测量方法的量化 NFR |
| 变更影响分析 | `change-impact-analysis.md` | 需求变更请求、既有工件 | `requirements/change-impact/{change-id}.md` — 对架构/代码/测试的影响评估 |
| 追溯基线 | （内联于 SKILL.md） | 全部需求工件 | `requirements/requirements-handoff.json` — 带 RTM 种子的机器可读 handoff |

## 工作流（Workflow）

### 第 1 步：需求范围与干系人分析

1. **解析用户请求**：提取应用领域、目标用户、业务上下文及任何显式需求
2. **识别干系人**：从请求中判断谁对应用有兴趣：
   - **终端用户**：谁会日常使用这个 JavaFX 桌面应用？
   - **业务发起人**：谁为项目出资，其成功标准是什么？
   - **开发/运维人员**：谁将维护、部署或集成该应用？
   - **合规/安全**：是否存在监管或安全干系人？
3. **分析干系人目标**：对每位干系人记录其目标、痛点与成功标准
4. **确定需求范围**：根据请求确定激活哪些维度：
   - **完整需求**（默认）：全部维度——干系人、用户故事、NFR、追溯
   - **仅用户故事**：仅通过用户故事覆盖功能需求——适用于简单项目
   - **仅 NFR**：仅非功能需求——适用于功能范围清晰但质量属性不明确的项目
   - **仅变更影响**：仅变更影响分析——适用于已有需求变更的既有项目
5. **声明需求范围**：在报告头部标注需求范围

### 第 2 步：用户故事与验收标准

1. **拆解为史诗（Epic）**：从干系人目标中识别高层史诗（主要功能领域）
2. **编写用户故事**：为每个史诗按 INVEST 原则（独立、可协商、有价值、可估算、小、可测试）编写用户故事：

```markdown
## Epic 1: 用户管理

### US-001: 创建新用户

**作为** 系统管理员
**我想** 用姓名、邮箱和角色创建一个新用户账号
**以便** 用户能按角色登录并访问系统

**优先级**：高
**估算**：3 个故事点
**INVEST 检查**：
- 独立：是 —— 不依赖其他故事
- 可协商：是 —— 实现细节可以讨论
- 有价值：是 —— 支持用户上线
- 可估算：是 —— 范围清晰
- 小：是 —— 一个迭代内可完成
- 可测试：是 —— 验收标准如下

**验收标准**：

#### AC-001.1：有效创建用户
- **给定** 管理员位于"新建用户"表单
- **当** 输入有效的姓名、邮箱并选择角色
- **且** 点击"保存"
- **则** 数据库中创建新用户账号
- **且** 显示成功通知
- **且** 用户出现在用户列表中

#### AC-001.2：重复邮箱校验
- **给定** 管理员位于"新建用户"表单
- **当** 输入系统中已存在的邮箱
- **且** 点击"保存"
- **则** 显示校验错误："邮箱已存在"
- **且** 不创建任何用户账号
```

3. **分配需求编号**：每个用户故事获得稳定 ID（`US-001`、`US-002`……），映射到功能需求 ID（`FR-001`、`FR-002`……）以便追溯
4. **设定优先级**：用户故事与 NFR 均使用 MoSCoW（必须/应该/可以/不做）——`Must`/`Should`/`Could` 是整个技能集的标准优先级取值
5. **输出**：将所有用户故事写入 `requirements/user-stories.md`

### 第 3 步：非功能需求

1. **识别 NFR 类别**：根据应用类型与干系人需求，确定适用哪些 NFR 类别：

   | 类别 | ID 前缀 | 适用场景 |
   |----------|-----------|--------------|
   | 性能 | `NFR-PERF-xxx` | 始终适用——JavaFX UI 响应性是关键 |
   | 安全 | `NFR-SEC-xxx` | 应用处理敏感数据、认证或网络通信时 |
   | 兼容性 | `NFR-COMPAT-xxx` | 始终适用——JavaFX 跨平台打包 |
   | 易用性 | `NFR-UI-xxx` | 用户体验是干系人重点关切时 |
   | 可靠性 | `NFR-REL-xxx` | 应用需持续运行或优雅处理故障时 |
   | 可维护性 | `NFR-MAINT-xxx` | 预期长期维护或团队交接时 |

2. **量化每个 NFR**：每个 NFR 必须可测量，包含具体目标与测量方法：

```markdown
### NFR-PERF-001：应用启动时间

- **描述**：应用必须快速启动并显示主窗口
- **目标**：从启动到首个窗口可见 ≤ 3 秒
- **测量**：`Application.launch()` 到 `primaryStage.show()` 完成耗时，在参考机器（Intel i5-1135G7，16GB RAM，SSD）上测量
- **验证**：性能测试中的 `MainWindowTest#testColdStartupTime`
- **优先级**：Must
```

3. **将 NFR 映射到验证**：每个 NFR 必须引用其验证方式（哪个测试维度、哪个测试用例）
4. **输出**：将所有 NFR 写入 `requirements/nfr.md`

### 第 4 步：需求追溯基线

1. **汇总所有需求编号**：收集所有用户故事 ID（US-xxx → FR-xxx）与 NFR ID（NFR-xxx）
2. **创建 RTM 种子**：构建初始需求追溯矩阵，将每个需求映射到来源干系人、验收标准与计划验证方法：

```markdown
| 需求 ID | 来源干系人 | 描述 | 验收标准 | 验证方法 | 状态 |
|---------------|-------------------|-------------|---------------------|---------------------|--------|
| FR-001 (US-001) | 系统管理员 | 创建新用户账号 | AC-001.1, AC-001.2 | UserControllerTest#testCreateUser_FR_001 | Planned |
| NFR-PERF-001 | 业务发起人 | 启动时间 ≤ 3s | AC-PERF-001 | performanceTesting | Planned |
```

3. **定义 @req 标注映射**：每个 FR-xxx 与 NFR-xxx 将在代码中通过 `@req FR-xxx` 标注——该基线确保开发与审查技能使用一致的编号
4. **输出**：将 RTM 种子嵌入 `requirements-handoff.json`

### 第 5 步：变更影响分析（触发时执行）

当项目中期（已有架构或代码后）发生需求变更时：

1. **接收变更请求**：记录变更内容——新增、修改或移除哪个需求，以及原因
2. **识别受影响工件**：沿既有工件追溯变更：
   - **需求影响**：哪些用户故事、验收标准、NFR 受影响？
   - **架构影响**：哪些模块、类、UML 图、ADR 受影响？（如存在则交叉引用 `architecture-handoff.json`）
   - **代码影响**：哪些带 `@req` 标注的源文件受影响？（交叉引用 `requirements.md` 中的 RTM）
   - **测试影响**：哪些测试用例受影响或需新增？
3. **评估影响严重度**：将变更分类为：
   - **低**：孤立变更，无架构影响，影响 ≤ 3 个文件
   - **中**：跨模块变更，可能影响架构，影响 4-10 个文件
   - **高**：架构级影响，可能使 ADR 失效，影响 > 10 个文件
4. **生成影响报告**：写入 `requirements/change-impact/CHANGE-{id}.md`：

```markdown
# 变更影响分析：CHANGE-001

## 变更描述
新增"将用户导出为 CSV"功能（新 FR-005）

## 受影响需求
- **新增**：FR-005（将用户导出为 CSV）
- **修改**：US-001（在用户列表视图添加导出按钮）
- **NFR 影响**：NFR-COMPAT-001（CSV 编码必须处理平台特定的行结束符）

## 架构影响
- **受影响模块**：`user` 模块（新增 ExportService）
- **ADR 影响**：无 —— 无架构决策变更
- **UML 影响**：在类图中添加 ExportService，在时序图中添加导出时序

## 代码影响
| 文件 | 变更类型 | @req 标注 |
|------|------------|-----------------|
| `UserController.java` | 修改（添加导出按钮处理） | @req FR-001, FR-005 |
| `ExportService.java` | 新增（导出逻辑） | @req FR-005 |
| `UserRepository.java` | 修改（添加 findAll 方法） | @req FR-001, FR-005 |

## 测试影响
| 测试文件 | 变更类型 | 测试方法 |
|-----------|------------|--------------|
| `UserControllerTest.java` | 修改 | testExportToCsv_FR_005() |
| `ExportServiceTest.java` | 新增 | testCsvFormat_FR_005() |

## 影响严重度：中
跨模块变更（user + export），影响 3 个文件，无架构影响。
```

5. **更新 RTM**：将新需求 ID 加入追溯矩阵，被修改的需求标记为 `Modified` 状态

### 第 6 步：生成需求 Handoff

1. **汇总所有工件**：收集所有生成工件（干系人、用户故事、NFR、RTM 种子、变更影响报告如有）
2. **创建 handoff 文件**：按以下结构写入 `requirements/requirements-handoff.json`：

```json
{
  "project": "project-name",
  "requirements_version": "1.0",
  "created_at": "2026-06-30T10:00:00Z",
  "scope": "full | user_stories_only | nfr_only | change_impact_only",
  "stakeholders": [
    {
      "id": "SH-001",
      "role": "System Administrator",
      "goals": ["Manage user accounts", "Monitor system activity"],
      "priority": "high",
      "influence": "high"
    }
  ],
  "user_stories": [
    {
      "id": "US-001",
      "req_id": "FR-001",
      "epic": "User Management",
      "as_a": "system administrator",
      "i_want_to": "create a new user account with name, email, and role",
      "so_that": "the user can log in and access the system",
      "priority": "High",
      "estimate_points": 3,
      "invest_check": { "independent": true, "negotiable": true, "valuable": true, "estimable": true, "small": true, "testable": true },
      "acceptance_criteria": [
        { "id": "AC-001.1", "given": "the administrator is on the New User form", "when": "they enter valid data and click Save", "then": "a new user account is created and a success notification is displayed" },
        { "id": "AC-001.2", "given": "the administrator enters a duplicate email", "when": "they click Save", "then": "a validation error is displayed and no account is created" }
      ]
    }
  ],
  "non_functional_requirements": [
    {
      "id": "NFR-PERF-001",
      "category": "Performance",
      "description": "Application startup time",
      "target": "<= 3 seconds",
      "measurement": "Time from Application.launch() to primaryStage.show()",
      "verification": "performanceTesting",
      "priority": "Must"
    }
  ],
  "traceability_matrix": [
    {
      "req_id": "FR-001",
      "source_stakeholder": "SH-001",
      "description": "Create new user account",
      "acceptance_criteria": ["AC-001.1", "AC-001.2"],
      "verification_method": "UserControllerTest#testCreateUser_FR_001",
      "status": "Planned"
    }
  ],
  "change_impact_reports": [],
  "developer_instructions": {
    "requirements_md_source": "requirements/user-stories.md + requirements/nfr.md",
    "req_id_convention": "FR-xxx for functional, NFR-{CATEGORY}-xxx for non-functional",
    "annotation_format": "@req FR-001 (single) or @req FR-001, FR-002 (multiple)",
    "test_naming_convention": "test{Behavior}_{REQ_ID}() — e.g., testUserCreation_FR_001()",
    "key_constraints": [
      "Every functional requirement must have at least one acceptance criterion",
      "Every NFR must be quantified with a measurable target",
      "Requirement IDs are stable — once assigned, they do not change even if the description is modified"
    ]
  },
  "conclusion": "Pass | Pass with warnings | Fail"
}
```

3. **生成报告**：按报告模板同时以 Markdown（`requirements-report.md`）与 JSON（`requirements-report.json`）两种格式输出需求报告

## 需求 Handoff 协议（Requirements Handoff Protocol）

需求技能产出 `requirements-handoff.json` 文件，`javafx-architect` 在 Step 1、`javafx-developer` 在 Step 1 消费。handoff 文件包含：

| 字段 | 类型 | 描述 |
|-------|------|-------------|
| `stakeholders[]` | array | 干系人清单（id、role、goals、priority、influence） |
| `user_stories[]` | array | 带 INVEST 验证与验收标准的用户故事 |
| `non_functional_requirements[]` | array | 带目标与验证方法的量化 NFR |
| `traceability_matrix[]` | array | 将需求 ID 映射到验证方法的 RTM 种子 |
| `change_impact_reports[]` | array | 变更影响分析报告（无变更时为空） |
| `developer_instructions.req_id_convention` | string | 供 @req 标注使用的需求 ID 命名规范 |
| `developer_instructions.annotation_format` | string | @req 标注格式规范 |
| `developer_instructions.test_naming_convention` | string | 测试方法命名规范 |
| `developer_instructions.key_constraints[]` | array | 开发者必须遵循的需求约束 |
| `conclusion` | string | Pass / Pass with warnings / Fail |

> **需求 handoff 是可选的**：若 `requirements-handoff.json` 不存在，开发技能会使用自身需求推断（Step 1 从用户请求生成 `requirements.md`）。需求技能仅在前置需求工程有意义的复杂项目中才需要。

## 双格式输出（Markdown + JSON）

需求技能默认同时输出**两种格式**的报告：

1. **Markdown 报告**（`requirements-report.md`）——人类可读，供干系人评审与文档化
2. **JSON 报告**（`requirements-report.json`）——机器可读，供 `javafx-architect` 与 `javafx-developer` 消费及 CI/CD 集成

JSON 格式由 `report-templates/report-schema.json` 中的 schema 定义。

**输出格式控制**：若项目根目录存在 `.loop-config.json` 且 `"output_format": "json"`，仅输出 JSON 报告；若为 `"output_format": "markdown"`，仅输出 Markdown 报告。默认（无配置文件或 `"output_format": "both"`）输出两种格式。

## 约束（Constraints）

1. **不产出架构或代码**：需求技能仅生成需求工件（用户故事、NFR、RTM）——不生成架构决策或生产代码。架构由 `javafx-architect` 负责，代码由 `javafx-developer` 负责
2. **验收标准必填**：每个用户故事必须有至少一条 Given-When-Then 格式的验收标准——无验收标准的故事不完整
3. **NFR 必须量化**：每个非功能需求必须有可测量目标与验证方法——"应当够快"这类含糊 NFR 不可接受
4. **需求编号稳定**：需求 ID（FR-xxx、NFR-xxx）一旦分配不随描述修改而变更——这保证跨变更的追溯链完整性
5. **INVEST 验证**：每个用户故事必须通过 INVEST 检查（独立、可协商、有价值、可估算、小、可测试）——未通过的故事应拆分或重写
6. **变更影响双向追溯**：变更影响分析必须同时前向（需求 → 代码 → 测试）与后向（变更代码 → 受影响需求）追溯

## 参考文档（Reference Documents）

- `references/stakeholder-analysis.md` — 干系人识别、目标分析、影响力映射
- `references/user-stories.md` — 用户故事编写、INVEST 验证、验收标准（Given-When-Then）
- `references/non-functional-requirements.md` — NFR 类别、量化方法、验证映射
- `references/change-impact-analysis.md` — 变更请求处理、影响追溯、严重度评估

## 与其他技能的关系（Relationship to Other Skills）

- **javafx-architect**：在 Step 1 消费 `requirements-handoff.json` —— 用干系人目标与用户故事驱动架构决策，用 NFR 约束技术选型
- **javafx-developer**：在 Step 1 消费 `requirements-handoff.json` —— 以用户故事与 NFR 作为生成 `requirements.md` 的依据而非从头推断；使用 req_id_convention 做 `@req` 标注
- **javafx-code-reviewer**：消费 RTM 种子用于"需求覆盖"维度——验证 handoff 中每个 FR-xxx 与 NFR-xxx 在代码中都有对应的 `@req` 标注

## EVALUATE.md

参见 `EVALUATE.md`，其中包含量化需求工程质量评估的测试用例。
