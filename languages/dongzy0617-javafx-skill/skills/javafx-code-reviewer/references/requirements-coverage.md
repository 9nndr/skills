# 需求覆盖率规则（Requirements Coverage Rules）

> 本文档定义**需求覆盖率**维度的检查项、通过/失败标准与严重度基线。
> 需求覆盖率用于验证 `requirements.md` 规格中的每条需求都有对应的代码实现与测试覆盖，且每个代码文件都能追溯到某个需求——形成完整的双向可追溯链。

## 核心原则

需求覆盖率回答两个问题：
1. **正向可追溯**：每条需求是否都在代码中实现并被测试覆盖？
2. **反向可追溯**：每个代码文件是否都追溯到合法的需求（无孤儿代码）？

即使项目能编译并通过运行时验证，只要存在未记录的功能或未测试的需求，就不算准备好交付。

## 前置条件

本维度要求存在以下产物：
- `requirements.md` —— 由 `javafx-developer` 第 1 步生成的需求规格，包含需求追溯矩阵（RTM）（第 7 节）
- 在其 Javadoc 头中含 `@req` 注解的 Java 源文件
- 含 `@req` 注解并遵循 `test{Behavior}_{REQ_ID}()` 命名约定的测试文件

**需求交接（增强模式）**：若存在 `requirements/requirements-handoff.json`（由 `javafx-requirements` 生成），审查者使用交接文件的 `traceability_matrix[]` 作为**权威需求清单**，而非仅依赖 `requirements.md`。这提供：
- 一个预验证的 RTM 种子，其需求 ID（FR-xxx、NFR-xxx）在多次修改间保持稳定
- 面向影响分析的利益相关者到需求的可追溯性
- 变更影响报告（`change_impact_reports[]`），用于识别最近新增/修改/移除的需求——审查者可聚焦验证这些变更的需求

**跳过条件**：若项目中不存在 `requirements.md`，本维度将跳过并附注："需求覆盖率已跳过——未找到 requirements.md。请考虑使用 javafx-developer 第 1 步生成。"

## 检查项

### 检查项 1：需求实现覆盖率（Requirement Implementation Coverage）

**聚焦**：`requirements.md` 中的每条功能需求（FR-xxx）是否至少有一个带匹配 `@req` 注解的实现文件。

**通过标准**：
- 第 3.1 节（功能列表）中的每个 FR-xxx ID 至少有一个标注 `@req FR-xxx` 的 Java 源文件
- 第 4 节（非功能需求）中每个可代码强制实施的 NFR-xxx ID 至少有一个标注 `@req NFR-xxx` 的实现文件或配置
- 第 7.1 节的 RTM 表列出所有需求 ID 及其实现文件路径

**失败标准**（任一即失败）：
- 功能列表中的任何 FR-xxx 在任何源文件中都没有对应的 `@req` 注解
- RTM 表中任何需求 ID 的实现文件路径为空
- RTM 表缺少功能列表中已存在的需求 ID

**严重度基线**：重要

---

### 检查项 2：需求测试覆盖率（Requirement Test Coverage）

**聚焦**：每条功能需求（FR-xxx）是否至少有一个验证它的测试用例。

**通过标准**：
- 每个 FR-xxx 至少有一个标注 `@req FR-xxx` 或名称带 `_{REQ_ID}` 后缀的测试方法（如 `testUserCreation_FR_001()`）
- 第 7.1 节的 RTM 表列出所有功能需求的测试用例引用
- 测试覆盖率百分比（已测试需求 / 总需求）>= 80%

**失败标准**（任一即失败）：
- 任何 FR-xxx 没有对应的测试方法
- 测试覆盖率百分比 < 80%

**严重度基线**：重要
- 降级条件：项目为原型/MVP 且明确延后测试 → 次要
- 升级条件：生产应用在功能需求上测试覆盖率为 0% → 严重

---

### 检查项 3：孤儿代码检测（Orphan Code Detection）

**聚焦**：每个 Java 源文件是否具有可追溯到已定义需求的合法 `@req` 注解。

**通过标准**：
- `src/main/java/` 下所有 Java 源文件的类 Javadoc 头中都有 `@req` 注解
- 所有 `@req` 注解值引用的需求 ID 在 `requirements.md` 中存在
- 标注 `@req INFRA` 的文件是合法的基础设施/工具文件（如 `App.java`、数据库配置、工具类）

**失败标准**（任一即失败）：
- `src/main/java/` 下任何 Java 源文件完全缺少 `@req` 注解
- 任何 `@req` 注解引用了 `requirements.md` 中不存在的需求 ID
- 任何标注 `@req INFRA` 的文件包含应追溯到功能需求的业务逻辑

**严重度基线**：重要
- 降级条件：文件为生成/配置文件（如 `module-info.java`）→ 次要
- 升级条件：存在多个含重要业务逻辑的未跟踪文件 → 严重

---

### 检查项 4：RTM 一致性（RTM Consistency）

**聚焦**：`requirements.md` 第 7 节的需求追溯矩阵是否与实际代码注解一致。

**通过标准**：
- 源代码中发现的每个 `@req` 注解都列在 RTM 表中
- RTM 表中的每个条目都有一个在项目中存在的合法文件路径
- 覆盖率汇总数字（第 7.2 节）与实际计数一致
- 若有任何文件缺少 `@req` 注解，则填充未追踪代码列表（第 7.3 节）

**失败标准**（任一即失败）：
- RTM 表引用了不存在的文件路径
- 覆盖率汇总数字与实际计数不一致（因舍入误差差超过 1）
- 代码中的 `@req` 注解引用了 RTM 中未列出的需求 ID

**严重度基线**：次要
- 升级条件：代码有 `@req` 注解但 RTM 完全为空 → 重要

---

### 检查项 5：测试方法命名约定（Test Method Naming Convention）

**聚焦**：测试方法是否遵循 `test{Behavior}_{REQ_ID}()` 命名约定。

**通过标准**：
- 所有验证特定需求的测试方法都包含 `_{REQ_ID}` 后缀
- 方法名中的 `{REQ_ID}` 与方法 Javadoc 中的 `@req` 注解一致
- 验证多个需求的测试方法在名称中使用主需求 ID

**失败标准**（任一即失败）：
- 测试方法有 `@req` 注解但方法名不含 `_{REQ_ID}` 后缀
- 测试方法名中的 `{REQ_ID}` 与其 `@req` 注解不匹配

**严重度基线**：次要

---

### 检查项 6：非功能需求验证（Non-Functional Requirement Verification）

**聚焦**：非功能需求（性能、安全、兼容性）是否有对应的实现证据。

**通过标准**：
- NFR-PERF-xxx 需求有对应的代码级证据（如缓存、懒加载、后台线程）
- NFR-SEC-xxx 需求有对应的安全实现（如输入校验、预处理语句）
- NFR-COMPAT-xxx 需求有对应的配置（如 `--enable-native-access`、平台特定打包配置）

**失败标准**（任一即失败）：
- 任何 NFR-PERF-xxx 需求在代码中没有实现证据
- 任何 NFR-SEC-xxx 需求没有安全实现

**严重度基线**：重要
- 降级条件：NFR 记录为"未来工作"且获得利益相关者批准 → 次要

## 注解格式参考

### `@req` 注解

`@req` 标记是放置于类级或方法级 Javadoc 注释中的自定义 Javadoc 标记：

**类级**（将文件链接到其实现的需求）：
```java
/**
 * User management controller handling CRUD operations.
 *
 * @req FR-001, FR-002
 * @author javafx-developer
 */
public class UserController { ... }
```

**方法级**（将测试方法链接到其验证的需求）：
```java
/**
 * Verifies that a new user can be created with valid input.
 *
 * @req FR-001
 */
@Test
void testUserCreation_FR_001() { ... }
```

**基础设施注解**（用于不关联特定需求的文件）：
```java
/**
 * Application entry point.
 *
 * @req INFRA
 */
public class App extends Application { ... }
```

### 需求 ID 命名约定

| 前缀 | 类型 | 来源 |
|------|------|------|
| `FR-xxx` | 功能需求 | `requirements.md` 第 3.1 节 |
| `NFR-PERF-xxx` | 性能需求 | `requirements.md` 第 4.1 节 |
| `NFR-SEC-xxx` | 安全需求 | `requirements.md` 第 4.2 节 |
| `NFR-COMPAT-xxx` | 兼容性需求 | `requirements.md` 第 4.3 节 |
| `NFR-UI-xxx` | UI/UX 需求 | `requirements.md` 第 5 节 |
| `INFRA` | 基础设施（无特定需求） | 不适用——工具/配置文件 |

## 覆盖率计算

### 实现覆盖率
```
Implementation Coverage % = (Requirements with @req in code / Total requirements) × 100
```

### 测试覆盖率
```
Test Coverage % = (Requirements with test @req / Total functional requirements) × 100
```

### 整体 RTM 覆盖率
```
Overall Coverage % = (Requirements with both implementation AND test / Total requirements) × 100
```

## 典型失败示例

**未实现的需求**：
```
requirements.md lists FR-003 "Export data to CSV" but no source file has @req FR-003
→ Major: Requirement FR-003 has no implementation
```

**孤儿代码**：
```
src/main/java/com/example/util/CsvExporter.java has no @req annotation
→ Major: File CsvExporter.java has no @req annotation — orphan code detected
```

**缺失测试覆盖**：
```
FR-001 is implemented (UserController has @req FR-001) but no test method has @req FR-001
→ Major: Requirement FR-001 has no test coverage
```

**RTM 不一致**：
```
RTM lists FR-001 → UserController.java, but UserController.java has @req FR-002
→ Minor: RTM entry for FR-001 does not match actual @req annotation in UserController.java
```
