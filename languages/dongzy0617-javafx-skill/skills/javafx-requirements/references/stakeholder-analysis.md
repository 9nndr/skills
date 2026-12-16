# 干系人分析参考（Stakeholder Analysis Reference）

> 在 JavaFX 桌面应用项目中识别干系人（stakeholder）、分析其目标并映射其影响力的技术。

## 为什么干系人分析很重要

需求并非凭空产生——它们源自对应用结果有切身利益（stake）的人。跳过干系人分析会导致：
- **需求缺失（Missing requirements）**：干系人未被咨询 → 其需求从未被捕获
- **优先级冲突（Conflicting priorities）**：目标不同的干系人 → 冲突在后期才暴露
- **不切实际的非功能需求（Unrealistic NFRs）**：业务赞助方在不理解技术权衡的情况下设定性能目标
- **采用阻力（Adoption resistance）**：终端用户被排除在需求之外 → 应用不符合其工作流

## 干系人识别

### 谁算干系人？

干系人是任何受 JavaFX 应用影响，或能够影响该应用的人。对于桌面应用，常见的干系人类别：

| 类别 | 示例 | 典型目标 |
|----------|----------|---------------|
| 终端用户 | 操作员、数据录入员、分析员 | 高效的工作流、易用性、可靠性 |
| 业务赞助方 | 产品负责人、部门主管、CEO | 投资回报率（ROI）、上市时间、合规性 |
| 开发者 | 内部团队、外包承包商 | 可维护性、清晰的需求、可测试性 |
| 运维/IT | 系统管理员、DevOps | 易于部署、监控、低维护成本 |
| 合规/安全 | 数据保护官、审计员 | 数据安全、审计跟踪、法规合规 |
| 集成方 | 构建应用所消费 API 的团队 | 稳定的接口、清晰的契约 |

### 识别技术："谁在乎？"扫描法

通过以下问题来浮现干系人：

1. **谁每天使用该应用？** → 终端用户
2. **谁为之付费或赞助？** → 业务赞助方
3. **谁构建并维护它？** → 开发者、运维人员
4. **谁与它集成？** → 外部系统所有者
5. **谁审计或监管它？** → 合规、安全
6. **谁在其失败时会受影响？** → 下游用户、业务流程

## 目标分析

### 结构化干系人目标

针对每个干系人，以结构化格式记录目标：

```markdown
### SH-001: System Administrator

**Role**: Manages user accounts and monitors system activity
**Influence**: High — can approve or veto features
**Priority**: High — primary end user

**Goals**:
1. Create and manage user accounts efficiently
2. Monitor system activity and detect anomalies
3. Generate compliance reports on demand

**Pain Points**:
- Current process requires manual CSV import for bulk user creation
- No visibility into user login activity
- Report generation takes too long

**Success Criteria**:
- Bulk user creation via CSV import completes in < 5 seconds for 100 users
- Activity dashboard shows real-time login/logout events
- Compliance reports generate in < 10 seconds
```

### 目标到需求的映射

每个干系人目标应至少映射到一个用户故事（user story）或非功能需求（NFR）。该映射是需求追溯矩阵（Requirement Traceability Matrix）的基础：

| 干系人目标 | 映射到 | 类型 |
|-----------------|---------|------|
| "高效创建用户账户" | FR-001（创建用户）、FR-002（批量导入） | 功能 |
| "批量导入在 5 秒内完成" | NFR-PERF-002 | 非功能 |
| "检测登录活动中的异常" | FR-005（活动监控） | 功能 |

## 影响力映射

### 权力-利益网格

将干系人绘制到 2x2 网格上，以确定参与优先级：

```
High Power ┌────────────────────┬────────────────────────┐
           │  Keep Satisfied    │  Manage Closely        │
           │  (e.g., Auditor)   │  (e.g., Sponsor,       │
           │                    │   Lead User)           │
           ├────────────────────┼────────────────────────┤
           │  Monitor           │  Keep Informed         │
           │  (e.g., Integrator)│  (e.g., End User,      │
           │                    │   Developer)           │
Low Power  └────────────────────┴────────────────────────┘
           Low Interest              High Interest
```

- **紧密管理（Manage Closely）**：高权力 + 高利益——这些干系人的目标驱动核心需求。让他们参与每一次需求评审
- **令其满意（Keep Satisfied）**：高权力 + 低利益——满足其需求（例如合规），但不要用细节淹没他们
- **保持知情（Keep Informed）**：低权力 + 高利益——终端用户和开发者。让他们保持更新，其反馈可改进需求
- **监控（Monitor）**：低权力 + 低利益——监控变化，进行最少的主动参与

### 从影响力进行优先级排序

干系人影响力直接影响需求优先级：
- "紧密管理"干系人的需求 → 必须（MoSCoW）
- "令其满意"干系人的需求 → 应当（MoSCoW）
- "保持知情"干系人的需求 → 可以（MoSCoW）
- "监控"干系人的需求 → 不（本轮迭代）

## 常见陷阱

1. **单一干系人假设**：假设赞助方是唯一干系人 → 遗漏终端用户需求
2. **目标含糊**："应用应该对用户友好"不是目标——应探究具体的、可衡量的成果
3. **不区分优先级**：将所有干系人视为同等优先级 → 范围蔓延且缺乏清晰的 MVP
4. **静态分析**：干系人影响力随时间变化——当项目环境变化时重新审视分析
