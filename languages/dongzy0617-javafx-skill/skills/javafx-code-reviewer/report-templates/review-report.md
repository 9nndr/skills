# JavaFX 代码评审报告

> **用法**：本模板是评审报告的可复用骨架。生成实际报告时，请替换所有 `[placeholder]` 占位内容，删除不需要的章节，并填写实际评审数据。报告必须包含三个部分：评审摘要、问题清单与符合性总结。

---

## 评审摘要（Review Summary）

- **评审模式**：[全面评审 / 增量评审 / 定向维度评审]
- **评审范围**：[涉及的清单或维度列表]
- **项目上下文**：JavaFX [版本] / JDK [版本] / [构建工具] / [是否集成 Spring Boot 或第三方库]
- **评审文件数**：[N] 个 Java / [M] 个 FXML / [K] 个 CSS / [其他]
- **评审日期**：[YYYY-MM-DD]
- **发现问题总数**：[X]（严重：[a] / 主要：[b] / 次要：[c] / 提示：[d]）
- **评审结论**：[通过 / 有条件通过 / 不通过]

---

## 问题清单（Issue List）

> 问题按严重程度降序排列（严重 -> 主要 -> 次要 -> 提示）；同一级别内按代码位置排序。同一根因的多种表现合并为一个问题。

### [严重] 问题 1：[问题标题]

- **维度**：[代码结构 / UI 线程安全 / FXML 规范 / 内存泄漏风险 / 性能 / 深度合规审计]
- **问题描述**：[问题的具体描述，说明它为何是问题]
- **代码位置**：`[文件路径]:[行号范围]`
- **问题代码**：
  ```java
  // [问题代码片段]
  ```
- **影响分析**：[实际运行时影响：崩溃 / 性能下降 / 内存增长 / 仅样式问题 等]
- **优化建议**：[如何修复，说明修复思路]
- **修正示例**：
  ```java
  // [修正后的代码]
  ```
- **规则引用**：[引用 references/ 中的规则条目，格式：`文档名称 -- 检查项标题`]
- **升级/降级说明**：[若严重程度偏离默认基线，注明触发条件；若处于默认基线，填写"默认基线"]
- **修复交接（Fix Handoff）**：
  - `target_file: [文件路径]`
  - `target_lines: [起始行]-[结束行]`
  - `fix_type: [replace / insert / delete]`
  - `fix_priority: 1`
  - `code_fingerprint: [问题代码片段的 sha256 哈希]`
  - `anchor_pattern: [前 2 行 + 后 2 行，规范化]`
  - `ast_node_signature: [com.example.Class#method(params) 或非 Java 文件填 null]`

---

### [严重] 问题 2：[问题标题]

- **维度**：[维度名称]
- **问题描述**：[描述]
- **代码位置**：`[文件路径]:[行号范围]`
- **问题代码**：
  ```java
  // [问题代码片段]
  ```
- **影响分析**：[影响]
- **优化建议**：[建议]
- **修正示例**：
  ```java
  // [修正后的代码]
  ```
- **规则引用**：[`文档名称 -- 检查项标题`]
- **升级/降级说明**：[说明]
- **修复交接（Fix Handoff）**：
  - `target_file: [文件路径]`
  - `target_lines: [起始行]-[结束行]`
  - `fix_type: [replace / insert / delete]`
  - `fix_priority: 2`

---

### [主要] 问题 3：[问题标题]

- **维度**：[维度名称]
- **问题描述**：[描述]
- **代码位置**：`[文件路径]:[行号范围]`
- **问题代码**：
  ```java
  // [问题代码片段]
  ```
- **影响分析**：[影响]
- **优化建议**：[建议]
- **修正示例**：
  ```java
  // [修正后的代码]
  ```
- **规则引用**：[`文档名称 -- 检查项标题`]
- **升级/降级说明**：[说明]
- **修复交接（Fix Handoff）**：
  - `target_file: [文件路径]`
  - `target_lines: [起始行]-[结束行]`
  - `fix_type: [replace / insert / delete]`
  - `fix_priority: 3`

---

### [次要] 问题 4：[问题标题]

- **维度**：[维度名称]
- **问题描述**：[描述]
- **代码位置**：`[文件路径]:[行号范围]`
- **问题代码**：
  ```java
  // [问题代码片段]
  ```
- **影响分析**：[影响]
- **优化建议**：[建议]
- **修正示例**：
  ```java
  // [修正后的代码]
  ```
- **规则引用**：[`文档名称 -- 检查项标题`]
- **升级/降级说明**：[说明]
- **修复交接（Fix Handoff）**：
  - `target_file: [文件路径]`
  - `target_lines: [起始行]-[结束行]`
  - `fix_type: [replace / insert / delete]`
  - `fix_priority: 4`

---

### [提示] 问题 5：[问题标题]

- **维度**：[维度名称]
- **问题描述**：[描述]
- **代码位置**：`[文件路径]:[行号范围]`
- **问题代码**：
  ```java
  // [问题代码片段]
  ```
- **影响分析**：[影响]
- **优化建议**：[建议]
- **修正示例**：
  ```java
  // [修正后的代码]
  ```
- **规则引用**：[`文档名称 -- 检查项标题`]
- **升级/降级说明**：[说明]
- **修复交接（Fix Handoff）**：
  - `target_file: [文件路径]`
  - `target_lines: [起始行]-[结束行]`
  - `fix_type: [replace / insert / delete]`
  - `fix_priority: 5`

---

## 符合性总结（Compliance Summary）

> 列出每个维度的检查项数量、通过数量、失败数量及通过率。

| 维度 | 检查项 | 通过 | 失败 | 通过率 |
|-----------|-------------|--------|--------|-----------|
| 代码结构 | 5 | [N] | [N] | [N%] |
| UI 线程安全 | 6 | [N] | [N] | [N%] |
| FXML 规范 | 8 | [N] | [N] | [N%] |
| 内存泄漏风险 | 7 | [N] | [N] | [N%] |
| 性能 | 9 | [N] | [N] | [N%] |
| 深度合规审计 | [N] | [N] | [N] | [N%] |
| **合计** | **[N]** | **[N]** | **[N]** | **[N%]** |

---

## 评审结论（Review Conclusion）

[根据问题统计与严重程度分布，给出总体评审结论：]

- **通过**：无严重或主要问题，通过率 >= 80%
- **有条件通过**：有主要问题但无严重问题，且所有主要问题均有明确修复计划
- **不通过**：存在严重问题，发布前必须修复

**结论**：[通过 / 有条件通过 / 不通过]

**建议**：
1. [建议 1：例如，优先修复所有严重问题]
2. [建议 2：例如，在本迭代内规划主要问题的修复]
3. [建议 3：例如，次要问题可在下一迭代批量修复]

---

> **报告说明（Report Notes）**：
> - 本报告中的代码片段、文件路径、类名与 API 名称保持英文，不做翻译
> - 规则引用统一引用 `references/` 中的文档条目，格式为 `文档名称 -- 检查项标题`
> - 修复交接（Fix Handoff）字段可直接被 `javafx-developer` 或自动化工具消费以执行修复
> - `fix_priority` 按严重程度 + 代码位置排序，1 为最高优先级，用于批量修复时的排序
> - `code_fingerprint` 是问题代码片段（空白字符规范化后）的 SHA-256 哈希，供 `javafx-developer` 在行号发生偏移时进行抗漂移匹配
> - `anchor_pattern` 是周围上下文签名（前 2 行 + 后 2 行），当指纹匹配出现歧义时用作次级定位器
> - `ast_node_signature` 是方法/字段/类的全限定签名（例如 `com.example.Class#method(params)`），当代码被移动或重命名时用作抗重构定位器；非 Java 文件填 `null`
> - **闭环（Closed-Loop）**：本报告可触发自动化的闭环循环。`javafx-developer` 通过其**修复消费协议**（Fix Consumption Protocol，步骤 5.5）消费修复交接条目，随后自动触发增量复查与复验。循环规则、终止条件及合并质量门禁请参见各技能的 **SKILL.md** 中的 **循环编排协议**（Loop Orchestration Protocol）。

---

## JSON 输出格式（可选）

除上述 Markdown 报告外，还可生成 JSON 版本，供 `javafx-developer`、CI/CD 流水线或 IDE 插件以程序化方式消费。JSON 格式包含与 Markdown 报告相同的信息，但采用机器可读结构，并提供独立的 `fix_handoffs` 数组用于直接执行修复消费。

### JSON 结构（Schema）

```json
{
  "report_type": "code-review",
  "report_version": "1.0",
  "generated_at": "2026-06-29T10:00:00Z",
  "project": "project-name",
  "review_mode": "full | incremental | targeted",
  "round": 1,
  "summary": {
    "conclusion": "Pass | Conditional Pass | Fail",
    "pass_rate": 0.85,
    "total_issues": 10,
    "critical_count": 2,
    "major_count": 3,
    "minor_count": 4,
    "info_count": 1
  },
  "issues": [
    {
      "id": 1,
      "severity": "Critical",
      "dimension": "Code Structure",
      "title": "Issue title",
      "description": "Issue description",
      "file": "src/main/java/com/example/controller/MainController.java",
      "lines": "45-60",
      "rule_reference": "structure-review.md -- Layer Separation",
      "problematic_code": "code snippet...",
      "corrected_example": "corrected code...",
      "fix_handoff": {
        "target_file": "src/main/java/com/example/controller/MainController.java",
        "target_lines": "45-60",
        "fix_type": "replace",
        "fix_priority": 1,
        "code_fingerprint": "sha256-hash-of-snippet",
        "anchor_pattern": "context signature lines",
        "ast_node_signature": "com.example.controller.MainController#handleSave(ActionEvent)"
      }
    }
  ],
  "fix_handoffs": [
    {
      "target_file": "src/main/java/com/example/controller/MainController.java",
      "target_lines": "45-60",
      "fix_type": "replace",
      "fix_priority": 1,
      "code_fingerprint": "sha256-hash-of-snippet",
      "anchor_pattern": "context signature lines",
      "ast_node_signature": "com.example.controller.MainController#handleSave(ActionEvent)",
      "corrected_example": "corrected code...",
      "issue_id": 1,
      "severity": "Critical"
    }
  ],
  "loop_state": {
    "current_round": 1,
    "convergence_trend": [10],
    "next_action": "fixing | incremental_review_and_verify | passed"
  }
}
```

### 字段说明（Field Reference）

| 字段 | 类型 | 是否必需 | 说明 |
|-------|------|----------|-------------|
| `report_type` | string | 是 | 固定为 `"code-review"` |
| `report_version` | string | 是 | Schema 版本，当前为 `"1.0"` |
| `generated_at` | string | 是 | ISO 8601 时间戳 |
| `project` | string | 是 | 项目名称 |
| `review_mode` | string | 是 | `full`、`incremental` 或 `targeted` |
| `round` | number | 是 | 当前循环轮次 |
| `summary.conclusion` | string | 是 | `Pass`、`Conditional Pass` 或 `Fail` |
| `summary.pass_rate` | number | 是 | 通过率 0.0-1.0 |
| `summary.*_count` | number | 是 | 按严重程度的问题数量 |
| `issues[].fix_handoff` | object | 否 | 仅对有计划的问题存在 |
| `fix_handoffs` | array | 是 | 所有修复交接的独立数组，按 `fix_priority` 排序 |
| `loop_state` | object | 是 | 当前循环状态快照 |

> **注意**：JSON 报告与 Markdown 报告一同保存为 `review-report.json`。`javafx-developer` 的修复消费协议可解析任一格式——JSON 适合自动化，Markdown 适合人工审阅。
