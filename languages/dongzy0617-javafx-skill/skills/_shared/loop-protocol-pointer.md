# Loop Protocol — Shared Reference

> 此文件定义 JavaFX 技能集的 Loop 编排协议。**本文件与 `README.md` 的 Loop 章节共同构成权威定义**。
> 技能库当前**不包含**独立的 `javafx-orchestrator` 技能；Loop 协议的权威源为本文件 + `README.md` + 各技能内联协议段。
> 各技能不应复制协议正文，只保留标准指针。

---

## 1. Loop 协议权威源

| 协议主题 | 权威定义位置 |
|----------|-------------|
| Loop 状态机、状态序列、`.loop-state.json` | `README.md` → Loop State Machine；`_shared/internal-artifacts-cleanup.md`（暂停/交付清理规则） |
| `.loop-config.json` 配置字段（含 `output_format`、各 phase 开关、`max_rounds`、`clean_compile`、`coverage_threshold`、`refactor_phase`） | `README.md` → Loop Configuration |
| Fix Handoff 7 字段格式与 Fix Status 枚举 | `_shared/fix-handoff-format.md` |
| severity 四级分类与 severity → fix_priority 映射 | `_shared/severity-classification.md` |
| 4 级 location matching、并发分组、去重执行 | `javafx-developer/references/fix-consumption-protocol.md` |
| 技术栈决策清单（A1–K2）与约束矩阵 | `_shared/tech-stack-decisions.md` |
| 双格式输出约定（Markdown + JSON） | `_shared/output-format-convention.md` |
| 打包约束（jpackage 三平台） | `_shared/packaging-reference.md` |
| 内部文件清理规则 | `_shared/internal-artifacts-cleanup.md` |
| Combined Quality Gate 判定 | `_shared/severity-classification.md` §4.3（reviewer 静态 + 编译/测试验证合并判定） |

---

## 2. 标准指针措辞模板

各技能在 SKILL.md 中引用 Loop 协议时，选择适合自身语境的版本，**不复制协议正文**。

### 2.1 通用指针（推荐）

> Loop 协议的权威定义见 `_shared/loop-protocol-pointer.md` 与 `README.md`（Loop Configuration / Loop State Machine）。本技能在 loop 中的角色、状态贡献字段、序列化触发器均以这两处为准。

### 2.2 带阶段上下文的指针

> 本技能在 orchestrated loop 中参与 `<阶段名>` 阶段。Loop 协议、Combined Quality Gate、Serialization Triggers、State Recovery Protocol 的权威定义见 `_shared/loop-protocol-pointer.md` 与 `README.md`。本技能仅写入自身隔离字段 `<field_name>`，不修改共享状态。

### 2.3 简短指针

> Loop Orchestration Protocol：见 `_shared/loop-protocol-pointer.md`（single source of truth）。

---

## 3. 删除内联协议段落的指引

各技能 SKILL.md 中原有的 "Loop Orchestration Protocol" 段落（Loop State Machine 图、Loop Rules 表、Combined Quality Gate 真值表、Fix Handoff Format、Serialization Triggers 等副本）应替换为上述**一行指针**。

**保留范围**：各技能可保留与自身直接相关的最小语义（如 developer 保留 Fix Consumption Protocol 的 4-level matching、reviewer 保留自身 review dimensions），但 Loop 层面的协议（状态机、门控、序列化、恢复）一律以指针引用。

---

## 4. 引用关系

| 引用方 | 被引用的权威源 | 引用方式 |
|--------|----------------|----------|
| 所有技能 | `_shared/loop-protocol-pointer.md` + `README.md` | 标准指针（第 2 节模板） |
| 所有技能 | 本文件 | 指针措辞模板 |

---

## 5. 与缺失技能的关系说明

技能库早期文档曾引用 `javafx-orchestrator`、`javafx-runner`、`javafx-tester`、`javafx-deployer`、`javafx-docgen` 作为 Loop 协议/动态验证/深度测试/部署/文档生成的权威源，**这些技能当前不包含在本技能库中**。相应职责已回迁：

- **Loop 编排** → 本文件 + `README.md`（用户或集成层手动编排各技能，串接 handoff 文件）
- **动态运行验证（runner）** → developer 的编译/测试脚手架 + reviewer 的静态审查（`_shared/severity-classification.md` §4.2 的编译门禁条件并入 reviewer Gate）
- **深度测试（tester）** → developer 的 `templates/test/` TestFX/Mockito 脚手架（`mvn test`）
- **部署（deployer）** → developer 的 `references/ci-cd-pipeline.md`、`references/cross-platform-packaging.md`（由用户执行打包）
- **文档生成（docgen）** → developer 按需生成文档（README 明示 "documentation is provided on demand"）

---

*本文件为 Loop 协议的共享权威参考。若本文件与 `README.md` 存在不一致，以 `README.md` 为准。*
