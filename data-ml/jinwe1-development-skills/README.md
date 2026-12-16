# 开发 Skills 集合

一个可持续扩展的 Codex 开发技能仓库。每个 skill 都是独立目录，包含可调用的 `SKILL.md` 和按需读取的参考资料。

## Skills

| Skill | 用途 | 目录 |
|---|---|---|
| `data-engineering-workflow` | 数据采集、字段映射、转换、治理、质量校验、调度与迁移 | [`data-engineering-workflow/`](data-engineering-workflow/) |
| `database-ddl-generator` | 基于数据字典生成多数据库 DDL，并处理跨数据库 DDL 兼容修正 | [`database-ddl-generator/`](database-ddl-generator/) |

## 使用方式

将所需 skill 的整个目录复制到 Codex 的个人 skills 目录，然后在对话中调用。例如：

```text
使用 $data-engineering-workflow，帮我设计从源数据库到数据仓库的增量数据管道。
```

```text
使用 $database-ddl-generator，根据数据字典生成达梦数据库建表 SQL；表名字段名大写，先建表后注释。
```

## 目录约定

```text
development-skills/
├─ data-engineering-workflow/
│  ├─ SKILL.md
│  ├─ agents/
│  └─ references/
├─ database-ddl-generator/
│  ├─ SKILL.md
│  └─ references/
├─ README.md
└─ LICENSE
```

新增 skill 时，在根目录创建同名目录，并在上方 Skills 表新增一行即可。除非某个 skill 需要单独发布或提供大量独立示例，否则不额外创建子目录 README；具体执行规则应放在该 skill 的 `SKILL.md` 与 `references/` 中。

---

# Development Skills Collection

An extensible repository of Codex skills for development workflows. Each skill is self-contained in its own directory, with a callable `SKILL.md` and on-demand reference material.

## Skills

| Skill | Purpose | Directory |
|---|---|---|
| `data-engineering-workflow` | Data ingestion, field mapping, transformation, governance, quality checks, orchestration, and migration | [`data-engineering-workflow/`](data-engineering-workflow/) |
| `database-ddl-generator` | Multi-database DDL generation from data dictionaries and cross-database DDL compatibility fixes | [`database-ddl-generator/`](database-ddl-generator/) |

## Usage

Copy the complete directory of the desired skill into your personal Codex skills directory, then invoke it in a conversation. For example:

```text
Use $data-engineering-workflow to design an incremental pipeline from a source database to a data warehouse.
```

```text
Use $database-ddl-generator to generate Dameng DDL from a data dictionary. Use uppercase table and column names, and create tables before comments.
```

## Conventions

Add each new skill as a peer directory and add one row to the Skills table above. Do not add a separate README inside every skill unless that skill will be published independently or needs extensive standalone examples; keep operational guidance in `SKILL.md` and `references/`.
