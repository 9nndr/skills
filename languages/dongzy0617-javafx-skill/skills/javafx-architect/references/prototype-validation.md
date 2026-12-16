# 原型验证参考文档

本参考文档支持架构师的第 5 步（原型验证）。它定义了技术原型的目的、原型代码的结构规则、验证维度、结果记录格式、性能基准测试方法，以及原型结果与 `architecture-handoff.json` 之间的交接关系。所有原型代码都生成在 `architecture/prototype/` 目录下，且是一次性代码——绝不会进入生产代码库。原型验证在 `javafx-developer` 于第 4 步投入完整实现之前，为架构降低风险。

---

## 1. 原型验证的目的

技术原型在风险最高的假设被写入生产代码之前，对它们进行验证。原型是一个小型、聚焦的概念验证，它回答一个单一问题：*这种技术选择或设计模式在我们的约束下是否真的可行？*

原型验证服务于两个目标：

- **验证关键技术风险**：确认一个陌生的库集成、一条性能关键路径，或一个复杂的集成点，是否如系统设计（第 2 步）中假设的那样工作。示例：首次使用基于 Properties 的绑定、在 `TableView` 中实时渲染 10K+ 行、针对外部服务做自定义认证。
- **验证架构可行性**：确认所选的架构模式、模块分解和技术栈能否支撑关键用例。一个失败的原型可能触发一次 ADR 取代（见 `adr-management.md` 第 4 节），或在 `system-design.md` 中触发技术选型变更。

> **何时做原型**：只为最顶部的 1–3 个风险做原型——即不确定性 × 影响最高的那些选择。不要为已充分理解的决策做原型。如果某个风险属于低不确定性，记录该假设并继续前进。

### 1.1 风险识别（第 5.1 步）

值得做原型的风险领域通常属于以下几类：

| 风险类别 | 示例 | 原型关注点 |
|---------------|---------|-----------------|
| 陌生的库 | ReactFX 事件流、Ikonli 字体加载 | API 可用性 + 基本行为 |
| 性能关键路径 | 带 10K+ 行的 `TableView`、实时图表更新 | 负载下的帧率 / 延迟 |
| 复杂集成 | OAuth 流程、外部 REST API、WebView 嵌入 | 端到端快乐路径 |
| 跨平台问题 | macOS 上 jpackage 公证、Windows 上的文件锁 | 平台专属行为 |
| 并发模型 | 后台 `Task` + UI 线程调度 | 线程安全 + 无监听器泄漏 |

---

## 2. 原型代码结构

原型代码是**独立且隔离的**——它位于自己的目录中，绝不会被重构进生产代码。开发者基于架构规范生成全新的生产代码，而不是复制原型。

### 2.1 目录布局

```
architecture/prototype/
├── README.md                          # What is validated and how to run it
├── tableview-10k-perf/                # One subdirectory per risk
│   ├── TableViewPerfPrototype.java    # Minimal main() class
│   ├── README.md                      # Risk, hypothesis, how to run, results
│   └── pom.xml or build.gradle        # Standalone build (optional, for isolated runs)
└── oauth-flow/
    ├── OAuthFlowPrototype.java
    └── README.md
```

### 2.2 结构规则

| 规则 | 理由 |
|------|-----------|
| **每个风险一个子目录** | 让每个概念验证保持自包含、可独立运行。 |
| **最小范围** —— 单个类或小包 | 一个原型只验证一个概念；它不是用来构建产品的。最多保持在一个 `main()` 方法加少量辅助类。 |
| **包含每个原型的 `README.md`** | 说明在验证什么、假设是什么、如何运行，以及已记录的结果。 |
| **独立构建（可选）** | 如果原型需要主项目中没有的依赖，加入一个最小的 `pom.xml`/`build.gradle`，使其能隔离运行。 |
| **非生产代码** | 原型**不会**经过评审/验证循环（见 `javafx-code-reviewer` 的运行时验证）。它们不会被打包，不被 `testing` 测试，也不被 Javadoc 生成所记录。 |
| **不与应用产生包耦合** | 使用 `prototype.` 包前缀（例如 `prototype.tableviewperf`），以便显而易见这是一次性代码且易于删除。 |

### 2.3 每个原型的 README 模板

```markdown
# Prototype: [Risk Name]

## Hypothesis
[The assumption being tested — e.g., "Virtualized TableView renders 10K rows at 60fps on a 2020 laptop."]

## Risk Addressed
[Link to the system-design risk / ADR it validates.]

## How to Run
[Exact commands — e.g., `mvn compile exec:java -Dexec.mainClass=prototype.tableviewperf.TableViewPerfPrototype`]

## Results
- result: passed | failed | blocked
- [Performance metric or observed behavior]
- [Issues found, if any]
```

---

## 3. 验证维度

每个原型都必须在四个维度上进行评估。只有当所有适用的维度都成功时，原型才会被标记为 `passed`；单个 `failed` 维度就会使整个风险被标记为 `failed`。

### 3.1 可编译性

原型必须能针对所选 JDK 和 JavaFX 版本干净地编译（见 `system-design.md` 技术栈）。这是最低门槛——如果不能编译，说明 API 或库版本假设是错的。

- **通过标准**：`javac` / `mvn compile` / `gradle compileJava` 以 0 退出码结束，且无错误。
- **失败信号**：缺少类/方法（库版本错误）、模块访问错误（需要 `--add-opens`）、JavaFX 版本不兼容。
- **失败时**：重新审视 `system-design.md` 中的技术选型；考虑一次 ADR 取代。

### 3.2 基本功能

原型必须执行它被构建来测试的核心快乐路径行为。这是冒烟测试，而非穷尽式测试——深层测试由 `testing` 负责。

- **通过标准**：原型端到端运行并表现出预期行为（例如 `TableView` 显示行、OAuth 流程返回令牌）。
- **失败信号**：运行时异常、静默无操作、输出不正确、快乐路径上未处理的错误分支。
- **失败时**：判断失败是在原型（bug）还是在方案（架构风险）。如果是后者，记为 `failed` 并上报。

### 3.3 性能基准

对于性能关键风险，原型必须满足非功能需求阈值（来自 `requirements-handoff.json` 的 `non_functional_requirements[]`，或推断得出）。见第 5 节的基准测试方法。

- **通过标准**：测量到的指标满足 NFR 阈值（例如 ≥ 60 fps、≤ 200 ms 延迟）。
- **失败信号**：掉帧、UI 卡顿、延迟超出预算、表明泄漏的内存增长。
- **失败时**：性能风险得到确认——要么调整架构（例如增加分页、改用虚拟化控件），要么通过干系人讨论放宽 NFR。

### 3.4 API 可用性

对于陌生库风险，确认架构所依赖的特定 API 确实存在于所选库版本中，并且行为符合文档所述。

- **通过标准**：架构计划使用的每个 API 调用（例如 `TableView.setCellFactory`、`Bindings.createObjectBinding`、Ikonli `FontIcon` 字面量）都能解析并返回预期结果。
- **失败信号**：`NoSuchMethodError`、已废弃/已移除的 API、无法渲染的字面量代码、存在但行为与文档不同的方法。
- **失败时**：更新技术选型或寻找替代 API 路径；把变通方案记录进 ADR。

### 3.5 维度适用矩阵

并非每个维度都适用于每个风险。使用该矩阵来决定评估哪些维度：

| 风险类别 | 可编译性 | 基本功能 | 性能 | API 可用性 |
|---------------|:-----------:|:-------------------:|:-----------:|:----------------:|
| 陌生的库 | ✓ | ✓ | — | ✓ |
| 性能关键路径 | ✓ | ✓ | ✓ | — |
| 复杂集成 | ✓ | ✓ | （若对延迟敏感） | ✓ |
| 跨平台问题 | ✓ | ✓ | — | — |
| 并发模型 | ✓ | ✓ | （若对吞吐敏感） | — |

---

## 4. 结果记录格式

每个风险的结果被记录为 `prototype_results[]` 数组中的一个对象（见第 6 节）。恰好使用三个字段，`result` 值被限制为下列三种状态。

### 4.1 结果对象结构

```json
{
  "risk": "TableView performance with 10K rows",
  "result": "passed",
  "detail": "Virtualized rendering handles 10K rows at 60fps; no frame drops; peak heap 120MB"
}
```

| 字段 | 类型 | 允许值 | 说明 |
|-------|------|----------------|-------------|
| `risk` | string | 自由文本 | 所验证技术风险的简短名称。应与第 5.1 步识别出的风险相匹配，并被原型的 `README.md` 引用。 |
| `result` | string | `passed` \| `failed` \| `blocked` | 原型验证的结果。 |
| `detail` | string | 自由文本 | 所观察到内容的简洁总结——包含关键指标（fps、延迟）、失败时的根因，或为何被阻塞。 |

### 4.2 结果状态语义

| 状态 | 含义 | 架构师动作 |
|-------|---------|------------------|
| `passed` | 原型成功编译、运行，并满足每个适用的验证维度。 | 在 `detail` 中记录支撑性指标。架构继续推进；该风险被消除。 |
| `failed` | 原型能编译/运行，但**没有**满足某一验证维度（功能错误、性能低于阈值、API 不可用）。 | 在 `detail` 中记录根因。如果失败使架构失效，则触发 ADR 取代或在 `system-design.md` 中变更技术选型。交接的 `conclusion` 应反映为"Pass with warnings"或"Fail"。 |
| `blocked` | 由于外部阻塞因素（环境不可用、凭据缺失、第三方服务宕机）而无法执行原型。 | 在 `detail` 中记录阻塞因素。风险保持未关闭；在报告的"警告与风险"小节中标记，并分配给开发者/测试者在稍后验证。 |

### 4.3 完整示例

```json
"prototype_results": [
  {
    "risk": "TableView performance with 10K rows",
    "result": "passed",
    "detail": "Virtualized rendering handles 10K rows at 60fps; no frame drops; peak heap 120MB"
  },
  {
    "risk": "OAuth2 PKCE flow against external IdP",
    "result": "failed",
    "detail": "IdP rejects localhost redirect URI; requires custom URI scheme. Switched to embedded browser callback — see ADR-006."
  },
  {
    "risk": "jpackage macOS notarization pipeline",
    "result": "blocked",
    "detail": "Apple Developer credentials unavailable in CI; manual notarization tested locally only. Re-validate in the deployment phase."
  }
]
```

---

## 5. 性能基准测试方法

对于性能维度（第 3.3 节），选择一种与风险严重度成比例的基准测试方法。目标是得到一个站得住脚的数值，而不是一套完整的基准套件。

### 5.1 方法选择

| 方法 | 何时使用 | 工作量 | 精度 |
|--------|-------------|--------|-----------|
| **简单计时** | 默认——大多数 JavaFX UI 性能风险 | 低 | ±10–20 ms，对 fps/延迟冒烟检查足够 |
| **JMH 微基准** | 热路径算法风险，其中微秒级差异很重要（排序、哈希、解析） | 高 | ±µs，统计上严谨 |

除非风险是纯计算热路径且不涉及 UI，否则优先采用简单计时方法。JMH 会增加构建复杂度，而这对原型验证来说很少是合理的。

### 5.2 简单计时方法

将待测操作包裹在 `System.nanoTime()` 的差值中，并重复足够多次迭代以抑制 JIT 预热和 GC 噪声。

```java
public class TableViewPerfPrototype {
    public static void main(String[] args) {
        // 1. Warmup — let JIT compile before measuring
        for (int i = 0; i < 5; i++) {
            runScenario();
        }

        // 2. Measure
        int iterations = 20;
        long[] times = new long[iterations];
        for (int i = 0; i < iterations; i++) {
            long start = System.nanoTime();
            runScenario();
            times[i] = System.nanoTime() - start;
        }

        // 3. Report — median + p95 to ignore outliers (GC pauses)
        java.util.Arrays.sort(times);
        long medianMs = times[iterations / 2] / 1_000_000;
        long p95Ms = times[(int) (iterations * 0.95)] / 1_000_000;
        System.out.printf("median=%dms p95=%dms (n=%d)%n", medianMs, p95Ms, iterations);
    }

    private static void runScenario() {
        // Populate a TableView with 10K rows and force a layout pass
        // ...
    }
}
```

**可信简单计时结果的规则**：

- 测量前至少运行 5 次预热迭代，让 JIT 完成编译。
- 至少测量 20 次迭代，并报告**中位数（median）**和 **p95**，而非平均值（GC 暂停会扭曲平均值）。
- 对于 UI 帧率风险，使用带 `AnimationTimer` 的 `Platform.runLater` 循环，并统计固定时间窗（例如 5 秒）内渲染的帧数——`fps = frames / seconds`。
- 始终在原型 `README.md` 中记录硬件（CPU、内存、OS），以便数值可复现。

### 5.3 JMH 方法（可选）

只在纯计算热路径上使用 JMH。将 `jmh-core` 和 `jmh-generator-annprocess` 依赖添加到原型的独立构建中，然后注解一个基准方法：

```java
@State(Scope.Thread)
@BenchmarkMode(Mode.AverageTime)
@OutputTimeUnit(TimeUnit.MICROSECONDS)
@Warmup(iterations = 5, time = 1)
@Measurement(iterations = 10, time = 1)
@Fork(2)
public class SortBenchmark {
    private List<Integer> data;

    @Setup
    public void setup() {
        data = IntStream.range(0, 10_000).boxed().collect(Collectors.toList());
        java.util.Collections.shuffle(data);
    }

    @Benchmark
    public List<Integer> sortedCopy() {
        return data.stream().sorted().collect(Collectors.toList());
    }
}
```

用 `mvn package && java -jar target/benchmarks.jar` 运行，并把 JMH 得分行复制到结果 `detail` 中。

### 5.4 记录性能结果

始终把**测量到的数值和阈值**放在 `detail` 字段中，以便评审者一眼看到余量：

> `"detail": "median=42ms p95=58ms vs 200ms NFR budget — passed with 4x margin (2020 MacBook Pro, M1, 16GB)"`

---

## 6. 与架构交接的关系

原型结果是第 5 步（验证）与第 6 步（生成交接）之间的桥梁。它们被写入 `architecture/architecture-handoff.json` 的 `prototype_results[]` 数组，`javafx-developer` 在第 4 步消费它。

### 6.1 交接字段

| 交接字段 | 类型 | 说明 |
|---------------|------|-------------|
| `prototype_results[]` | array | 每个已验证风险一条记录，使用第 4.1 节的结构。仅当第 5 步被执行时填充；没有风险需要做原型时省略（空数组）。 |

### 6.2 端到端流程

```
Step 5 (Prototype Validation)
  │
  │  For each risk:
  │    1. Generate prototype under architecture/prototype/{risk-slug}/
  │    2. Evaluate applicable dimensions (§ 3)
  │    3. Record { risk, result, detail } (§ 4)
  │
  ▼
Step 6 (Generate Architecture Handoff)
  │
  │  4. Collect all { risk, result, detail } objects
  │  5. Write them to architecture-handoff.json → prototype_results[]
  │  6. Mirror summary in architect-report.md § 8 (Prototype Validation table)
  │
  ▼
javafx-developer (Step 4)
  │
  │  7. Reads prototype_results[] to learn which risks are retired (passed),
  │     which changed the architecture (failed), and which remain open (blocked).
  │  8. Open (blocked) risks are forwarded to testing for runtime validation.
```

### 6.3 与其他交接小节的交互

- **`adr_files[]`**：一个 `failed` 原型常常会产生一份新 ADR（取代或变通方案）。在结果 `detail` 中链接该 ADR。
- **`conclusion`**：如果有任何原型 `failed` 且架构无法调整，将 `conclusion` 设为 `"Fail"` 或 `"Pass with warnings"`。如果有任何原型 `blocked`，倾向于 `"Pass with warnings"`，并把未关闭的风险列在报告的"警告与风险"小节。
- **`developer_instructions.key_constraints[]`**：来自原型的经验（例如"TableView 必须保持虚拟化；不要用负值调用 `setFixedCellSize`"）应作为开发者约束添加，以便生产代码不会回退已验证的行为。

---

## 7. 原型验证检查清单

在将 `prototype_results[]` 写入交接文件之前，确认每一项：

- [ ] 只为最顶部的 1–3 个风险做了原型——没有过度工程化。
- [ ] 每个原型都位于 `architecture/prototype/` 下的独立子目录，并带有 `README.md`。
- [ ] 每个原型都是独立的——不依赖（尚不存在的）生产代码库。
- [ ] 已针对所选 JDK + JavaFX 版本验证编译。
- [ ] 已通过运行原型确认基本功能（快乐路径）。
- [ ] 对于性能风险：记录了带硬件的测量指标（median + p95，或 fps）。
- [ ] 对于陌生库风险：每个计划中的 API 调用都被确认存在且行为符合预期。
- [ ] 每个风险都有 `prototype_results[]` 记录，包含 `risk`、`result`（`passed`/`failed`/`blocked` 之一）和 `detail`。
- [ ] `failed` 结果已触发 ADR 或技术选型变更，并在 `detail` 中被引用。
- [ ] `blocked` 结果已在报告的"警告与风险"小节标记，供下游验证。
- [ ] 原型代码**不会**被重构进生产——`javafx-developer` 根据架构规范生成全新代码。
