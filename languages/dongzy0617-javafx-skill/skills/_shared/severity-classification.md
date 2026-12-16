# Severity Classification — Authoritative Definition

> **跨技能共享的单一真相源**。本文件定义 4 级严重性分类与 severity → fix_priority 映射。
> 引用方：`javafx-code-reviewer`、`javafx-refactorer`、`javafx-developer`。

---

## 1. 4 级严重性分类

所有发现的问题均分类为以下四级，该体系决定 fix priority 与处理建议。reviewer（静态审查）与编译/测试验证（developer 脚手架执行 `mvn test` / TestFX）复用同一四级体系，典型问题各自针对场景调整。

| Level | reviewer 定义 | 编译/测试验证定义 | 阻塞 |
|-------|---------------|------------------|------|
| **Critical** | 导致崩溃、数据丢失或严重内存泄漏 | 项目无法编译或应用无法启动 | 是 |
| **Major** | 违反核心标准，影响可维护性或存在性能瓶颈 | 打包失败或存在运行时风险，影响交付 | 否（本迭代内修复） |
| **Minor** | 违反编码标准或风格约定，不影响运行时 | 编译警告或非阻塞的运行时警告 | 否 |
| **Info** | 提升代码质量的优化建议，非违规 | 提升构建或运行效率的优化建议 | 否 |

**典型问题示例**：
- reviewer Critical：后台线程更新 UI、listener 未移除导致泄漏、NPE 风险
- 编译/测试 Critical：编译错误、FXML 加载失败、模块配置缺失导致启动崩溃
- reviewer Major：架构分层混乱、FXML-Controller 不匹配、低效 CSS
- 编译/测试 Major：jpackage 失败、启动超时、JavaFX 24+ 缺少 native access 配置

---

## 2. severity → fix_priority 映射（权威定义）

`fix_priority` 取值由 severity 等级决定（`fix-handoff-format.md` §2.4 引用本节）。

| Severity | fix_priority 区间 | 说明 |
|----------|-------------------|------|
| Critical | 1 ~ N（最小数字，最先执行） | 必须立即修复，阻塞发布/交付 |
| Major | N+1 ~ M（Critical 之后） | 本迭代内修复 |
| Minor | M+1 ~ K（Major 之后） | 建议修复 |
| Info | K+1 ~ ...（最后执行） | 方便时优化 |

**排序细则**：
- reviewer：`fix_priority` 按 `severity + 代码位置`（文件路径 + 行号）排序
- 编译/测试验证：`fix_priority` 按 `severity + 验证维度`（compile → static analysis → runtime → test → packaging）排序

---

## 3. Escalation / De-escalation 规则

每个检查项有默认 severity 基线，可根据实际影响上移或下移一级。

### 3.1 reviewer Escalation/De-escalation

| Check Item | Default | De-escalation | Escalation |
|------------|---------|---------------|------------|
| FX thread update violation | Critical | — (不可降级) | — |
| Listener not removed | Critical | Listener 生命周期与 Controller 同寿 → Major | 已导致 OOM → 保持 Critical |
| Binding not disposed | Critical | 短生命周期 view（如 dialog）→ Major | 长生命周期 view 且多 binding → 保持 Critical |
| Static reference holding UI | Critical | — (不可降级) | — |
| FX thread blocking call | Critical | 阻塞 <16ms（如小文件读取）→ Major | 阻塞 >1s 或网络 I/O → 保持 Critical |
| 架构分层混乱 | Major | 仅个别方法跨层 → Minor | 阻碍独立测试或多循环依赖 → Critical |
| FXML fx:id mismatch | Major | — (运行时必抛 LoadException) | — |
| 低效批量更新（循环 add） | Major | 数据量 <100 → Minor | 数据量 >10000 且在 FX thread → Critical |
| CSS using var() | Major | — (不支持语法) | — |
| 命名不规范 | Minor | — | Public API 命名违规影响调用方 → Major |
| Spring Boot 启动类直接继承 Application | Critical | — (容器初始化异常) | — |
| Controller 缺少 @Scope("prototype") | Major | 无状态字段 → Minor | 持有 @FXML 状态字段 → 保持 Major |

### 3.2 编译/测试验证 Escalation/De-escalation

| Check Item | Default | De-escalation | Escalation |
|------------|---------|---------------|------------|
| Compilation error | Critical | — (不可降级) | — |
| Module opens missing | Critical | 不影响当前功能 → Major | — |
| FXML load failure | Critical | — (必抛 LoadException) | — |
| CSS parse error | Major | 仅警告不影响渲染 → Minor | 导致 UI 无法显示 → Critical |
| Thread safety runtime exception | Critical | — (必抛 IllegalStateException) | — |
| JavaFX 24+ missing native access | Critical | — (必报 IllegalAccessError) | — |
| Startup timeout | Major | 首次冷启动，二次正常 → Minor | start() 中阻塞调用 → Critical |
| jpackage failure | Major | toolchain 未安装（环境问题）→ Info | module-path 配置错误导致产物不可运行 → Critical |
| JAR artifact missing | Critical | — (打包流程断裂) | — |
| Compilation warning | Minor | — | 大量 unchecked 警告掩盖类型错误 → Major |

### 3.3 静态分析工具 priority → severity 映射

工具 finding 永不映射为 Critical（Critical 保留给编译/运行时问题）：

| 工具 | priority | severity |
|------|----------|----------|
| SpotBugs | 1 (High) | Major |
| SpotBugs | 2 (Medium) | Minor |
| SpotBugs | 3 (Low) | Info |
| PMD | 1-2 | Major |
| PMD | 3 | Minor |
| PMD | 4-5 | Info |
| Checkstyle | error | Minor |
| Checkstyle | warning | Info |

### 3.4 分类约束

1. **每次最多浮动一级**：禁止跨级跳跃
2. **不可降级项保留基线**：标记 "不可降级" 的检查项即使影响较小也保留默认
3. **可追溯性**：发生升降级时，必须在报告 "Escalation/De-escalation Note" 字段记录触发条件
4. **severity 决定 fix_priority 与去重保留**：去重时保留 severity 更高者（`Critical > Major > Minor > Info`）

---

## 4. Gate 判定标准

### 4.1 reviewer Gate

| 结论 | 条件 |
|------|------|
| Pass | 无 Critical 或 Major，pass rate ≥ 80% |
| Conditional Pass | 有 Major 但无 Critical，所有 Major 有明确修复计划 |
| Fail | 有 Critical |

### 4.2 编译/测试验证 Gate

| 结论 | 条件 |
|------|------|
| Pass | 无 Critical 或 Major，所有检查项通过（或 skipped 项有文档说明），pass rate ≥ 80%，JaCoCo 行覆盖率 ≥ 60%（Controller/ViewModel 关键路径） |
| Conditional Pass | 有 Major 但无 Critical，所有 Major 有明确修复计划；运行时通过但打包有非阻塞问题 |
| Fail | 有 Critical（编译错误、启动失败等） |

### 4.3 Combined Quality Gate

reviewer 静态审查与编译/测试验证均完成后，综合两者 Gate 结论判定整体质量门（外部集成层或 developer 判定）。判定规则：两者任一 Fail → 整体 Fail；两者 Pass → 整体 Pass；其余为 Conditional Pass。**reviewer Gate 定义见 §4.1，编译/测试验证 Gate 定义见 §4.2**。

---

## 5. 引用关系

| 技能 | 用途 |
|------|------|
| `javafx-code-reviewer` | 为静态审查 issue 赋予 severity |
| `javafx-refactorer` | 为重构计划项赋予 severity（并入 `refactoring_plan[]`） |
| `javafx-developer` | 依据 severity 决定 fix_priority 排序与去重保留；执行编译/测试验证并映射 severity |
