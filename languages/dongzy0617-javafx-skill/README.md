# JavaFX 技能集

覆盖 JavaFX 桌面应用开发核心生命周期的技能集：从需求工程到架构设计、UI 设计、代码生成、代码审查与代码重构。部署由用户自行处理；文档按需提供；测试限于基本编译验证。

## 概览

本技能集由 **7 项技能**组成，形成开发工作流：

```
Requirements → Architect → Designer → Developer → Reviewer → Refactorer → Complete
                                              ↑________ Fix Handoff ________↓

ruoyi-javafx-ui-aligner（领域特化，RuoYi 项目跨切面 UI 校准）
```

- **兼容性**：需要 JDK 17+。支持 JavaFX 17 / 21 / 24 / 25 / 26。
- **许可证**：Apache-2.0
- **作者**：DongZY0617

## 技能清单

| # | 技能 | 版本 | 角色 | 核心触发词 |
|---|------|------|------|------------|
| 1 | `javafx-requirements` | 1.0 | 需求工程 — 干系人、用户故事、验收标准、NFR、追溯 | requirements, user stories, acceptance criteria, stakeholder analysis |
| 2 | `javafx-architect` | 1.0 | 架构设计 — 技术选型、UML、ADR、数据库 Schema、STRIDE 威胁建模、原型验证 | architecture, system design, UML, ADR, threat modeling, STRIDE |
| 3 | `javafx-designer` | 1.0 | UI/UX 视觉设计 — FXML 原型、CSS 主题、交互流程、响应式布局、图标配置 | design, prototype, UI design, theme, CSS theme, interaction flow |
| 4 | `javafx-developer` | 1.0 | 代码生成 — 项目脚手架、FXML、MVC/MVVM、数据绑定、CSS、打包、网络、自定义控件 | create, generate, build, scaffold, implement, JavaFX app |
| 5 | `javafx-code-reviewer` | 1.0 | 静态代码审查 — 10 个维度：结构、线程安全、FXML、内存、性能、合规、安全、数据库、需求、重构 | review, audit, check, compliance, code quality |
| 6 | `javafx-refactorer` | 1.0 | 代码重构 — 代码坏味道检测、重构建议、技术债管理 | refactor, clean up, eliminate code smells, reduce technical debt |
| 7 | `ruoyi-javafx-ui-aligner` | 1.0 | RuoYi 项目 UI 对齐 — `ruoyi-javafx` 桌面端 UI 与 `ruoyi-ui`（Vue/Element UI）参照实现像素级一致，作为修改前的强制校准步骤 | align UI, UI consistency, pixel-perfect, match ruoyi-ui |

## 技能依赖图

```
javafx-requirements（可选，架构前阶段）
    │       └── 产出：requirements-handoff.json
    │             ↓ 被消费方：architect、developer
    │
javafx-architect（可选，生成前阶段）
    │       └── 产出：architecture-handoff.json
    │             ↓ 被消费方：developer、designer
    │
javafx-designer（可选，生成前阶段）
    │       └── 产出：设计工件（FXML 原型、CSS 主题）
    │             ↓ 被消费方：developer
    │
javafx-developer（核心）
    │       └── 产出：源代码
    │             ↓ 被消费方：code-reviewer
    │
javafx-code-reviewer
    │       └── 产出：fix handoff 报告 → developer
    │
javafx-refactorer（可选，代码审查门禁之后）
    │       └── 产出：refactor-handoff.json → developer
    │
ruoyi-javafx-ui-aligner（领域特化，可选，UI 修改前）
            └── 消费：ruoyi-ui 源码基准 → 产出：对齐台账 + UI 变更计划 → developer
```

## 快速开始

### 方式一：完整工作流（新项目推荐）

按顺序调用技能以运行完整开发工作流：

```
我想开发一个 JavaFX 库存管理应用。
它应该有用于库存展示的 TableView、用于添加物品的表单，
以及 SQLite 数据库存储。请依次完成需求、架构、设计、
代码生成，然后审查代码。
```

这将依次触发 requirements → architect → designer → developer → code-reviewer。

### 方式二：生成 + 审查（常用工作流）

```
创建一个带登录表单和仪表盘的 JavaFX 应用。
然后审查生成的代码。
```

这将依次触发 developer → code-reviewer。

### 方式三：独立使用单项技能

每项技能都可以独立运行：

```
# 仅架构
为带 REST API 和 SQLite 数据库的 JavaFX 应用设计架构，包含威胁建模。

# 仅代码审查
审查我的 JavaFX 代码，重点检查线程安全和内存泄漏。

# 仅重构
重构我的 JavaFX 代码，减少代码坏味道和技术债。
```

## Loop 配置

在项目根目录创建 `.loop-config.json` 以定制循环：

```json
{
  "output_format": "both",
  "requirements_phase": false,
  "architect_phase": false,
  "design_phase": false,
  "max_rounds": 3,
  "clean_compile": false,
  "coverage_threshold": 0.60,
  "refactor_phase": false
}
```

| 配置项 | 默认值 | 描述 |
|--------|--------|------|
| `output_format` | `"both"` | 报告输出格式：`"both"`（Markdown + JSON）、`"json"`（仅 JSON）、`"markdown"`（仅 Markdown） |
| `requirements_phase` | `false` | 在 architect 和 developer 之前运行需求工程阶段 |
| `architect_phase` | `false` | 在代码生成之前运行架构设计阶段 |
| `design_phase` | `false` | 在代码生成之前运行 UI 设计阶段 |
| `max_rounds` | `3` | 人工干预前的最大修复-重审循环次数 |
| `clean_compile` | `false` | 若为 `true`，代码审查期间执行 `mvn clean compile`（全量重建）；若为 `false`（默认），使用 `mvn compile`（增量） |
| `coverage_threshold` | `0.60` | 关键路径（Controller/ViewModel）的 JaCoCo 行覆盖率阈值（0.0-1.0） |
| `refactor_phase` | `false` | 代码审查门禁通过后是否运行重构阶段 |

## 质量门禁

工作流实现了一个质量门禁：

| 门禁 | 阶段 | 阻塞 | 描述 |
|------|------|------|------|
| **代码审查门禁** | code-reviewer 之后 | 是 | 代码必须通过静态审查（10 个维度）才能继续 |

## Fix Handoff 协议

当代码审查者发现问题时，会产出一份 **Fix Handoff 报告**回流给开发者：

```
[发现问题] → Fix Handoff 报告 → 开发者（修复消费模式） → 重新生成 → 重新审查
```

工作流在升级为人工干预前支持最多 `max_rounds`（默认：3）轮循环。

## 项目结构

```
javafx-skill/
├── README.md                          # 本文件
├── skills/
│   ├── javafx-requirements/
│   │   ├── SKILL.md                   # 技能定义
│   │   ├── EVALUATE.md                # 15 个测试用例
│   │   ├── references/                # 4 个参考文档
│   │   ├── templates/                 # 需求模板
│   │   └── report-templates/          # 报告 Schema
│   ├── javafx-architect/
│   │   ├── SKILL.md
│   │   ├── EVALUATE.md                # 29 个测试用例
│   │   ├── references/                # 6 个参考文档
│   │   └── report-templates/
│   ├── javafx-designer/
│   │   ├── SKILL.md
│   │   ├── EVALUATE.md                # 20 个测试用例
│   │   ├── references/                # 5 个参考文档
│   │   └── report-templates/
│   ├── javafx-developer/
│   │   ├── SKILL.md
│   │   ├── EVALUATE.md                # 18 个测试用例
│   │   ├── references/                # 13 个参考文档
│   │   ├── templates/                 # 13 个模板目录（含 maven/pom.xml 与 JaCoCo）
│   │   └── report-templates/          # 报告 Schema
│   ├── javafx-code-reviewer/
│   │   ├── SKILL.md
│   │   ├── EVALUATE.md                # 17 个测试用例
│   │   ├── references/                # 11 个参考文档
│   │   └── report-templates/
│   ├── javafx-refactorer/
│   │   ├── SKILL.md
│   │   ├── EVALUATE.md                # 18 个测试用例
│   │   ├── references/                # 3 个参考文档
│   │   └── report-templates/
│   └── ruoyi-javafx-ui-aligner/       # 领域特化（RuoYi 项目）
│       ├── SKILL.md
│       ├── EVALUATE.md                # 12 个测试用例
│       ├── references/                # 5 个参考文档
│       └── report-templates/
└── _shared/                           # 跨技能共享的单一真相源文档
    ├── fix-handoff-format.md          # Fix Handoff 7 字段格式
    ├── severity-classification.md     # 4 级严重度 + fix_priority 映射
    ├── output-format-convention.md    # 双格式输出（Markdown + JSON）
    ├── packaging-reference.md         # jpackage 打包约束
    ├── tech-stack-decisions.md        # 技术栈决策清单（A1-K2）
    ├── internal-artifacts-cleanup.md  # 内部文件清理规则
    └── loop-protocol-pointer.md       # Loop 编排协议指针
```

## 技术栈

- **语言**：Java（JDK 17+）
- **框架**：JavaFX 17 / 21 / 24 / 25 / 26
- **构建工具**：Maven（默认）、Gradle（支持）
- **架构**：MVC / MVVM + Service 层
- **数据库**：SQLite（默认）、H2、PostgreSQL（支持）
- **ORM**：MyBatis（默认）、JPA/Hibernate（支持）
- **UI 库**：ControlsFX、MaterialFX、RichTextFX、Ikonli
- **网络**：Retrofit（retrofit-spring-boot-starter）
- **静态分析**：SpotBugs、PMD、Checkstyle
- **代码覆盖率**：JaCoCo
- **打包**：jpackage、jlink

## 评估

每项技能都包含一个带验收测试用例的 `EVALUATE.md` 文件：

- **正向样例**：验证输出完整性的真实场景
- **负向样例**：验证健壮性的约束违规场景
- **边界用例**：部分范围、独立模式、平台特定场景

总计：**7 项技能共 129 个评估测试用例**（15 需求 + 29 架构 + 20 设计 + 18 开发 + 17 代码审查 + 18 重构 + 12 ruoyi-javafx-ui-aligner）。

## Loop 状态机

工作流状态通过 `.loop-state.json` 跟踪：

```
[开始] → requirements → architecting → designing → generating
  → reviewing → [代码审查门禁]
  → （可选）refactoring
  → complete
```

状态：`requirements` → `architecting` → `designing` → `generating` → `reviewing` → `fixing` → `passed` → `refactoring` → `complete` → `paused`

## 许可证

Apache-2.0
