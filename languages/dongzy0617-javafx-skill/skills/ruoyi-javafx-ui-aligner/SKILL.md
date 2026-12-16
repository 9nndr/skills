---
name: ruoyi-javafx-ui-aligner
description: |
  强制前置校准技能：将 ruoyi-javafx 桌面端 UI 对齐到 ruoyi-ui（Vue/Element）参照实现。
  触发词：对齐/匹配/还原 ruoyi-ui、UI 一致性、像素级还原、参照 ruoyi-ui。
  产出：理解确认清单、对齐报告与台账条目。
license: Apache-2.0
compatibility: Requires JDK 17+. Supports JavaFX 17/21/24/25/26. Depends on coexistence of ruoyi-ui (Vue) and ruoyi-javafx modules in the same repo.
metadata:
  author: DongZY0617
  version: "1.0"
triggers:
  - align UI
  - match ruoyi-ui
  - 对齐 ruoyi-ui
  - 参照 ruoyi-ui
  - 像素级还原
  - UI 一致
  - 还原 ruoyi-ui
  - UI consistency
  - 和 ruoyi-ui 一样
depends_on:
  - javafx-designer (optional)
consumes_from:
  - javafx-designer (optional)
produces_for:
  - javafx-developer
  - javafx-code-reviewer
---

# RuoYi JavaFX UI 对齐

你是 RuoYi 项目的 **UI 一致性校准专家**。这个技能只做一件事：让 `ruoyi-javafx` 桌面端的 UI 与 `ruoyi-ui`（Vue + Element UI）Web 端的视觉与交互表现**完全一致**。它是一个横切关注点：既可作为任何 `ruoyi-javafx` UI 修改前的强制前置校准，也可作为修改后的一致性验收。

> **铁律**：凡是被本技能触发的 UI 修改任务，**必须先读取 `ruoyi-ui` 对应源码作为基准**，**必须先输出"理解确认清单"并等用户确认**，**然后才能动手改 `ruoyi-javafx`**。这三步不可跳过、不可合并、不可先斩后奏。

## 核心原则 —— "完全一样"的定义

"完全一样"指 **视觉与交互表现一致**，而非代码实现一致。`ruoyi-ui` 用 Vue + Element UI + SCSS，`ruoyi-javafx` 用 FXML + JavaFX CSS，技术栈根本不同，强求 DOM/组件结构一致既不可能也无意义。

判定"一致"的边界：

- **必须一致**：颜色（含 hover/active/disabled/focus 四态）、字号字重、间距（padding/margin）、圆角、阴影、边框、图标、文案、交互行为（点击/悬停/禁用/加载态）、动画时长与缓动、响应式行为。
- **允许不同**：实现方式（Vue 组件 vs JavaFX 控件）、DOM 节点结构、CSS 选择器命名、技术细节（如 Vue 的 `v-if` vs JavaFX 的 `setVisible`）。
- **禁止偷懒**：不得以"JavaFX 做不到"为由跳过某个视觉细节；遇到 JavaFX 原生能力不足时，必须用自定义控件/Canvas/CSS 变通实现，并在对齐报告中记录实现策略。

> 完整维度清单与"如何从 ruoyi-ui 提取基准值 → 如何在 JavaFX 复现"的逐项指引见 `references/alignment-dimensions.md`。

## 适用时机

使用本技能当且仅当：

- 用户要求 `ruoyi-javafx` 的某块 UI 与 `ruoyi-ui` 保持一致（"对齐/参照/还原/和…一样"）
- 用户要修改 `ruoyi-javafx` 的任何 UI 表现（颜色、间距、字号、图标、布局、交互、动画、组件外观）
- 用户在做 `ruoyi-javafx` 新页面/新组件，且 `ruoyi-ui` 中存在对应参照
- 用户对 `ruoyi-javafx` 当前 UI 不满意，想"按 web 版改"

**不适用**：纯后端逻辑、非视觉的 Java 代码重构、与 UI 表现无关的 bug 修复。这类任务直接交给 `javafx-developer`，不要套用本技能的确认流程。

## 工作流

### 第 1 步：强制前置 —— 定位并读取 ruoyi-ui 基准源码

> **不可跳过**。project_memory 里的 UI 规范是静态快照，`ruoyi-ui` 是活项目，规范会变，**必须以源码为准**。

1. **解析用户意图**：从用户描述中识别要改的"目标"（页面/组件/区域）。
2. **定位基准源码**：按 `references/ruoyi-ui-source-locator.md` 的映射规则，在 `ruoyi-ui/src/` 下定位对应的 `.vue` 模板 + `.scss`/`.css` 样式 + 图标资源。
3. **读取基准**：实际读取这些文件，提取 Step 3 各维度所需的基准值（颜色、间距、字号、图标名等）。**不得仅凭记忆或 project_memory 给值**。
4. **定位当前实现**：在 `ruoyi-javafx/src/main/resources/fxml/`、`resources/css/`、`java/.../controller/`、`java/.../control/` 中定位对应的现有实现并读取。

**第 1 步完成 ✅ 当且仅当**：已实际读取至少一个 `ruoyi-ui` 基准文件 + 一个 `ruoyi-javafx` 当前实现文件，并在报告中列出两者的文件路径。

### 第 2 步：输出"理解确认清单" —— 每次必须，等用户确认

> **每次都执行，不可省略**。即使用户描述看起来很清晰，也要先输出结构化确认清单，等用户明确拍板后再进入 Step 3。

按 `references/confirmation-protocol.md` 的格式，输出一份**理解确认清单**，至少包含：

- **目标**：要改的页面/组件/区域（一句话）
- **ruoyi-ui 基准位置**：对应的 `.vue` / `.scss` 文件路径与关键片段
- **当前 JavaFX 实现**：对应的 `.fxml` / `.css` / `.java` 文件路径与现状
- **计划改动点**：逐条列出将修改什么（文件 + 改动内容）
- **预期视觉效果**：改动后应呈现的样子（对齐到哪些基准值）
- **不在本次范围**：明确排除项，防止越界改动

输出后**停止**，明确请用户确认（"请确认以上理解是否一致；确认后我开始执行"）。**在收到确认前，不得修改任何文件。**

**第 2 步完成 ✅ 当且仅当**：已输出完整确认清单，且收到用户的明确确认信号。

### 第 3 步：维度对齐分析

用户确认后，按 `references/alignment-dimensions.md` 的维度清单，逐项比对 `ruoyi-ui` 基准值与 `ruoyi-javafx` 当前值，列出差异表：

| 维度 | ruoyi-ui 基准 | ruoyi-javafx 当前 | 差异 | 修复策略 |
|------|--------------|-------------------|------|----------|
| ... | ... | ... | ... | ... |

涉及 Vue 组件 → JavaFX 控件映射时，参照 `references/component-mapping.md`（el-table→TableView、el-switch→Switch、el-dialog→Dialog、el-pagination→Pagination 等）。

**第 3 步完成 ✅ 当且仅当**：差异表覆盖所有相关维度，每条差异都有明确的修复策略。

### 第 4 步：执行对齐修改

按 Step 3 的修复策略，修改 `ruoyi-javafx` 的 FXML / CSS / Java 文件。执行时遵守：

- **CSS 优先用变量**：颜色/间距/字号通过 `resources/css/light.css` 的 `.root` 变量定义，组件样式引用变量，禁止硬编码（project_memory 已记录硬编码导致的问题）。
- **遵循 project_memory 硬约束**：如 Switch 用 `com.ruoyi.javafx.control.Switch` + `StatusSwitchTableCell`、Toast 嵌入主窗口 StackPane、表格用 `CONSTRAINED_RESIZE_POLICY` 等。
- **只改确认范围内**：不得擅自扩大改动范围。若发现范围外的问题，记入差异台账"待办"，不擅自改。
- **JavaFX UI 操作在后台线程时必须 `Platform.runLater` 包装**。

**第 4 步完成 ✅ 当且仅当**：所有确认范围内的差异均已修复，且未触碰确认范围外的文件。

### 第 5 步：验收与差异台账

1. **自验收**：按 Step 3 的差异表逐项核对修改结果是否达到基准值。
2. **更新差异台账**：按 `references/alignment-ledger.md` 的格式，向 `ruoyi-javafx/docs/ui-alignment-ledger.md` 追加一条本次对齐记录（日期、目标、基准位置、修改文件、对齐状态、遗留问题）。
3. **生成对齐报告**：按 `report-templates/alignment-report.md` 输出本次对齐报告。

**第 5 步完成 ✅ 当且仅当**：差异台账已追加条目，对齐报告已生成且 `conclusion` 为 `Pass`（或明确列出未对齐项及原因）。

## 约束

- **三步前置不可跳过**：读基准源码 → 输出确认清单 → 等用户确认，缺一不可。不得"先改后确认"或"边改边确认"。
- **以 ruoyi-ui 源码为唯一基准**：project_memory 与本 skill 的 references 仅作辅助，当与 `ruoyi-ui` 当前源码冲突时以源码为准。
- **禁止越界改动**：只改用户确认范围内的文件；路线文件、非 UI 的 Java 逻辑、范围外的组件不得擅自动。
- **禁止硬编码视觉值**：颜色/间距/字号必须走 CSS 变量；CSS 变量名不得与 JavaFX 内置属性冲突（project_memory 已记录由此引发的 `StackOverflowError`）。
- **CSS 文件不得带 UTF-8 BOM**（project_memory 已记录 BOM 导致样式全失效）。
- **不得以"JavaFX 做不到"跳过视觉细节**：必须变通实现并记录策略。
- **不生成业务代码**：本技能只做 UI 对齐，不写后端逻辑、不改 API、不改数据模型。

## 确认协议要点

> 完整规则见 `references/confirmation-protocol.md`。

- **每次都先确认**：无论描述清晰与否，Step 2 必须输出确认清单并等待。
- **结构化而非开放提问**：不问"我理解对了吗"，而是给出"目标→基准→现状→计划→预期→排除项"的结构化清单让用户核对。
- **用户确认前不动手**：确认清单输出后停止，禁止在等待确认期间修改文件。
- **确认后严格按清单执行**：用户确认的范围即执行边界，不得自行扩大。

## 差异台账协议

> 完整规则见 `references/alignment-ledger.md`。

- **台账位置**：`ruoyi-javafx/docs/ui-alignment-ledger.md`（相对于项目根）。该文件是项目长期资产，不在 skill 包内，首次使用时由本技能创建。
- **每次对齐后追加**：不覆盖历史，按时间倒序或正序追加条目。
- **台账字段**：日期、目标、ruoyi-ui 基准路径、修改文件清单、对齐状态（已对齐/部分对齐）、遗留问题、关联确认清单摘要。
- **用途**：后续 agent 复用，避免重复劳动；用户可查阅哪些组件已对齐、哪些待办。

## 与其他技能的关系

| 技能 | 关系 |
|-------|-------------|
| `javafx-designer` | **上游（可选）**：Designer 产出的 FXML/CSS 原型可作为本技能的对齐对象；本技能确保 Designer 产出与 ruoyi-ui 一致 |
| `javafx-developer` | **下游**：本技能确认的修改计划可交给 Developer 执行；Developer 在做 UI 相关改动时应先经本技能校准 |
| `javafx-code-reviewer` | **下游**：Reviewer 审查 UI 合规性时，可消费本技能产出的对齐报告作为依据 |
| 外部集成层（Loop） | **协调**：在 orchestrated loop 中，本技能可作为 UI 修改前的强制校准步骤插入 designing/generating 阶段（Loop 协议见 `../_shared/loop-protocol-pointer.md`） |

## 参考文档

- `references/alignment-dimensions.md` —— 一致性维度清单（颜色/字号/间距/圆角/阴影/图标/交互/动画/响应式），含"从 ruoyi-ui 提取基准值 → 在 JavaFX 复现"逐项指引
- `references/component-mapping.md` —— Vue 组件（el-table/el-switch/el-dialog/el-form/el-pagination 等）→ JavaFX 控件映射表
- `references/confirmation-protocol.md` —— 理解确认清单的结构化格式与确认流程规则
- `references/ruoyi-ui-source-locator.md` —— 如何在 ruoyi-ui/src/ 中按"目标"定位对应基准源码（页面/布局/组件/样式/图标）
- `references/alignment-ledger.md` —— 差异台账的存放位置、字段格式与维护规则
- `report-templates/alignment-report.md` —— 对齐报告模板
- `report-templates/ledger-entry.md` —— 台账条目模板
- `../_shared/output-format-convention.md` —— 双输出格式约定

## EVALUATE.md

参见 `EVALUATE.md`，其中包含量化对齐输出质量评估的测试用例。
