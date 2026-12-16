# 需求工程报告 — {{PROJECT_NAME}}

> 由 `javafx-requirements` 技能自动生成。本报告总结了为 JavaFX 项目产出的需求工程工件。

## 报告头（Report Header）

- **项目名称**：{{PROJECT_NAME}}
- **需求版本**：1.0
- **生成时间**：{{TIMESTAMP}}
- **范围**：{{SCOPE}}（全面 | 仅用户故事 | 仅非功能性需求 | 仅变更影响）
- **结论**：{{CONCLUSION}}（通过 | 有条件通过 | 不通过）

## 1. 干系人摘要（Stakeholder Summary）

| ID | 角色 | 优先级 | 影响力 | 目标数 |
|----|------|----------|-----------|-------------|
| {{SH_ID}} | {{SH_ROLE}} | {{SH_PRIORITY}} | {{SH_INFLUENCE}} | {{SH_GOALS_COUNT}} |

**关键干系人**：{{KEY_STAKEHOLDERS}}

## 2. 用户故事摘要（User Story Summary）

| 指标 | 值 |
|--------|-------|
| Epic 总数 | {{EPIC_COUNT}} |
| 用户故事总数 | {{US_COUNT}} |
| 验收标准总数 | {{AC_COUNT}} |
| Must 优先级 | {{MUST_COUNT}} |
| Should 优先级 | {{SHOULD_COUNT}} |
| Could 优先级 | {{COULD_COUNT}} |

### Epic 分解（Epic Breakdown）

| Epic | 故事数 | Must | Should | Could |
|------|---------|------|--------|-------|
| {{EPIC_NAME}} | {{STORY_COUNT}} | {{MUST}} | {{SHOULD}} | {{COULD}} |

## 3. 非功能性需求摘要（Non-Functional Requirements Summary）

| 类别 | 数量 | Must | Should | Could |
|----------|-------|--------|-------|
| 性能（NFR-PERF） | {{PERF_COUNT}} | {{PERF_MUST}} | {{PERF_SHOULD}} | {{PERF_COULD}} |
| 安全（NFR-SEC） | {{SEC_COUNT}} | {{SEC_MUST}} | {{SEC_SHOULD}} | {{SEC_COULD}} |
| 兼容性（NFR-COMPAT） | {{COMPAT_COUNT}} | {{COMPAT_MUST}} | {{COMPAT_SHOULD}} | {{COMPAT_COULD}} |
| 可用性（NFR-UI） | {{UI_COUNT}} | {{UI_MUST}} | {{UI_SHOULD}} | {{UI_COULD}} |
| 可靠性（NFR-REL） | {{REL_COUNT}} | {{REL_MUST}} | {{REL_SHOULD}} | {{REL_COULD}} |
| 可维护性（NFR-MAINT） | {{MAINT_COUNT}} | {{MAINT_MUST}} | {{MAINT_SHOULD}} | {{MAINT_COULD}} |

## 4. 可追溯性基线（Traceability Baseline）

| 需求类型 | 总数 | 已规划 | 已验证 |
|-----------------|-------|---------|----------|
| 功能性（FR） | {{FR_TOTAL}} | {{FR_PLANNED}} | {{FR_VERIFIED}} |
| 非功能性（NFR） | {{NFR_TOTAL}} | {{NFR_PLANNED}} | {{NFR_VERIFIED}} |
| **合计** | **{{TOTAL}}** | **{{PLANNED}}** | **{{VERIFIED}}** |

## 5. 变更影响报告（Change Impact Reports）

{{#if CHANGE_IMPACT_REPORTS}}
| 变更 ID | 说明 | 严重程度 | 日期 |
|-----------|-------------|----------|------|
| {{CHANGE_ID}} | {{CHANGE_DESC}} | {{SEVERITY}} | {{DATE}} |
{{else}}
无变更影响报告——这是初始需求基线。
{{/if}}

## 6. 交接工件（Handoff Artifacts）

| 工件 | 路径 |
|----------|------|
| 需求交接（JSON） | `requirements/requirements-handoff.json` |
| 干系人分析 | `requirements/stakeholders.md` |
| 用户故事 | `requirements/user-stories.md` |
| 非功能性需求 | `requirements/nfr.md` |
| 变更影响报告 | `requirements/change-impact/` |

## 7. 结论（Conclusion）

{{CONCLUSION_SUMMARY}}

### 警告（Warnings）

{{#if WARNINGS}}
- {{WARNING}}
{{else}}
无警告。
{{/if}}

### 下一阶段建议（Recommendations for Next Phase）

- {{RECOMMENDATION_ARCHITECT}}：将 `requirements-handoff.json` 传递给 `javafx-architect` 进行系统设计
- {{RECOMMENDATION_DEVELOPER}}：开发者将在步骤 1 消费交接以生成 `requirements.md`
- {{RECOMMENDATION_REVIEWER}}：评审者将使用 RTM 种子进行需求覆盖维度检查
