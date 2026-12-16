# 技术债管理参考（Technical Debt Management Reference）

本文档是 `javafx-refactorer` 技能中技术债管理的权威框架。它定义了如何将检测到的代码坏味道（参见 `code-smells.md`）转换为量化的、带优先级的、可偿还的债务清单。此框架的输出会填充 `refactor-handoff.json` 中的 `tech_debt` 对象，供 `javafx-developer` 在分阶段偿还时使用。

---

## 1. 债务识别框架（Debt Identification Framework）

技术债是因现在选择权宜方案而非更优的、耗时更长的方案而导致的未来返工隐含成本。在 JavaFX 项目中，债务在五个层面累积。

### 1.1 债务类型（Debt Types）

| 类型 | 定义 | JavaFX 示例 |
|------|------------|----------------|
| Code debt | 语句/方法层面低质量的实现 | 重复的校验代码块、处理器中的魔法数字 |
| Design debt | 糟糕的类/包结构、缺失的抽象 | God Class 控制器混合 CRUD + 校验 + 导出 |
| Architecture debt | 缺失或违背分层、被破坏的模块边界 | 控制器包导入 service 包，而 service 包又导入回控制器 |
| Test debt | 缺失、薄弱或不确定的测试 | 控制器逻辑因需要 FXML 才能实例化而完全没有测试 |
| Documentation debt | 缺失/过时的文档、Javadoc、FXML 注释、架构记录 | 没有 ADR 解释为何保留 SwingNode 互操作 |

### 1.2 债务来源（Sources of Debt）

债务由具体的压力引入，而不仅仅源于懒惰：

- **仓促的功能** —— 截止日期迫使走捷径（处理器中的内联数据库调用、跳过提取）
- **缺乏测试** —— 未测试的代码衰减更快，因为回归未被察觉
- **缺失架构** —— 没有分层规则意味着逻辑会漂移到任何能编译的地方
- **框架版本升级** —— JavaFX API 变更遗留旧的模式
- **第三方依赖漂移** —— 库持续演进；锁定版本累积 CVE 与不兼容性

### 1.3 债务与代码坏味道（Debt vs. Code Smell）

**代码坏味道**是症状——代码中的一种结构模式（例如一个 120 行的方法）。**技术债**是该坏味道的量化影响：维护它要花多少成本、它拖慢变更的程度、以及偿还它所需的努力。每个债务条目通过 `smell_id` 回连到一个坏味道；坏味道是证据，债务条目是修复它的业务理由。

### 1.4 JavaFX 特有债务来源（JavaFX-Specific Debt Sources）

| 来源 | 描述 | 典型坏味道 |
|--------|-------------|---------------|
| JavaFX 版本滞后 | 项目停留在 JavaFX 17 而 25 已是 LTS；错过 API 改进、安全修复和性能优化 | Dead Code、过时的 API 用法 |
| Swing 互操作债务 | `SwingNode`/`JFXPanel` 桥接在迁移早已可行后仍长期保留；线程桥接复杂度 | 紧耦合、阻塞 UI 线程 |
| CSS 技术债 | 硬编码颜色值散布在样式表中，没有主题变量系统 | CSS Class Explosion |
| FXML 结构性债务 | 单体式 FXML 文件（300+ 行、深嵌套）无法被复用或独立测试 | FXML God File |
| Property 误用债务 | 在 model/service 类中使用 `SimpleXxxProperty` 而非普通字段，或在需要绑定的地方用普通字段 | Property Misuse |

---

## 2. 债务清单模式（Debt Inventory Schema）

每个值得偿还的检测到的坏味道都会被记录为一条债务清单条目。该模式是机器可读的，并直接连接到坏味道目录。

```yaml
debt_id: DEBT-001
smell_id: SMELL-001            # link to smell catalog in code-smells.md
type: code | design | architecture | test | documentation
severity: Critical | Major | Minor
location: file:lines + ast_node_signature
impact_score: 1-10             # business impact of NOT fixing (10 = highest)
effort_estimate: S | M | L     # S < 1hr, M 1-4hr, L > 4hr
roi_score: impact_score / effort_normalized   # higher = fix first
status: open | in_progress | resolved | wont_fix
```

### 示例债务条目（Example Debt Items）

```yaml
# DEBT-001: God Class controller blocks all user-feature work
debt_id: DEBT-001
smell_id: SMELL-001
type: design
severity: Critical
location: "src/main/java/com/example/controller/UserController.java:1-850 | com.example.controller.UserController"
impact_score: 9
effort_estimate: L
roi_score: 1.13           # 9 / 8
status: open

# DEBT-002: Duplicated validation block across two controllers
debt_id: DEBT-002
smell_id: SMELL-004
type: code
severity: Major
location: "UserController.java:45-72, OrderController.java:38-65 | duplicated validate(User) block"
impact_score: 6
effort_estimate: S
roi_score: 6.0            # 6 / 1
status: open

# DEBT-003: Controller has no tests — regressions go undetected
debt_id: DEBT-003
smell_id: SMELL-013
type: test
severity: Major
location: "UserController.java (whole class) | 0% line coverage on saveUser/handleSave"
impact_score: 7
effort_estimate: M
roi_score: 2.33           # 7 / 3
status: open
```

---

## 3. 优先级矩阵（Prioritization Matrix）

### 3.1 影响 x 工作量象限（Impact x Effort Quadrant）

| | 低工作量（S） | 高工作量（L） |
|---|---|---|
| **高影响** | 速赢（Quick Win）—— 优先做 | 重大项目（Major Project）—— 谨慎规划 |
| **低影响** | 填充项（Fill-in）—— 伺机处理 | 重新考虑（Reconsider）—— 或许跳过 |

### 3.2 基于 ROI 的优先级（ROI-Based Prioritization）

ROI 衡量每单位工作量的偿还价值。ROI 越高越应优先修复。

- **公式**：`ROI = ImpactScore / EffortNormalized`
- **工作量归一化**：`S = 1`、`M = 3`、`L = 8`（小时近似）

| 优先级 | 级别 | 触发条件 |
|----------|-------|---------|
| P1 | 立即 | Critical 严重程度 或 ROI >= 4.0 |
| P2 | 高 | Major 严重程度 或 ROI 2.0–3.9 |
| P3 | 中 | Minor 严重程度且 ROI 1.0–1.9 |
| P4 | 低 | Minor 严重程度且 ROI < 1.0 |

### 3.3 计算示例（Worked Example）

五条债务条目，按 ROI 排序以确定优先级：

| 债务 ID | 影响 | 工作量 | 归一化 | ROI | 严重程度 | 优先级 |
|---------|--------|--------|------|-----|----------|----------|
| DEBT-002 | 6 | S | 1 | 6.00 | Major | P1（ROI >= 4） |
| DEBT-005 | 8 | M | 3 | 2.67 | Major | P2 |
| DEBT-003 | 7 | M | 3 | 2.33 | Major | P2 |
| DEBT-004 | 4 | S | 1 | 4.00 | Minor | P1（ROI >= 4） |
| DEBT-001 | 9 | L | 8 | 1.13 | Critical | P1（Critical） |

> DEBT-001 的 ROI 较低（1.13），但因 Critical 严重程度覆盖 ROI 而升级为 P1 —— 阻塞性债务无论成本如何都要偿还。

### 3.4 严重程度覆盖规则（Severity Override Rule）

ROI 是默认的排序信号，但严重程度可以覆盖它：

- **Critical 严重程度强制为 P1**，无论 ROI 如何 —— 阻塞功能或导致运行时故障的债务不能仅凭成本而被延期。
- **ROI 高（>= 4.0）的 Minor 条目被提升为 P1** —— 能显著减少债务数量的低成本速赢应立即抓住。
- 当两个条目优先级相同时，ROI 较高者在决胜中获胜。

---

## 4. 偿还规划（Repayment Planning）

### 4.1 分阶段策略（Phase-Based Strategy）

| 阶段 | 范围 | 时机 |
|-------|-------|--------|
| 阶段 1（立即） | 所有 P1 条目 | 在下一个功能开发开始之前 |
| 阶段 2（高） | 所有 P2 条目 | 下一个迭代 |
| 阶段 3（中） | 所有 P3 条目 | 在触碰相关代码时 |
| 阶段 4（低） | 所有 P4 条目 | 伺机处理，在代码评审期间 |

### 4.2 迭代集成（Sprint Integration）

将迭代容量的固定百分比分配给债务偿还，使进展连续而非偶发：

- 将迭代容量的 **20%** 预留用于债务偿还（例如，在 40 小时的迭代中，8 小时用于债务）
- P1 条目首先消耗此容量；剩余容量用于 P2/P3 条目
- 若无 P1 条目剩余，这 20% 滚动进入“债务缓冲”，供未来迭代使用

### 4.3 童子军规则（Boy Scout Rule）

> “总是让代码比你发现它时处于更好的状态。”

当开发者为任何功能或 bug 修复而触碰一个文件时，他们必须解决该文件中至少一条债务条目（最好是 ROI 最高的未处理条目）。这能防止即使没有安排专项偿还迭代时债务仍不断增长。

### 4.4 债务上限（Debt Ceiling）

定义最大债务密度阈值以防止失控累积：

- **上限**：`每千行代码（KLoC）少于 5 条债务条目`（1000 行代码）
- **超限时的行动**：冻结新功能开发，直到债务密度降至上限以下
- **度量**：每个迭代后重新计算；趋势必须持平或下降

---

## 5. 债务指标与报告（Debt Metrics and Reporting）

### 5.1 指标定义（Metric Definitions）

| 指标 | 定义 |
|--------|------------|
| 债务条目总数 | 所有未处理 + 处理中债务条目的数量 |
| 按严重程度的债务 | Critical / Major / Minor 计数 |
| 按类型的债务 | code / design / architecture / test / documentation 计数 |
| 估算的偿还工作量 | 工作量估算转换为小时（S=1、M=3、L=8）后的总和 |
| 债务密度 | 每 1000 行代码（KLoC）的债务条目数 |
| 债务趋势 | 随时间的变化量 —— 上升、持平或下降 |

### 5.2 示例债务指标仪表盘（Sample Debt Metrics Dashboard）

| 指标 | 当前 | 之前 | 趋势 |
|--------|---------|----------|-------|
| 债务条目总数 | 12 | 15 | 下降（-3） |
| Critical | 2 | 4 | 下降（-2） |
| Major | 5 | 6 | 下降（-1） |
| Minor | 5 | 5 | 持平 |
| 代码债 | 4 | 5 | 下降 |
| 设计债 | 3 | 3 | 持平 |
| 架构债 | 1 | 2 | 下降 |
| 测试债 | 3 | 4 | 下降 |
| 文档债 | 1 | 1 | 持平 |
| 估算的偿还工作量 | 40 小时 | 52 小时 | 下降 |
| 债务密度 | 3.2 / KLoC | 4.1 / KLoC | 下降 |
| 上限（5.0 / KLoC） | 低于 | 低于 | 正常 |

### 5.3 报告节奏（Reporting Cadence）

指标在三个检查点重新计算并刷新仪表盘：

- **每个迭代** —— 偿还容量被消耗后，重新计算密度与趋势。
- **每次发布** —— 对代码库进行完整重新扫描；移除已解决条目，添加新检测到的条目。
- **按需** —— 当开发者对触碰的文件触发童子军规则时，立即更新该文件的本地位债状态。

---

## 6. 债务管理工作流（Debt Management Workflow）

端到端流程作为循环重复进行，而非一次性的活动：

1. **识别债务** —— 运行坏味道检测（`code-smells.md`）；将每个坏味道分类到一种债务类型（第 1 节）。
2. **构建清单** —— 使用第 2 节模式为每个坏味道创建一条债务条目；将 `smell_id` 回连到目录。
3. **计算指标** —— 计算总条目数、按严重程度、按类型、工作量总和以及密度（第 5 节）。
4. **排序** —— 计算每条条目的 ROI；使用第 3 节矩阵分配 P1–P4；应用 Critical 严重程度覆盖。
5. **创建偿还计划** —— 将条目分组到阶段 1–4（第 4 节）；遵循 `refactoring-patterns.md` 中的重构依赖顺序。
6. **跟踪进展** —— 在条目被偿还时更新 `status`（open -> in_progress -> resolved）；每个迭代后重新计算指标。
7. **定期重新评估** —— 每个迭代或发布重新运行检测；随着代码库演进重新评定影响；移除不再适用的条目（设置 `status: wont_fix` 并记录原因）。

> 该工作流填充 `refactor-handoff.json` 中的 `tech_debt`：清单变成 `tech_debt.items[]`，指标填充 `tech_debt` 汇总字段，偿还计划映射到 `repayment_plan.phase_1_immediate` 至 `phase_4_low`。

---

## 参考文档（Reference Documents）

- `code-smells.md` — 本文档将其转换为量化债务清单的代码坏味道目录；每个 `smell_id` 将一条债务条目连接到其检测到的坏味道。
- `refactoring-patterns.md` — 偿还每条债务条目的重构模式；偿还计划的依赖顺序遵循该文档定义的安全排序规则。
