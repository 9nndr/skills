# 变更影响分析参考（Change Impact Analysis Reference）

> 分析需求变更对架构、代码与测试影响的技术，在整个项目生命周期中维护追溯链（traceability chain）的完整性。

## 何时需要进行变更影响分析

在初始需求已确立、且架构/代码可能已存在之后，当某项需求被新增、修改或移除时，即触发变更影响分析：

- **新增需求（New requirement）**：某干系人（stakeholder）请求了一项不在原始范围中的功能
- **修改需求（Modified requirement）**：某项现有需求的描述、目标或优先级发生变化
- **移除需求（Removed requirement）**：某项需求被缩减范围或取消
- **非功能需求调整（NFR adjustment）**：性能、安全或兼容性目标发生变动（例如，启动时间从 5 秒收紧到 3 秒）

## 变更影响分析工作流

### 步骤 1：记录变更

以结构化格式捕获变更请求：

```markdown
## Change Request: CHANGE-001

**Requested by**: Business Sponsor (SH-002)
**Date**: 2026-07-01
**Change type**: New requirement
**Description**: Add "Export users to CSV" functionality
**Rationale**: Compliance team needs CSV exports for audit reporting
**Priority**: Must (compliance deadline 2026-07-15)
```

### 步骤 2：前向追溯（需求 → 代码 → 测试）

沿追溯链（traceability chain）向前推进，识别所有受影响的制品：

```
FR-005 (new) ──→ No existing code (new feature)
                ──→ New ExportService class needed
                ──→ UserController needs export button (FR-001 exists, add FR-005 annotation)
                ──→ New test: ExportServiceTest#testCsvFormat_FR_005()
```

**前向追溯技术**：针对每个新增/修改的需求 ID，搜索：
1. `requirements-handoff.json` → 哪些用户故事（user story）和验收标准（acceptance criteria）受影响
2. `architecture-handoff.json` → 哪些模块、类、UML 图受影响
3. `requirements.md` 需求追溯矩阵（RTM）→ 哪些源文件带有受影响需求的 `@req` 注解
4. 测试文件 → 哪些测试方法引用了受影响的需求 ID

### 步骤 3：后向追溯（变更的代码 → 受影响的需求）

当提出代码变更时，向后追溯以确保没有破坏其他需求：

```
UserController.java modified ──→ @req FR-001, FR-005
                               ──→ FR-001 (Create user) still satisfied? Verify AC-001.1, AC-001.2
                               ──→ FR-005 (Export) is the new requirement
```

**后向追溯技术**：针对每个正在被修改的文件：
1. 读取文件中所有的 `@req` 注解
2. 针对每个 `@req` ID，检查该修改是否影响其验收标准
3. 如果某项现有需求的验收标准受影响，在 RTM 中将其标记为 `Modified`
4. 验证修改后的需求在变更后仍能通过其验收标准

### 步骤 4：评估影响严重程度

根据影响范围（blast radius）对变更严重程度进行分类：

| 严重程度 | 判定标准 | 示例 |
|----------|----------|---------|
| **低（Low）** | 孤立变更，≤ 3 个文件，无架构影响，无受影响 ADR | 为单个控制器新增一条校验规则 |
| **中（Medium）** | 跨模块变更，4-10 个文件，可能影响架构，无失效 ADR | 新增一项跨越控制器 + 服务 + 仓储的功能 |
| **高（High）** | 架构影响，> 10 个文件，ADR 可能失效，核心数据模型变更 | 将数据库从 SQLite 改为 PostgreSQL，影响所有数据访问 |

### 步骤 5：生成影响报告

使用 SKILL.md 中的模板，将影响分析写入 `requirements/change-impact/CHANGE-{id}.md`。报告必须包含：

1. **变更描述**：变更内容及原因
2. **受影响的需求**：哪些 FR/NFR ID 被新增、修改或移除
3. **架构影响**：受影响的模块、类、UML 图、ADR
4. **代码影响**：需要创建、修改或删除的文件及其 `@req` 注解
5. **测试影响**：需要新增、修改或删除的测试方法
6. **影响严重程度**：低 / 中 / 高，并附理由
7. **RTM 更新**：新增的需求 ID，被标记为 `Modified` 的现有 ID

### 步骤 6：更新追溯矩阵

完成变更影响分析之后：
1. 以状态 `Planned` 将新增需求 ID 加入 RTM
2. 以状态 `Modified` 标记被修改的需求（在变更历史中保留原始描述）
3. 以状态 `Removed` 标记被移除的需求（绝不要删除该行——保留历史）
4. 更新 `requirements-handoff.json` 中的 `change_impact_reports` 数组

## 按变更类型进行影响分析

### 新增需求（叠加式变更）

前向追溯：识别新功能接入的位置
- 哪个模块将承载新代码？
- 哪些现有文件需要新增 `@req` 注解？
- 需要哪些新的测试文件？

后向追溯：影响很小——新需求不会破坏现有需求
- 验证新功能不与现有需求冲突
- 检查新功能是否带来非功能需求（NFR）压力（例如，新的重计算影响性能类 NFR）

### 修改需求（变更式变更）

前向追溯：识别所有实现旧需求的代码
- 找到所有针对该被修改需求带有 `@req FR-xxx` 的文件
- 评估现有代码是满足修改后的验收标准，还是需要变更

后向追溯：至关重要——修改可能破坏其他需求
- 检查修改是否影响共享代码路径
- 验证依赖的需求仍有有效的实现

### 移除需求（削减式变更）

前向追溯：识别实现被移除需求的代码
- 找到所有针对该被移除需求带有 `@req FR-xxx` 的文件
- 确定代码是否可以安全删除，或是否同时服务于其他需求

后向追溯：至关重要——移除可能产生孤儿代码
- 检查是否有 `@req INFRA` 文件实际在支撑被移除的需求
- 验证没有其他需求依赖被移除功能的副作用

### 非功能需求调整（质量类变更）

前向追溯：识别受新质量目标影响的代码
- 更严格的性能 NFR → 识别现在违反目标的慢速代码路径
- 更严格的安全 NFR → 识别现在无法通过新安全标准的代码

后向追溯：检查达成新 NFR 所需的变更是否会影响功能需求
- 例如，增加加密可能拖慢数据访问，从而影响性能类 NFR
- 记录 NFR 冲突并通过 ADR 解决

## 维护追溯链的完整性

追溯链只有在保持准确时才有价值。以下规则确保其完整性：

1. **绝不要删除需求 ID**：被移除的需求标记为 `Removed`，而非删除——必须保留历史
2. **绝不要复用需求 ID**：一旦某个 ID 被分配，就永远不会被重新分配给不同的需求
3. **每次变更都更新 RTM**：任何需求变更都会在同一个变更影响报告中触发 RTM 更新
4. **`@req` 注解必须与 RTM 一致**：如果代码带有 `@req FR-005`，RTM 必须列出 FR-005——`javafx-code-reviewer` 强制此规则
5. **变更历史只追加**：`requirements.md` 的变更历史部分随时间增长——旧条目从不被编辑，只允许追加

## 与评审器的集成

`javafx-code-reviewer` 的需求覆盖（Requirements Coverage）维度用于验证追溯链完整性。当已执行变更影响分析时：
- 评审器检查变更影响报告中的所有新增需求 ID 在代码中是否有对应的 `@req` 注解
- 评审器检查被修改需求的新验收标准是否被测试覆盖
- 评审器检查被移除需求的代码是否已删除或重新注解到其他需求
- RTM 一致性（检查项 4）验证 RTM 与实际代码注解是否匹配
