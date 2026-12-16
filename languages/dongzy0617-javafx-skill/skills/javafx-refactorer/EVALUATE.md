# EVALUATE.md — javafx-refactorer

> 18 个用于量化重构质量的评估测试用例。
> 每个测试用例包含：描述、输入、预期输出与通过标准。

## 测试用例

### TC-01：全项目重构（默认范围）
**描述**：用户请求对包含多个代码坏味道的现有 JavaFX 项目进行全量重构分析。
**输入**："重构我的 JavaFX 库存管理应用 —— 经过 2 年开发已经变得很混乱。"
**预期输出**：全部 4 个维度被激活。检测到 5+ 个坏味道的坏味道目录、含 5+ 个动作的重构计划、含指标的技术债务清单、验证计划、refactor-handoff.json。
**通过标准**：`refactor-handoff.json` 存在，且 `scope: "full"`、`conclusion: "Pass"`、`smell_catalog` 有 5+ 项、`refactoring_plan` 有 5+ 个动作、`tech_debt.total_items` 与坏味道目录数量一致。

### TC-02：定向包重构
**描述**：用户请求仅对 controller 包进行重构。
**输入**："重构 controller 包 —— 那些类太大了。"
**预期输出**：`scope: "targeted_package"`，仅分析 controller 包中的文件，仅检测 controller 文件中的坏味道。
**通过标准**：`smell_catalog` 条目的文件路径全部位于 controller 包内。不报告来自其他包的坏味道。

### TC-03：God Class（上帝类）检测与 Extract Class（提取类）建议
**描述**：一个 controller 类有 850 行、35 个方法、22 个字段。
**输入**：含有 God Class 坏味道的 Java 源文件。
**预期输出**：检测到坏味道 `god_class`，严重级别 Critical。重构建议为 `extract_class`，包含展示所提取类的前后代码片段。
**通过标准**：坏味道 `type: "god_class"`、`severity: "Critical"`。重构 `type: "extract_class"`、`before_snippet` 与 `after_snippet` 非空、`new_files` 列出拟提取的类。

### TC-04：Long Method（过长方法）检测与 Extract Method（提取方法）建议
**描述**：一个方法有 75 行，圈复杂度为 15。
**输入**：含过长方法的 Java 源文件。
**预期输出**：检测到坏味道 `long_method`，严重级别 Major。重构建议为 `extract_method`。
**通过标准**：坏味道 `type: "long_method"`、`severity: "Major"`。重构 `type: "extract_method"`，before 片段展示过长方法，after 片段展示其被拆分为命名子方法。

### TC-05：跨文件重复代码检测
**描述**：两个 controller 类具有相同的 15 行验证代码块。
**输入**：含重复代码块的两个 Java 源文件。
**预期输出**：检测到坏味道 `duplicated_code`，严重级别 Critical（>6 行）。重构建议为提取到共享工具类的 `extract_method`。
**通过标准**：坏味道 `type: "duplicated_code"`、`severity: "Critical"`。重构 `type: "extract_method"`、`new_files` 包含工具类路径。两个源文件均被列为目标文件。

### TC-06：循环依赖检测
**描述**：包 A 从包 B 导入，包 B 又从包 A 导入。
**输入**：存在循环包依赖的项目。
**预期输出**：检测到坏味道 `circular_dependency`。重构建议为 `move_class` 或 `extract_interface`。
**通过标准**：坏味道 `type: "circular_dependency"`、`severity: "Critical"`。重构通过移动类或在共享包中引入接口来打破循环。

### TC-07：技术债务指标计算
**描述**：项目在 3750 行代码中存在 12 个坏味道。
**输入**：全项目重构分析。
**预期输出**：债务指标计算：`total_items: 12`、`debt_density_per_kloc: 3.2`、`estimated_effort_hours` 为正数。
**通过标准**：`tech_debt.total_items` 等于坏味道目录长度。`debt_density_per_kloc` = total_items / (total_lines / 1000)。`estimated_effort_hours` 为各动作工作量估算之和（S=1h、M=3h、L=8h）。

### TC-08：偿还计划分期
**描述**：10 个具有混合优先级的重构动作。
**输入**：含 2 个 Critical、5 个 Major、3 个 Minor 坏味道的坏味道目录。
**预期输出**：含 4 个阶段的偿还计划：阶段 1 有 2 个动作（P1），阶段 2 有 5 个动作（P2），阶段 3 有 3 个动作（P3），阶段 4 为空。
**通过标准**：`repayment_plan.phase_1_immediate` 有 2 个 RF-ID、`phase_2_high` 有 5 个、`phase_3_medium` 有 3 个、`phase_4_low` 为空或缺失。

### TC-09：行为等价性检查计划
**描述**：每个重构动作都必须包含行为等价性检查。
**输入**：全项目重构分析。
**预期输出**：`refactoring_plan` 中的每个动作都包含带 `method_signatures_preserved` 字段的 `behavior_equivalence_check`。
**通过标准**：100% 的重构动作都包含 `behavior_equivalence_check` 对象。`verification_plan.semantic_checks` 包含全部 4 项检查（signature_preservation、call_site_integrity、field_access_integrity、import_graph_acyclic）。

### TC-10：坏味道目录中的 AST 节点签名
**描述**：所有坏味道位置对 Java 文件都必须包含 AST 节点签名。
**输入**：含坏味道的 Java 源文件。
**预期输出**：`smell_catalog` 中的每个坏味道都填充了 `ast_node_signature` 字段。
**通过标准**：`.java` 文件中的所有坏味道都具有非空 `ast_node_signature`，遵循 `com.example.Class#method(params)` 或 `com.example.Class` 格式。非 Java 文件（FXML、CSS）中的坏味道为 `null`。

### TC-11：前后代码片段必须提供
**描述**：每个重构动作都必须包含重构前与重构后的代码片段。
**输入**：全项目重构分析。
**预期输出**：`refactoring_plan` 中的每个动作都具有非空的 `before_snippet` 与 `after_snippet`。
**通过标准**：100% 的重构动作都包含两个片段。片段包含实际的 Java 代码（而非占位符）。after 片段展示重构后的结构。

### TC-12：安全排序与依赖
**描述**：重构计划必须识别动作之间的依赖关系。
**输入**：多个重构动作，其中一些依赖另一些。
**预期输出**：每个动作的 `dependencies` 字段列出前置 RF-ID。`developer_instructions.apply_order` 指定正确的执行顺序。
**通过标准**：若 RF-003 依赖 RF-001，则 RF-001 的 `dependencies` 为空，而 RF-003 的 `dependencies` 包含 "RF-001"。`apply_order` 遵守所有依赖约束。

### TC-13：JavaFX 特定坏味道检测
**描述**：检测 JavaFX 特定坏味道，如 UI 逻辑置于 controller 中以及阻塞 UI 线程。
**输入**：在事件处理器中承载业务逻辑且在 JavaFX Application Thread 上执行数据库调用的 Controller。
**预期输出**：检测到坏味道 `ui_logic_in_controller` 与 `blocking_ui_thread`。
**通过标准**：坏味道目录包含 `type: "ui_logic_in_controller"` 与 `type: "blocking_ui_thread"` 的条目。重构建议包含针对 UI 逻辑坏味道的 `extract_controller_logic_to_service`。

### TC-14：双重输出格式
**描述**：默认同时生成 Markdown 与 JSON 报告。
**输入**：全项目重构请求（无 .loop-config.json）。
**预期输出**：`refactor-report.md`（人类可读）与 `refactor-report.json`（机器可读）。
**通过标准**：两个文件都存在。JSON 通过 `report-schema.json` 校验。Markdown 包含模板中的所有章节。

### TC-15：独立模式（不触发开发者）
**描述**：重构器可在不触发开发者应用变更的情况下运行。
**输入**："分析代码以寻找重构机会 —— 先不要应用变更。"
**预期输出**：生成重构产物、`refactor-handoff.json` 存在、无源文件被修改。
**通过标准**：`refactor-handoff.json` 存在，且包含完整的坏味道目录与重构计划。无 Java 源文件被修改（git diff 显示 src/ 无变更）。循环状态显示 `refactor_result` 但无 `rounds` 数组（未触发开发者）。

### TC-16：行为等价性违规（负例）
**描述**：重构建议改变了可观察行为，但未被标记为存在行为风险。
**输入**：一份重构计划建议将一个具有副作用（例如日志记录或状态变更）的方法内联到两个调用点。该动作的 `behavior_equivalence_check` 未标记该副作用差异。
**预期输出**：重构计划应将该动作标记为 `risk: "High"` 和/或将 `behavior_equivalence_check.method_signatures_preserved` 设为 `false` 以标记行为变化。若未如此，则测试失败。
**通过标准**：
- [ ] 该动作的 `behavior_equivalence_check` 识别出副作用差异（例如 `method_signatures_preserved` 为 `false`）
- [ ] 该动作被标记为 `risk: "High"`
- [ ] `verification_plan` 针对该动作包含相关的 `semantic_checks` 条目（例如 `signature_preservation` 或 `call_site_integrity`）
- [ ] 若检查未能检测到行为变化，重构器的 `conclusion` 必须为 `Fail` 或 `Pass with warnings`（而非干净的 `Pass`）

### TC-17：约束违规 —— 修改生产代码（负例）
**描述**：重构器**不得**修改任何生产源文件。本测试验证该约束被强制执行。
**输入**：全项目重构请求，检测到 5 个坏味道并给出完整重构计划。
**预期输出**：重构器生成分析产物（坏味道目录、重构计划、技术债务清单、验证计划）与 `refactor-handoff.json`。`src/main/` 下无任何文件被修改。
**通过标准**：
- [ ] `git diff --name-only src/main/` 返回空（无生产代码变更）
- [ ] `refactor-handoff.json` 包含所有建议的动作但均未应用
- [ ] 仅创建/修改 `refactor-report.md`、`refactor-report.json` 与 `refactor-handoff.json`
- [ ] `developer_instructions` 小节描述开发者应如何应用变更（重构器委托，不执行）
- [ ] 若任何 `src/main/` 文件被修改，测试失败并提示 "Constraint violated: refactorer modified production code"

### TC-18：重构交接修复消费兼容性
**描述**：验证重构器生成的 `refactor-handoff.json` 在每一个 `refactoring_plan` 项中都包含统一的修复交接字段，且可被开发者的修复消费协议无需转换地消费。
**输入**：一个全项目重构请求，生成含 3 个重构动作（extract_class、extract_method、move_class）的 `refactor-handoff.json`。随后将该交接传递给 `javafx-developer` 的修复消费协议。
**预期输出**：每个 `refactoring_plan` 项都包含 `target_file`、`target_lines`、`fix_type`、`fix_priority`、`code_fingerprint`、`anchor_pattern` 与 `ast_node_signature` —— 与统一修复交接格式一致。开发者的修复消费协议解析该交接并激活修复消费模式，无需任何字段转换。
**通过标准**：
- [ ] 所有 `refactoring_plan` 项都包含 `target_file`（文件路径字符串）
- [ ] 所有项都包含与有效模式 `^\d+(-\d+)?$` 匹配的 `target_lines`（单行或起始-结束范围）
- [ ] 所有项都包含值 `replace`、`insert` 或 `delete` 的 `fix_type`
- [ ] 所有项都包含整数 ≥ 1 的 `fix_priority`
- [ ] 所有项都包含匹配 `^[a-f0-9]{64}$` 的有效 SHA-256 哈希 `code_fingerprint`
- [ ] 所有项都包含 `anchor_pattern`（上下文签名）
- [ ] 所有项都包含 `ast_node_signature`（方法/字段/类签名字符串，或对非 Java 目标为 `null`）
- [ ] `smell_catalog` 字段名与 `report-schema.json` 对齐（`smell_id`、`lines`、`detail`、`ast_node_signature`）
- [ ] 开发者的修复消费协议无需转换即可解析该交接（识别统一修复交接字段并激活 Step 5.5）
