**目的**：在同一虚构数据集核对两种日期谓词的结果语义，以及增加普通索引前后的 SQLite 查询计划。

**适用于**：查询审查者和使用者用 Python 标准库复跑 SQLite 内存实验。实验数据、索引和计划均为案例范围。

# SQLite 查询计划对照

按[查询审查 Skill](../../../skills/sql-review/SKILL.md)中的[查询访问模式方法](../../../standards/sql-query-patterns.md)，先核查询结果，再看实际访问路径。从项目根运行以下命令。

```sh
python3 -B workflows/examples/sql-execution-plan/run.py
```

脚本只使用固定的 `:memory:` SQLite 数据库，无外部 SQL 或数据库输入。虚构 `event` 表有 3,000 行，30 天每天 100 行。`created_at` 为非空文本，格式固定为 `YYYY-MM-DDTHH:MM:SSZ`，使用 UTC 和秒精度。

目标日为 2025-01-09。两次对照都执行 `date(created_at) = ?` 和 `created_at >= ? AND created_at < ?`。半开区间从当天 UTC 零点开始，到次日 UTC 零点之前。第一次没有 `created_at` 索引，第二次在同一数据库仅增加该列的普通索引 `event_created_idx`。

| 对照条件 | 日期函数 | 半开区间 |
| --- | --- | --- |
| 无索引 | `SCAN` | `SCAN` |
| 增加 `event_created_idx` | `SCAN` | `SEARCH`，命中 `event_created_idx` |

在 SQLite 3.51.0 的实际运行中，脚本逐个核对四次查询都返回同一组 100 个 ID（801 到 900）。标准输出的 JSON 提供 SQLite 版本、原始查询计划、`SCAN` 或 `SEARCH` 分类和结果数。同一查询的计划来自 `EXPLAIN QUERY PLAN`。

脚本只断言这一夹具的计划特征。文本格式、时区、精度、数据库版本或索引类型变化时，需要重新核对结果和计划。本例没有测量性能，也没有运行其他数据库。

返回：[执行文件目录](../README.md)。
