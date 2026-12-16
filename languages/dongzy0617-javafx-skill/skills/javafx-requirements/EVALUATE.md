# EVALUATE.md — javafx-requirements

> 用于量化 `javafx-requirements` 技能需求工程质量的评估测试用例。

## 评估维度 (Evaluation Dimensions)

| 维度 | 权重 | 说明 |
|-----------|--------|-------------|
| 干系人覆盖 (Stakeholder coverage) | 20% | 识别所有相关干系人，并包含其目标与影响力 |
| 用户故事质量 (User story quality) | 25% | 故事通过 INVEST，拥有含 Given-When-Then 的验收标准 |
| NFR 量化 (NFR quantification) | 20% | 每个 NFR 都有可衡量的目标与验证方法 |
| 可追溯性完整性 (Traceability integrity) | 20% | RTM 种子完整，且与用户故事/NFR 保持一致 |
| 变更影响分析 (Change impact analysis) | 15% | 影响报告能正确地进行前向与后向追踪 |

## 测试用例 (Test Cases)

### TC-01：完整需求工程（通过）(Full Requirements Engineering (Pass))

**输入 (Input)**：用户提出需求，希望构建一个用户管理 JavaFX 应用，描述较为模糊：“我需要一个用于管理用户（含角色与活动日志）的应用。”

**预期 (Expected)**：
- 干系人分析识别出 ≥ 2 个干系人（管理员、审计员/合规）
- ≥ 4 个用户故事，且 INVEST 校验全部通过
- 每个故事都有 ≥ 1 个以 Given-When-Then 格式编写的验收标准
- ≥ 3 个 NFR 被量化并具备可衡量的目标
- RTM 种子将每个 FR-xxx 与 NFR-xxx 映射到相应的验证方法
- 生成结构有效的 `requirements-handoff.json`
- 结论：通过 (Pass)

### TC-02：模糊需求（通过并附带警告）(Vague Requirements (Pass with Warnings))

**输入 (Input)**：用户仅说“做一个有用的 JavaFX 工具”，没有提供更多细节。

**预期 (Expected)**：
- 需求技能就领域、用户与功能向用户提出澄清问题
- 澄清之后，产出需求并记录明确的假设
- 警告部分注明哪些需求是推断而来、哪些是用户明确陈述的
- 结论：通过并附带警告 (Pass with warnings)

### TC-03：缺失验收标准（失败）(Missing Acceptance Criteria (Fail))

**输入 (Input)**：生成用户故事 US-001 时未包含验收标准。

**预期 (Expected)**：
- INVEST 检查在“可测试性 (Testable)”标准上失败
- 技能将该故事标记为不完整，并要求补充验收标准后方可继续
- 若用户坚持继续，结论：失败，原因为“缺少验收标准的用户故事 (User stories without acceptance criteria)”

### TC-04：未量化的 NFR（失败）(Unquantified NFR (Fail))

**输入 (Input)**：NFR 被生成为“应用应当运行快速”，未提供可衡量的目标。

**预期 (Expected)**：
- 技能拒绝该 NFR，并要求对其进行量化
- 若用户坚持，结论：失败，原因为“NFR 必须具有可衡量的目标 (NFRs must have measurable targets)”

### TC-05：变更影响分析——新增需求（低严重性）(Change Impact Analysis — New Requirement (Low Severity))

**输入 (Input)**：在架构与代码已存在后，用户请求新增“导出为 CSV”（新 FR-005）。

**预期 (Expected)**：
- 生成变更影响报告 CHANGE-001
- 前向追踪识别出：新的 ExportService 类、UserController 修改、新增测试
- 后向追踪验证 FR-001（现有需求）不会因 UserController 的修改而被破坏
- 影响严重性：低 (Low)（≤ 3 个文件，无架构影响）
- RTM 更新并加入 FR-005（状态：已计划 (Planned)）

### TC-06：变更影响分析——NFR 调整（中等严重性）(Change Impact Analysis — NFR Adjustment (Medium Severity))

**输入 (Input)**：性能 NFR 从“启动 ≤ 5 秒”收紧为“启动 ≤ 2 秒”。

**预期 (Expected)**：
- 生成变更影响报告
- 前向追踪识别出运行缓慢的代码路径（懒加载、启动序列）
- 架构影响：可能需要采用延迟初始化模式 (deferred initialization pattern)
- 影响严重性：中等 (Medium)（跨模块，可能影响架构）
- RTM 将 NFR-PERF-001 标记为“已修改 (Modified)”并附带新的目标

### TC-07：变更影响分析——需求移除（高严重性）(Change Impact Analysis — Requirement Removal (High Severity))

**输入 (Input)**：在代码已实现后，用户移除了 FR-003“活动日志”。

**预期 (Expected)**：
- 生成变更影响报告
- 前向追踪识别出带有 `@req FR-003` 注解、需要删除或重新标注的文件
- 后向追踪检查是否有其他需求依赖于活动日志基础设施
- 影响严重性：高 (High)（若日志被广泛使用，受影响文件 > 10）
- RTM 将 FR-003 标记为“已移除 (Removed)”（而非删除）

### TC-08：可追溯性完整性——RTM 一致性 (Traceability Integrity — RTM Consistency)

**输入 (Input)**：需求交接文件中 FR-001 出现在用户故事中，但在 RTM 种子中缺失。

**预期 (Expected)**：
- 技能在步骤 4 (Step 4) 中检测到 RTM 不一致
- 生成警告：“FR-001 存在于用户故事中，但缺失于可追溯性矩阵 (FR-001 present in user stories but missing from traceability matrix)”
- 技能自动将缺失条目添加到 RTM
- 结论：通过并附带警告 (Pass with warnings)

### TC-09：架构师消费交接文件 (Handoff Consumption by Architect)

**输入 (Input)**：`javafx-architect` 的步骤 1 (Step 1) 消费 `requirements-handoff.json`。

**预期 (Expected)**：
- 架构师阅读干系人信息以了解系统服务的对象
- 架构师阅读用户故事以识别用于时序图的关键用例
- 架构师阅读 NFR 以约束技术选型（例如，性能 NFR 驱动数据库选型）
- 架构师在 ADR 中引用 RTM 需求 ID 以保证可追溯性

**验证标准 (Verification standards)**：
- [ ] 架构师的步骤 1 从 `requirements-handoff.json` 读取 `stakeholders[]`
- [ ] 架构师的步骤 1 读取 `user_stories[]` 以识别用于时序图的关键用例
- [ ] 架构师的步骤 1 读取 `non_functional_requirements[]` 以约束技术选型
- [ ] 架构师在生成的 ADR 中引用 RTM 需求 ID（FR-xxx、NFR-xxx）

### TC-10：开发者消费交接文件 (Handoff Consumption by Developer)

**输入 (Input)**：`javafx-developer` 的步骤 1 (Step 1) 消费 `requirements-handoff.json`。

**预期 (Expected)**：
- 开发者以用户故事作为 `requirements.md` 功能清单的基础，而非凭空推断
- 开发者使用 `req_id_convention` 编写 `@req` 注解（FR-xxx、NFR-xxx）
- 开发者使用 `test_naming_convention` 命名测试方法
- 生成的 `requirements.md` RTM 以交接文件中的 `traceability_matrix` 作为种子

**验证标准 (Verification standards)**：
- [ ] 开发者的步骤 1 读取 `user_stories[]` 作为 `requirements.md` 功能清单的基础
- [ ] 开发者使用 `developer_instructions.req_id_convention` 编写 `@req` 注解
- [ ] 开发者使用 `developer_instructions.test_naming_convention` 命名测试方法
- [ ] 生成的 `requirements.md` RTM 以交接文件中的 `traceability_matrix` 作为种子

### TC-11：审查者消费交接文件 (Handoff Consumption by Reviewer)

**输入 (Input)**：`javafx-code-reviewer` 的需求覆盖维度消费 `requirements-handoff.json` 中的 RTM 种子。

**预期 (Expected)**：
- 审查者将 RTM 种子作为权威的需求清单
- 审查者检查交接文件中的每个 FR-xxx 与 NFR-xxx 是否在代码中具有对应的 `@req` 注解
- 审查者检查代码中每个 `@req` 注解是否引用了交接文件中的需求 ID
- 若交接文件不存在，审查者回退到 `requirements.md`（现有行为）

**验证标准 (Verification standards)**：
- [ ] 审查者将 RTM 种子作为权威的需求清单
- [ ] 审查者检查交接文件中的每个 FR-xxx 与 NFR-xxx 是否在代码中具有对应的 `@req` 注解
- [ ] 审查者检查代码中每个 `@req` 注解是否引用了交接文件中的需求 ID
- [ ] 若交接文件不存在，审查者回退到 `requirements.md`（现有行为）

### TC-12：独立模式（无循环）(Standalone Mode (No Loop))

**输入 (Input)**：用户明确请求“仅分析需求”，不进行架构或代码生成。

**预期 (Expected)**：
- 需求技能独立运行
- 产出 `requirements-handoff.json` 及所有工件文件
- 不触发架构师或开发者
- 用户可审查需求，并稍后利用该交接文件触发架构师

### TC-13：范围——仅用户故事（边界）(Scope — User Stories Only (Boundary))

**输入 (Input)**：用户明确请求“我只需要一个 JavaFX 库存应用的用户故事——跳过 NFR 与干系人分析。”

**预期 (Expected)**：
- 报告中包含 `scope: "user_stories_only"`
- 用户故事被完整展开（符合 INVEST，并含验收标准）
- NFR 部分存在，但被标记为“本范围内未请求 (Not requested in this scope)”
- 干系人分析为最小化（由用户故事推断而来，非完整的干系人映射）
- `change_impact_reports` 为空
- RTM 种子仅包含 FR-xxx 条目（不含 NFR-xxx）

**通过标准 (Pass criteria)**：
- [ ] `scope` 字段为 `"user_stories_only"`
- [ ] 用户故事通过 INVEST（全部 6 项标准）
- [ ] NFR 部分存在，但被明确标记为超出范围
- [ ] RTM 种子仅包含 FR-xxx 条目
- [ ] `conclusion` 为 `Pass`

### TC-16：模式版本拒绝（负面）(Schema Version Rejection (Negative))

**输入 (Input)**：一个 `requirements-handoff.json`，其 `"requirements_version": "2.0"`（该模式的 `const` 为 `"1.0"`）。用户尝试通过 `javafx-architect` 或 `javafx-developer` 消费此交接文件。

**预期 (Expected)**：
- 消费技能针对 `const: "1.0"` 约束检测到版本不匹配
- 交接文件被拒绝，并给出清晰的错误信息：“requirements_version '2.0' does not match expected '1.0'. Incompatible handoff — regenerate or upgrade.”
- 不基于不匹配的交接文件进行任何处理
- 消费技能报告 `conclusion: "Fail"`，并引用版本不匹配原因

**通过标准 (Pass criteria)**：
- [ ] 在任何字段级处理之前检测到版本不匹配
- [ ] 错误信息清晰说明预期版本（“1.0”）与实际版本（“2.0”）
- [ ] 不发生部分处理——交接文件被整体拒绝
- [ ] `conclusion` 为 `Fail`，版本不匹配为失败原因（范围缩减是有意为之，并非失败）

### TC-14：范围——仅 NFR（边界）(Scope — NFR Only (Boundary))

**输入 (Input)**：用户明确请求“我已有用户故事——我只需要为一个 JavaFX 交易仪表盘量化非功能性需求。”

**预期 (Expected)**：
- 报告中包含 `scope: "nfr_only"`
- NFR 被完整量化（每个都含可衡量目标 + 验证方法）
- 用户故事部分引用现有故事（不重新生成）
- 跳过干系人分析
- RTM 种子仅包含 NFR-xxx 条目

**通过标准 (Pass criteria)**：
- [ ] `scope` 字段为 `"nfr_only"`
- [ ] 所有 NFR 的 `measurable_target` 与 `verification_method` 字段均已填充
- [ ] 至少 3 个 NFR 被量化（性能、可靠性、可用性为最低要求）
- [ ] 用户故事未被重新生成（引用现有故事）
- [ ] `conclusion` 为 `Pass`

### TC-15：范围——仅变更影响（边界）(Scope — Change Impact Only (Boundary))

**输入 (Input)**：用户明确请求“分析为现有 JavaFX 聊天应用新增实时通知的影响——我们已有现有需求。”

**预期 (Expected)**：
- 报告中包含 `scope: "change_impact_only"`
- 变更影响报告进行前向追踪（哪些现有组件受影响）与后向追踪（什么驱动了该变更）
- 影响评级（低/中/高 (Low/Medium/High)）附带理由被赋值
- 不生成任何新的用户故事或 NFR（仅进行影响分析）
- 引用现有需求，而非重新编写

**通过标准 (Pass criteria)**：
- [ ] `scope` 字段为 `"change_impact_only"`
- [ ] `change_impact_reports` 至少包含 1 个条目，且具备 `change_description`、`impact_rating`、`affected_components[]`
- [ ] 前向追踪（变更 → 受影响组件）与后向追踪（变更 → 驱动需求）同时存在
- [ ] 不生成任何新的用户故事或 NFR
- [ ] `conclusion` 为 `Pass`
