# 架构决策记录（ADR）管理参考文档

本参考文档支持架构师的第 4 步（ADR 管理）。它定义了架构决策记录（ADR）模板（Michael Nygard 格式）、状态生命周期、编号与命名规范、取代流程、索引文件格式以及 JavaFX 相关示例。系统设计期间所做的每一个重要架构或技术决策都必须以 ADR 的形式记录在 `architecture/adr/` 目录下。

---

## 1. ADR 模板（Michael Nygard 格式）

每份 ADR 记录一个决策。请使用以下模板——每个章节都是必填项。

```markdown
# ADR-{NNN}: {人类可读的标题}

## Status
{Proposed | Accepted | Deprecated | Superseded by ADR-XXX} ({YYYY-MM-DD})

## Context
{为什么需要这个决策？驱动力、约束条件、问题。}

## Decision
{我们正在做出的具体选择。}

## Consequences
**Positive:**
- ...

**Negative:**
- ...

## Alternatives Considered
1. **{备选方案 A}**: {为何被否决}
2. **{备选方案 B}**: {为何被否决}
```

### 1.1 各章节填写指南

| 章节 | 应这样写 | 不要这样写 |
|---------|-----------|--------------------|
| **标题（Title）** | 一个能命名决策的简短名词短语（`Use MVVM Architecture Pattern`） | 一个疑问句（`Which pattern?`）或一个含糊的主题（`Architecture`） |
| **状态（Status）** | 一个状态词加上日期；被取代时写 `Superseded by ADR-XXX` | 自由文本状态、编辑历史或评审人姓名 |
| **背景（Context）** | 问题驱动因素、约束条件，以及为何现在就需要做决策 | 决策本身，或与该选择无关的泛泛背景倾倒 |
| **决策（Decision）** | 用一两句话说明具体、可执行的选择 | 含糊的意图（"we will consider..."）、选项，或理由（这些属于 Context） |
| **影响（Consequences）** | 正反两方面的影响：工作量、风险、哪些变得更简单或更困难 | 只有正面影响，或没有任何权衡的营销式优点 |
| **备选方案（Alternatives Considered）** | 至少两个真实备选方案，每个都写明被否决的原因 | "我们没有其他选择"，或为失败而预先设定的稻草人方案 |

### 1.2 完整示例：ADR-001

> 文件：`architecture/adr/ADR-001-use-mvvm-architecture.md`

```markdown
# ADR-001: Use MVVM Architecture Pattern

## Status
Accepted (2026-06-30)

## Context
The application is a 12-screen business-form JavaFX desktop app with heavy
two-way data binding (form fields, master-detail tables, live totals).
Controllers in a classic MVC setup would accumulate UI state and validation,
making screens hard to unit-test and prone to thread-safety bugs when
background Tasks update the UI. The team has prior MVVM experience and
needs ViewModels that run without the JavaFX runtime for fast JUnit tests.

## Decision
We will use the MVVM (Model-View-ViewModel) pattern with a thin Service
Layer. Controllers stay minimal (bind FXML nodes to ViewModel properties,
forward user events); ViewModels expose `StringProperty`/`BooleanProperty`/
`ObservableList` and hold all UI state and validation; Services hold
business rules. Controllers are built by the DI container via
`FXMLLoader.setControllerFactory`.

## Consequences
**Positive:**
- ViewModels are pure Java and unit-testable without a JavaFX runtime.
- Bidirectional binding removes manual `setText`/`getText` plumbing.
- UI and business logic can be developed and reviewed in parallel.

**Negative:**
- More classes per screen (Controller + ViewModel + FXML).
- Binding chains can leak listeners; ViewModels need explicit cleanup.
- Steeper learning curve for developers new to Properties binding.

## Alternatives Considered
1. **MVC**: Simpler for small apps, but UI state and validation pool in
   controllers across 12 screens, hurting testability and reuse.
2. **MVP**: Highly testable, but the explicit view-control contract is
   verbose for data-binding-heavy forms and fights JavaFX Properties.
3. **Event-Bus only**: Decouples producers/consumers, but data-flow tracing
   for form validation becomes opaque and hard to debug.
```

---

## 2. ADR 状态值

| 状态 | 含义 | 何时设置 |
|--------|---------|----------------|
| **Proposed** | 决策正在被考虑，尚未最终确定。 | 草稿已分发评审；尚无代码遵循它。 |
| **Accepted** | 决策已最终确定并生效。 | 评审完成；代码与设计必须遵循它。 |
| **Deprecated** | 决策已不再相关，但并未被直接取代。 | 该功能/背景消失（例如某个模块被裁掉）。 |
| **Superseded** | 该决策已被更新的一版 ADR 取代。 | 新 ADR 明确推翻此决策。 |

### 2.1 状态迁移图

```
            review complete
   Proposed ─────────────────► Accepted
       │                           │
       │ abandoned                  │ overturned by
       ▼                           ▼ new ADR
   Deprecated ◄───────────── Superseded (by ADR-XXX)
```

有效迁移：`Proposed → Accepted`、`Proposed → Deprecated`、`Accepted → Superseded`、`Accepted → Deprecated`。状态永远不会回退（一份已 Accepted 的 ADR 不会被"取消接受"——它会被取代）。`Superseded` 和 `Deprecated` 是终态。

---

## 3. ADR 编号与命名

- **顺序编号**：ADR-001、ADR-002、ADR-003…… 编号按创建顺序分配，**绝不复用**，即使某份 ADR 被废弃或取代。已删除草稿留下的空号保持不变。
- **文件命名规范**：`ADR-{NNN}-{kebab-case-title}.md` —— 零填充的三位数字、连字符、小写 kebab-case 标题、`.md` 扩展名。
- **标题格式**：文件内为 `ADR-{NNN}: {Human Readable Title}`（标题大小写、可读、不使用 kebab）。

| 要素 | 格式 | 示例 |
|----------|--------|---------|
| 编号 | `ADR-{NNN}` | `ADR-001` |
| 文件名 | `ADR-{NNN}-{kebab-case-title}.md` | `ADR-001-use-mvvm-architecture.md` |
| 文件内标题 | `ADR-{NNN}: {Title}` | `ADR-001: Use MVVM Architecture Pattern` |

---

## 4. ADR 版本管理与取代

当某决策被推翻时，**不要**编辑旧 ADR 的内容。而是：

1. 用下一个空闲编号创建新 ADR。
2. 在新 ADR 的 **Context** 章节中，写明 `Supersedes ADR-YYY`，并解释旧决策为何不再成立。
3. 将旧 ADR 的 **Status** 行改为 `Superseded by ADR-XXX`（这是对已接受 ADR 允许的*唯一*编辑）。
4. 将新 ADR 添加到索引 README，并更新其中旧 ADR 的状态。

> **不可变性规则**：切勿修改已接受 ADR 的内容（Context/Decision/Consequences/Alternatives）——只能改其状态。历史记录必须保持完整，以便评审者能看到当时决定了什么以及为什么。

### 4.1 取代示例：ADR-002 被 ADR-005 取代

旧 ADR —— 文件 `architecture/adr/ADR-002-use-sqlite-database.md`：

```markdown
# ADR-002: Use SQLite Database

## Status
Superseded by ADR-005 (2026-07-20)

## Context
The app is single-user, local-first, with < 1 GB of data; SQLite gives
zero-config single-file storage ideal for desktop deployment.

## Decision
We will use SQLite as the embedded local database accessed over JDBC.

## Consequences
**Positive:** zero install, single file, fast startup.
**Negative:** single-writer concurrency, no multi-user access.

## Alternatives Considered
1. **H2 embedded**: in-process SQL, but less production tooling.
2. **PostgreSQL**: overkill for a single-user local app.
```

新 ADR —— 文件 `architecture/adr/ADR-005-use-postgresql-database.md`：

```markdown
# ADR-005: Use PostgreSQL Database

## Status
Accepted (2026-07-20)

## Context
Supersedes ADR-002. Requirements changed: the app now supports multi-user
shared access and cloud sync across workstations. SQLite's single-writer
model blocks concurrent edits, so ADR-002's local-only assumption no
longer holds. We need a client/server database with row-level locking.

## Decision
We will use PostgreSQL (client/server) accessed over JDBC.

## Consequences
**Positive:** multi-user concurrency, mature sync target, backups.
**Negative:** requires a server/URL, network dependency, heavier ops.

## Alternatives Considered
1. **Keep SQLite + sync layer** (ADR-002): conflict resolution is complex.
2. **H2 server mode**: lighter, but lacks production-grade concurrency tooling.
```

---

## 5. ADR 索引文件（README.md）

将 `architecture/adr/README.md` 维护为所有 ADR 的单一索引。列出每一份 ADR——包括已废弃和已取代的——按编号升序排列。每当新增 ADR 或某状态发生变化时，都要更新索引。

```markdown
# Architecture Decision Records

| Number | Title | Status | Date | File |
|--------|-------|--------|------|------|
| ADR-001 | Use MVVM Architecture Pattern | Accepted | 2026-06-30 | ADR-001-use-mvvm-architecture.md |
| ADR-002 | Use SQLite Database | Superseded by ADR-005 | 2026-06-30 | ADR-002-use-sqlite-database.md |
| ADR-003 | Manual Dependency Injection | Accepted | 2026-07-02 | ADR-003-manual-dependency-injection.md |
| ADR-004 | Use JavaFX 21 LTS | Accepted | 2026-07-05 | ADR-004-use-javafx-21-lts.md |
| ADR-005 | Use PostgreSQL Database | Accepted | 2026-07-20 | ADR-005-use-postgresql-database.md |
```

---

## 6. JavaFX 专属 ADR 示例

以下是为常见 JavaFX 决策准备的简要种子——每一项都需按照第 1 节的模板扩展成一份完整 ADR。

### 6.1 ADR：选择 JavaFX 版本（21 LTS vs 25 LTS）

**Context**：应用目标运行于 JDK 21，并且必须发布在长期支持（LTS）运行时上，以最大限度减少终端用户的升级折腾。JavaFX 21 LTS 成熟且被 jpackage 广泛打包；JavaFX 25 LTS 增加了更新的控件和虚拟化文本改进，但较新，在打包工具链中经过的考验较少。我们必须选择一个能在稳定性与功能需求之间取得平衡的基线。

### 6.2 ADR：选择数据库（SQLite vs PostgreSQL）

**Context**：应用当前是一款本地优先的桌面工具，但路线图中 12 个月内会增加多设备同步。SQLite 提供零配置的单文件存储，非常适合桌面应用；而 PostgreSQL 提供客户端/服务器并发以及清晰的同步目标。该决策取决于是要优化当前单用户的简单性，还是着眼于未来多用户的覆盖面。

### 6.3 ADR：选择依赖注入（手工 vs Guice）

**Context**：应用目前有约 15 个服务与控制器靠手工装配，这种方式透明，但随着功能增长开始显得重复。手工构造器注入让启动保持即时、类路径保持精简；而 Guice 提供声明式绑定和 `setControllerFactory` 集成，代价是引入一个依赖以及反射所需的 `opens`。我们必须在控制器数量进一步增长、重新装配变得痛苦之前做出决定。

---

## 7. ADR 质量检查清单

在将 ADR 标记为 `Accepted` 之前，确认每一项：

- [ ] Context 说明了这个决策**为什么**必要（而不仅仅是它**是什么**）。
- [ ] Decision 具体且可执行（读者无需猜测即可实现）。
- [ ] Consequences 同时包含**正反**两方面影响。
- [ ] 至少考虑了 **2 个备选方案**，每个都有具体的否决理由。
- [ ] Status 是以下之一：`Proposed`、`Accepted`、`Deprecated`、`Superseded`。
- [ ] 文件遵循命名规范 `ADR-{NNN}-{kebab-case-title}.md`。
- [ ] 编号是连续的，且不复用先前（已删除/已取代）ADR 的编号。
- [ ] 该 ADR 在索引 `architecture/adr/README.md` 中被引用。
- [ ] 若正在取代，旧 ADR 状态为 `Superseded by ADR-XXX`，新 ADR 的 Context 中注明 `Supersedes ADR-YYY`。
- [ ] 先前已接受 ADR 的内容未被编辑——只更改了其状态行。
