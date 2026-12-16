# Output Format Convention — Authoritative Definition

> **单一真相源**：本文件是 JavaFX 技能集"双格式输出约定"的跨技能共享权威定义。
> 所有产出报告的技能均引用本文件，禁止在各技能内部重新定义。

---

## 1. Dual Output Format 规则

每个产出报告的技能默认**同时输出两种格式**：

1. **Markdown 报告**（人类可读）——供开发者审阅与文档归档。
2. **JSON 报告**（机器可消费）——供 `javafx-developer` 的 Fix Consumption、CI/CD quality gate、IDE 插件集成等程序化消费场景。

两种格式包含**相同的信息**，JSON 额外提供独立的 `fix_handoffs` 数组以便直接程序化消费。任一格式缺失即视为输出不完整。

---

## 2. `output_format` 字段

`.loop-config.json` 位于项目根目录。若文件不存在或未指定 `output_format`，默认值为 `"both"`。

| 取值 | 行为 |
|------|------|
| `"both"`（默认） | 同时输出 Markdown + JSON |
| `"json"` | 仅输出 JSON 报告 |
| `"markdown"` | 仅输出 Markdown 报告 |

**判定逻辑**：启动时检查 `.loop-config.json` → 读取 `output_format` → 按取值决定输出格式 → 按 §4 命名约定写出文件。

---

## 3. JSON 报告共享字段

各技能 JSON 报告共享以下结构化字段（具体子字段因技能而异，详见各技能 `report-templates/report-schema.json`）：

| 字段 | 说明 |
|------|------|
| `summary.conclusion` | 结论：`Pass`、`Conditional Pass` 或 `Fail`——CI/CD 可用 `jq .summary.conclusion <report>.json` 做 quality gate 决策 |
| `fix_handoffs[]` | 独立数组，按 `fix_priority` 排序，每条含 7 字段（见 `fix-handoff-format.md`）+ `corrected_example`、`issue_id`、`severity` |
| `loop_state` | 当前 loop 状态快照，用于外部集成层/后续技能同步 |

**规则**：消费方（developer Fix Consumption、CI/CD gate、IDE 插件）解析机器可读输出时，以该技能的 `report-templates/report-schema.json` 为契约依据，而非依赖 Markdown 文本解析。

---

## 4. 文件命名约定

报告文件统一采用 `{report-topic}-report.{md|json}` 命名：

| 技能 | Markdown 文件 | JSON 文件 |
|------|---------------|-----------|
| `javafx-code-reviewer` | `review-report.md` | `review-report.json` |
| `javafx-architect` | `architecture-report.md` | `architecture-report.json` |
| `javafx-designer` | `design-report.md` | `design-report.json` |
| `javafx-requirements` | `requirements-report.md` | `requirements-report.json` |
| `javafx-refactorer` | `refactor-report.md` | `refactor-report.json` |
| `ruoyi-javafx-ui-aligner` | `alignment-report.md` | `alignment-report.json` |

**规则**：同一技能的 Markdown 与 JSON 使用相同主名（`{report-topic}-report`），仅扩展名不同。主名取自报告主题（如 reviewer → `review`）。

---

## 5. 引用关系

| 技能 | 引用位置 | 用途 |
|------|----------|------|
| `README.md` | `.loop-config.json` Configuration Schema | 定义 `output_format` 字段语义 |
| 所有产出报告的技能（code-reviewer / architect / designer / requirements / refactorer / ruoyi-aligner） | Dual Output Format 章节 | 决定输出格式 |
