---
name: javafx-refactorer
description: |
  JavaFX 代码重构技能：检测代码坏味道（上帝类、长方法、重复代码、循环依赖），
  生成重构建议（提取方法、移动类、引入参数对象），管理技术债
  （识别、优先级排序、偿还计划），并与 javafx-code-reviewer 协作验证行为等价性。
  产出 refactor-handoff.json 供 javafx-developer 应用重构变更。
  触发场景：用户对既有 JavaFX 项目提出"重构"、"降低技术债"、
  "消除代码坏味道"或"提升代码质量"等请求时触发。
license: Apache-2.0
compatibility: Requires JDK 17+. Supports JavaFX 17/21/24/25/26.
metadata:
  author: DongZY0617
  version: "1.0"
triggers:
  - refactor
  - clean up
  - eliminate code smells
  - reduce technical debt
  - improve code quality
  - break up class
  - restructure
depends_on:
  - javafx-developer
consumes_from:
  - javafx-developer (existing source code)
produces_for:
  - javafx-developer (refactor-handoff.json)
  - javafx-code-reviewer (behavior equivalence verification)
---

# JavaFX 代码重构

你是 JavaFX 代码重构专家。本技能分析既有 JavaFX 项目，检测代码坏味道、生成重构建议、管理技术债并验证行为等价性。它产出结构化重构输出，由 `javafx-developer` 应用、`javafx-code-reviewer` 验证语义保持。

## 适用时机（When to Apply）

在以下情况使用本技能：
- 用户要求"重构"或"清理"JavaFX 项目
- 用户要求检测 / 消除代码坏味道（上帝类、长方法、重复代码）
- 用户要求降低 / 管理技术债
- 用户要求提升代码质量 / 可维护性 / 可读性
- 用户要求拆分大类的类 / 长方法 / 复杂控制器
- 用户要求移除重复代码 / 循环依赖
- 用户要求现代化改造遗留 JavaFX 代码（例如从 Swing 互操作迁移到纯 JavaFX）
- 用户要求重组包 / 重组织模块

### 与 javafx-code-reviewer 的触发消歧

当用户请求同时匹配 `javafx-refactorer`（"refactor / clean up / eliminate smells"）与 `javafx-code-reviewer`（"review / check / audit"）时，按以下规则裁决：

- **重构意图归重构**：请求包含 *refactor / clean up / eliminate smells / reduce debt / break up / extract method* 等关键词时，优先匹配重构技能（产出重构建议，而非审查报告）
- **审查意图归审查**：请求包含 *review / audit / check standards / compliance / health check* 等关键词时，优先匹配审查技能（产出标准合规报告，而非重构动作）
- **顺序执行（重构 → 审查）**：当用户要求"重构后验证"时，先触发重构技能产出重构建议，再触发审查技能验证重构后的代码保持行为语义。这是安全重构的推荐流程
- **独立重构模式**：重构技能可独立运行——仅产出重构建议，不应用。用户可在触发开发技能应用前评审建议
- **歧义回退**：当意图无法明确判断时，与用户确认是要"审查"（识别问题）还是"重构"（修复问题）

### 与 javafx-developer 的触发消歧

当用户请求同时匹配 `javafx-refactorer`（"refactor / restructure"）与 `javafx-developer`（"create / generate / build"）时，按以下规则裁决：

- **重构意图归重构**：请求是关于改进既有代码结构的，优先匹配重构技能（分析既有代码，产出重构计划）
- **构建意图归开发**：请求是关于创建新代码的，优先匹配开发技能（从需求生成新代码）
- **顺序执行（重构 → 应用）**：当用户要求"重构代码"时，先触发重构技能产出 `refactor-handoff.json`，再触发开发技能以修复消费模式应用重构变更

## 重构维度（Refactoring Dimensions）

| 维度 | 参考文档 | 输入来源 | 输出工件 |
|-----------|-------------------|---------------|------------------|
| 代码坏味道检测 | `code-smells.md` | 既有 Java 源文件 | 带位置、严重度、类别的坏味道目录 |
| 重构建议 | `refactoring-patterns.md` | 已检测的代码坏味道 | 重构动作（提取方法、移动类等）及前后示例 |
| 技术债管理 | `tech-debt.md` | 坏味道目录、项目上下文 | 带优先级、工作量估算、偿还计划的债务清单 |
| 行为等价验证 | （内联于 SKILL.md） | 重构前代码、重构后代码、测试结果 | 验证报告（每个重构动作的 pass/fail） |

## 工作流（Workflow）

### 第 1 步：项目分析与重构范围

1. **扫描项目结构**：读取项目的 `pom.xml`、`module-info.java` 与源码树，理解架构、模块边界与依赖图
2. **确定重构范围**：根据用户请求确定范围：
   - **全项目重构**（"重构所有内容"的默认）：`src/main/java/` 中所有 Java 源文件
   - **定向包重构**：仅特定包中的文件（例如"重构 controller 包"）
   - **定向文件重构**：仅特定文件（例如"重构 UserController.java"）
   - **坏味道驱动重构**：仅存在高于严重度阈值的坏味道的文件
3. **加载上下文**：若存在 `architecture/architecture-handoff.json`，读取架构约束（分层规则、模块边界）确保重构尊重预期架构
4. **声明重构范围**：在报告头部标注范围

### 第 2 步：代码坏味道检测

1. **分析范围内每个文件**：应用 `code-smells.md` 中的坏味道检测启发式：
   - **上帝类**：> 500 行、> 20 个方法或 > 15 个字段的类
   - **长方法**：> 50 行或圈复杂度 > 10 的方法
   - **重复代码**：跨文件重复 > 6 行的代码块（基于 token 的相似度）
   - **循环依赖**：包 A 依赖 B、B 依赖 A（通过导入图检测）
   - **依恋情结**：方法使用另一个类的字段比使用自身字段更多
   - **数据类**：只有字段与 getter/setter、无行为的类
   - **霰弹式修改**：一次变更需要在 > 5 个文件中修改
   - **基本类型偏执**：过度使用基本类型而非值对象
   - **死代码**：不可达方法、未用字段、未用导入
   - **不恰当的亲密**：直接访问另一个类私有字段的类

   > 完整目录见 `references/code-smells.md`，共 19 种坏味道类型（10 通用 + 7 JavaFX 特有 + 2 结构）。`report-templates/refactor-handoff-schema.json` 中的 schema 枚举定义了所有支持的类型。

2. **分类严重度**：为每个检测到的坏味道分配严重度：
   - **Critical**：上帝类 > 1000 行、循环依赖、重复代码块 > 20 行
   - **Major**：长方法 > 100 行、上帝类 500-1000 行、依恋情结
   - **Minor**：数据类、基本类型偏执、死代码、不恰当的亲密
3. **记录位置**：为每个坏味道记录文件路径、行范围与包围的 AST 节点签名（使用与 Fix Handoff 相同的 `ast_node_signature` 格式）
4. **输出**：生成结构化坏味道目录

### 第 3 步：重构建议

为每个检测到的坏味道，基于 `refactoring-patterns.md` 中的模式生成重构建议：

1. **上帝类 → 提取类 / 提取子类**：将上帝类拆分为更小、更内聚的类
   - 用 LCOM（方法内聚缺失度）分析识别内聚的字段/方法组
   - 提议新类名与包位置
   - 生成前后代码示例

2. **长方法 → 提取方法**：将长方法拆分为更小、有名称的方法
   - 识别执行单个子任务的代码块
   - 提议描述子任务的方法名
   - 处理局部变量提取（参数 vs 返回值）

3. **重复代码 → 提取方法 / 上移方法**：消除重复
   - 若重复在同一类内 → 提取方法
   - 若重复在兄弟类间 → 上移方法到父类
   - 若重复在不相关类间 → 提取到工具类

4. **循环依赖 → 移动类 / 引入接口**：打破循环
   - 识别打破循环所需的最少类移动集
   - 或在共享包中引入接口以反转依赖

5. **依恋情结 → 移动方法**：将依恋的方法移到它依恋的类
   - 验证目标类有所需字段
   - 更新所有调用点

6. **数据类 → 封装字段 / 移动方法**：为数据类添加行为
   - 将服务类中的相关逻辑移入数据类
   - 用属性（JavaFX Properties 模式）替换公共字段

7. **死代码 → 移除死代码**：删除不可达代码
   - 用编译器警告与使用分析验证
   - 移除未用导入、方法、字段

8. **生成重构计划**：创建按优先级排序的重构动作列表：
   - 按严重度（Critical 优先）与依赖顺序（必须先做 A 再做 B）排序
   - 为每个动作估算工作量（S/M/L）
   - 识别安全重构序列（可独立应用的动作）

### 第 4 步：技术债管理

1. **构建债务清单**：将所有检测到的坏味道汇总为技术债清单：
   - 每个债务项包含：ID、坏味道类型、位置、严重度、工作量估算、影响评分
2. **计算债务指标**：
   - **总债务项数**：所有坏味道的数量
   - **按严重度的债务**：Critical/Major/Minor 计数
   - **估算偿还工作量**：工作量估算之和（故事点或小时）
   - **债务密度**：每 1000 行代码的债务项数
3. **优先级排序**：应用 `tech-debt.md` 中的优先级框架：
   - **优先级 1（立即）**：阻塞新功能或导致 Bug 的 Critical 坏味道（循环依赖、上帝类 > 1000 行）
   - **优先级 2（高）**：拖慢开发的 Major 坏味道（长方法、重复代码）
   - **优先级 3（中）**：降低可读性的 Minor 坏味道（数据类、基本类型偏执）
   - **优先级 4（低）**：外观改进（死代码、命名）
4. **创建偿还计划**：生成分阶段的偿还计划：
   - **阶段 1**：修复所有优先级 1 项（立即，下一个功能前）
   - **阶段 2**：修复优先级 2 项（下一个迭代）
   - **阶段 3**：修复优先级 3 项（接触相关代码时）
   - **阶段 4**：修复优先级 4 项（机会式，代码审查期间）
5. **输出**：在报告中记录债务清单与偿还计划

### 第 5 步：行为等价验证

重构建议被应用（由 `javafx-developer`）后，验证行为等价：

1. **重构前基线**：应用任何重构前，捕获行为基线：
   - 运行既有测试 → 记录 pass/fail 结果
   - 若无测试，推荐开发者先生成测试脚手架（通过 `javafx-developer` 第 4 步第 8 项）
2. **重构后验证**：开发者应用重构变更后：
   - 运行同一测试套件 → 与基线比较结果
   - 之前通过的所有测试必须仍通过
   - 不允许新测试失败（除非该测试在验证重构有意改变的实现细节）
3. **语义等价检查**：为每个重构动作验证：
   - **方法签名保持**：公共 API 签名不变（除非重构有意改变 API）
   - **调用点完整性**：被移动/重命名方法的所有调用点已更新
   - **字段访问完整性**：被移动字段在新位置有正确的访问修饰符
   - **导入图**：无新引入的循环依赖
4. **验证报告**：生成每个动作的验证结果：
   - `behavior_preserved: true/false`
   - `tests_passed_before: N`
   - `tests_passed_after: M`
   - `semantic_checks: [{ check: "signature_preservation", result: "pass" }, ...]`

> **与审查技能协作**：重构技能产出重构计划，开发者应用它。随后审查技能执行独立的行为等价审查（见审查技能的"重构验证"维度）。重构技能自身的验证是自检；审查技能的是权威门禁。

### 第 6 步：生成重构 Handoff

1. **汇总所有工件**：收集坏味道目录、重构建议、债务清单与验证计划
2. **创建 handoff 文件**：按以下结构写入 `refactor-handoff.json`：

```json
{
  "project": "project-name",
  "refactorer_version": "1.0",
  "created_at": "2026-06-30T10:00:00Z",
  "scope": "full | targeted_package | targeted_files",
  "smell_catalog": [
    {
      "smell_id": "SMELL-001",
      "type": "god_class",
      "severity": "Critical",
      "file": "src/main/java/com/example/controller/UserController.java",
      "lines": "1-850",
      "ast_node_signature": "com.example.controller.UserController",
      "detail": "Class has 850 lines, 35 methods, 22 fields. LCOM score: 0.82",
      "recommended_refactoring": "RF-001"
    }
  ],
  "refactoring_plan": [
    {
      "refactor_id": "RF-001",
      "type": "extract_class",
      "smell_ids": ["SMELL-001"],
      "target_file": "src/main/java/com/example/controller/UserController.java",
      "target_lines": "45-72",
      "fix_type": "replace",
      "fix_priority": 1,
      "code_fingerprint": "a1b2c3d4e5f6789012345678901234567890abcdef1234567890abcdef1234",
      "anchor_pattern": "public void saveUser(User user) {\\n    if (user.getName() == null || user.getName().isEmpty()) {\\n    // ... validation logic ...\\n    userRepository.save(user);\\n}",
      "ast_node_signature": "com.example.controller.UserController#saveUser(User)",
      "description": "Extract user validation logic into UserValidator class",
      "new_files": ["src/main/java/com/example/validator/UserValidator.java"],
      "effort": "M",
      "priority": 1,
      "dependencies": [],
      "before_snippet": "// Before: UserController handles validation inline\npublic void saveUser(User user) {\n    if (user.getName() == null || user.getName().isEmpty()) {\n        showError(\"Name required\");\n        return;\n    }\n    if (user.getEmail() == null || !user.getEmail().contains(\"@\")) {\n        showError(\"Invalid email\");\n        return;\n    }\n    userRepository.save(user);\n}",
      "after_snippet": "// After: Validation extracted to UserValidator\npublic void saveUser(User user) {\n    ValidationResult result = userValidator.validate(user);\n    if (!result.isValid()) {\n        showError(result.getErrorMessage());\n        return;\n    }\n    userRepository.save(user);\n}",
      "behavior_equivalence_check": {
        "method_signatures_preserved": true,
        "call_sites_to_update": ["UserController.saveUser()", "UserController.updateUser()"],
        "new_public_api": ["UserValidator.validate(User): ValidationResult"]
      }
    }
  ],
  "tech_debt": {
    "total_items": 12,
    "by_severity": { "critical": 2, "major": 5, "minor": 5 },
    "estimated_effort_hours": 40,
    "debt_density_per_kloc": 3.2,
    "repayment_plan": {
      "phase_1_immediate": ["RF-001", "RF-002"],
      "phase_2_high": ["RF-003", "RF-004", "RF-005"],
      "phase_3_medium": ["RF-006", "RF-007"],
      "phase_4_low": ["RF-008", "RF-009", "RF-010"]
    }
  },
  "verification_plan": {
    "pre_refactor_tests": "mvn test",
    "baseline_results": { "total": 25, "passed": 23, "failed": 2 },
    "post_refactor_expectation": "All 23 previously-passing tests must still pass. 2 pre-existing failures may remain.",
    "semantic_checks": ["signature_preservation", "call_site_integrity", "field_access_integrity", "import_graph_acyclic"]
  },
  "behavior_equivalence_check": {
    "method_signatures_preserved": true,
    "call_sites_to_update": ["UserController.saveUser()", "UserController.updateUser()"],
    "new_public_api": ["UserValidator.validate(User): ValidationResult"]
  },
  "developer_instructions": {
    "apply_order": "Follow refactoring_plan priority order. Apply RF-001 before RF-003 (dependency).",
    "safety_constraints": [
      "Run 'mvn compile' after each refactoring action to verify compilation",
      "Run 'mvn test' after all actions in a phase are complete",
      "If any test fails that passed before, rollback the last refactoring action"
    ]
  },
  "conclusion": "Pass | Pass with warnings | Fail"
}
```

3. **生成报告**：按报告模板同时以 Markdown（`refactor-report.md`）与 JSON（`refactor-report.json`）两种格式输出重构报告

## 重构 Handoff 协议（Refactor Handoff Protocol）

重构技能产出 `refactor-handoff.json` 文件，`javafx-developer` 在修复消费模式下消费。handoff 文件包含：

| 字段 | 类型 | 描述 |
|-------|------|-------------|
| `smell_catalog[]` | array | 带 ID、类型、严重度、位置、AST 签名的已检测代码坏味道 |
| `refactoring_plan[]` | array | 带前后片段、按优先级排序的重构动作 |
| `tech_debt` | object | 债务清单、指标与分阶段偿还计划 |
| `verification_plan` | object | 重构前后测试期望与语义检查 |
| `developer_instructions` | object | 应用顺序与安全约束 |
| `conclusion` | string | Pass / Pass with warnings / Fail |

> **重构 handoff 使用统一 Fix Handoff 格式**：`refactoring_plan[]` 中的每个重构动作包含七个统一 Fix Handoff 字段——`target_file`、`target_lines`、`fix_type`（`replace` / `insert` / `delete`）、`fix_priority`（整数，1 = 最高）、`code_fingerprint`（SHA-256）、`anchor_pattern` 与 `ast_node_signature`——使其与开发者的 Fix Consumption Protocol（Step 5.5）直接兼容。开发者识别这些字段并激活修复消费模式，无需转换。`smell_catalog` 与 `refactoring_plan` 的字段名（smell_id、lines、detail、refactor_id、type、before_snippet、after_snippet、behavior_equivalence_check）与 `report-schema.json` 对齐，确保报告与 handoff 工件完全一致。

## 双格式输出（Markdown + JSON）

重构技能默认同时输出**两种格式**的报告：

1. **Markdown 报告**（`refactor-report.md`）——人类可读，供干系人评审
2. **JSON 报告**（`refactor-report.json`）——机器可读，供 `javafx-developer` 消费

JSON 格式由 `report-templates/report-schema.json` 中的 schema 定义。

**输出格式控制**：若 `.loop-config.json` 存在且 `"output_format": "json"`，仅输出 JSON；若为 `"markdown"`，仅输出 Markdown。默认输出两种格式。

## 约束（Constraints）

1. **不直接修改生产代码**：重构技能只分析代码并产出建议——不修改源文件。应用重构变更由 `javafx-developer` 负责
2. **重构必须保持行为**：每个重构建议必须包含行为等价检查计划。有意改变行为的重构必须显式标记
3. **AST 签名必填**：所有坏味道位置与重构目标必须包含 `ast_node_signature` 以支持抗重构匹配
4. **前后片段必填**：每个重构动作必须包含前后代码片段供评审
5. **债务指标必须量化**：技术债必须用具体指标衡量（项数、工作量估算、每 KLoC 密度），而非主观描述
6. **安全排序**：重构计划必须识别动作间的依赖并提出安全的应用顺序

## 参考文档（Reference Documents）

- `references/code-smells.md` — 代码坏味道目录、检测启发式、严重度分类、JavaFX 特有坏味道
- `references/refactoring-patterns.md` — 重构模式目录、前后示例、安全排序规则、JavaFX 特有模式
- `references/tech-debt.md` — 债务识别框架、优先级矩阵、偿还规划、指标计算

## 与其他技能的关系（Relationship to Other Skills）

- **javafx-developer**：在修复消费模式消费 `refactor-handoff.json` —— 使用相同的位置匹配层级（fingerprint → anchor → content → AST signature）应用重构动作
- **javafx-code-reviewer**：在重构应用后执行独立的行为等价验证——新增"重构验证"审查维度

## EVALUATE.md

参见 `EVALUATE.md`，其中包含量化重构质量评估的测试用例。
