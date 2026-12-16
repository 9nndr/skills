# Fix Handoff Format — Authoritative Definition

> **跨技能共享的单一真相源**。本文件定义 Fix Handoff 7 字段格式。
> 生成方：`javafx-code-reviewer`、`javafx-refactorer`。
> 消费方：`javafx-developer`（消费逻辑见 `javafx-developer/references/fix-consumption-protocol.md`）。
> 合并方：`javafx-developer`（standalone 模式去重时写入 `dedup_merged_from`；orchestrated 模式由外部集成层合并）。

---

## 1. 7 字段完整定义表

Fix Handoff 通过 7 个统一字段描述一次修复操作。reviewer（静态审查）与 refactorer（重构计划）生成的报告中，每个 issue 都携带完整 7 字段；refactorer 将 7 字段嵌入每个 `refactoring_plan[]` 数组项。

| # | 字段名 | 含义 | 格式 | 示例 |
|---|--------|------|------|------|
| 1 | `target_file` | 目标文件路径 | 项目相对路径（POSIX `/`） | `src/main/java/com/example/controller/UserController.java` |
| 2 | `target_lines` | 行范围 | `起始-结束`（闭区间，单行两值相同） | `10-15`、`45-45` |
| 3 | `fix_type` | 修复操作类型 | 枚举：`replace` / `insert` / `delete` | `replace` |
| 4 | `fix_priority` | 修复优先级（批量修复执行顺序） | 正整数，`1` = 最高 | `1` |
| 5 | `code_fingerprint` | 问题代码片段 SHA-256（归一化后计算） | 64 位十六进制 | `a3f5e8b2c1d4...` |
| 6 | `anchor_pattern` | 上下文签名（fingerprint 歧义时的次级定位） | 目标行前 2 行 + 后 2 行归一化拼接 | `...addListener(...)\n[TARGET]\nreturn result;...` |
| 7 | `ast_node_signature` | AST 级锚点（refactor-resistant 匹配） | `{pkg}.{Class}#{method}({params})` / `{pkg}.{Class}#{field}` / `{pkg}.{Class}`；非 Java 文件设为 `null` | `com.example.controller.UserController#handleSave(ActionEvent)` |

---

## 2. 字段补充说明

### 2.1 `target_file`
项目相对路径，POSIX `/` 分隔符（即使 Windows 上）。AST matching 可能重定位到不同文件。

### 2.2 `target_lines`
闭区间 `起始-结束`。由于前序修复可能改变行号（line drift），`target_lines` 是初始建议位置，最终位置由 developer 的 4 级 location matching 决定。

### 2.3 `fix_type`
| 枚举值 | 语义 | 需要 Corrected Example |
|--------|------|----------------------|
| `replace` | 替换 `target_lines` 指定代码段 | 是 |
| `insert` | 在 `target_lines` 之后插入 | 是 |
| `delete` | 删除 `target_lines` 指定代码段 | 否 |

### 2.4 `fix_priority`
正整数，`1` = 最高优先级。取值由 severity 等级决定，同一 severity 内部按代码位置（reviewer）或审查维度（refactorer）排序。**severity → fix_priority 映射见 `severity-classification.md` §2**。

### 2.5 `code_fingerprint`
对 `target_lines` 指定代码归一化（去除首尾空白）后计算 SHA-256。用于 developer location matching Level 1（primary）。

### 2.6 `anchor_pattern`
目标行前 2 行 + 后 2 行归一化拼接。用于 developer location matching Level 2（secondary），fingerprint 不匹配时在文件内搜索。

### 2.7 `ast_node_signature`
| 适用场景 | 格式 |
|----------|------|
| 方法级 | `{package}.{Class}#{methodName}({paramTypes})` |
| 字段级 | `{package}.{Class}#{fieldName}` |
| 类级 | `{package}.{Class}` |

非 Java 文件（FXML、CSS、`module-info.java`）设为 `null`。用于 developer location matching Level 4（refactor-resistant）。

---

## 3. 可选扩展字段：`dedup_merged_from`

- **类型**：字符串或字符串数组
- **含义**：记录本条目合并了哪些被丢弃条目的来源与 issue 标题
- **由谁写入**：developer（standalone 模式去重时）；orchestrated 模式下由外部集成层合并时写入
- **消费规则**：developer 检测到此字段时跳过去重（见 `javafx-developer/references/fix-consumption-protocol.md`）

---

## 4. 完整示例

```markdown
### [Critical] Background thread directly updating UI
- **Problem Description**: A background thread calls `label.setText("done")` without returning to the FX Application Thread.
- **Fix Handoff**:
  - `target_file: src/main/java/com/example/controller/UserController.java`
  - `target_lines: 42-42`
  - `fix_type: replace`
  - `fix_priority: 1`
  - `code_fingerprint: a3f5e8b2c1d4...`
  - `anchor_pattern: @FXML\nprivate Label statusLabel;\nnew Thread(...).start();\nlogger.info("done");`
  - `ast_node_signature: com.example.controller.UserController#handleSave(ActionEvent)`
```

---

## 5. Fix Status 枚举值

developer Fix Consumption Protocol 中，每个 fix 应用后记录的状态：

| 状态 | 含义 |
|------|------|
| `applied` | 修复成功应用（fingerprint 直接匹配） |
| `applied (relocated)` | 修复应用，位置经 content-based 匹配重定位（Level 3） |
| `applied (relocated by anchor)` | 修复应用，位置经 anchor 匹配重定位（Level 2） |
| `applied (relocated by AST: {old} → {new})` | 修复应用，位置经 AST 匹配重定位到不同文件（Level 4） |
| `skipped` | 修复被跳过（如目标文件无效） |
| `skipped (line drift)` | 4 级匹配全部失败 |
| `skipped (AST node not found)` | AST signature 匹配失败 |
| `failed` | 修复执行失败（文件未找到、磁盘满） |
| `rolled_back` | 修复已应用但导致编译失败，已回滚 |
| `rollback_failed` | 回滚本身失败——关键错误，项目可能不一致 |

---

## 6. 职责边界

| 职责 | 归属 |
|------|------|
| 7 字段格式定义 | **本文件**（`_shared/fix-handoff-format.md`） |
| Fix Status 枚举 | **本文件** |
| 4 级 location matching、并发分组、去重执行 | `javafx-developer/references/fix-consumption-protocol.md` |
| severity → fix_priority 映射 | `_shared/severity-classification.md` §2 |
| 合并去重逻辑（`dedup_merged_from` 写入） | developer（standalone）/ 外部集成层（orchestrated） |

---

## 7. 引用关系

| 技能 | 用途 |
|------|------|
| `javafx-code-reviewer` | 生成 Fix Handoff（7 字段） |
| `javafx-refactorer` | 嵌入 7 字段到 `refactoring_plan[]` |
| `javafx-developer` | 消费 Fix Handoff（消费逻辑见 `references/fix-consumption-protocol.md`）并合并去重 |
