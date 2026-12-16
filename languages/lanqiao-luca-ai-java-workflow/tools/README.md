**目的**：导航平级于 Standards 的执行工具与接口，并说明其能力和权限边界。

**适用于**：经 Skill 选择执行实现的责任 Agent 与维护者；不作为 Brain 直接调用入口。

# Tools：执行工具与共享代码

Tools 与 Standards 平级，共同作为 Skill 的基础资源。Standards 定义方法、规则与验收；Tools 提供可调用程序、执行适配器和控制器。Agent 经 Skill 适配工具，Brain 不直接调用 Tools。

| 用途 | 工具入口 | 当前边界 |
| --- | --- | --- |
| 统一案例入口 | [命令控制](workflow_entry.py)、[CLI合同](../docs/cli.md) | 五个白名单案例，固定输入检查点、未知不重放；不执行任意命令或拦截Brain身份 |
| 固定结构基准 | [评估工具](capability_benchmark.py) | 8个作者标注任务、同输入判定、原始计时及脚本还原；不证明工程收益 |
| Maven Surefire 报告汇总 | [报告汇总工具](surefire_tally.py) | 合计已取得的报告，重跑标记单列，结果为 `PARSED_ONLY` |
| Git 改动清单 | [改动清单工具](git_change_inventory.py) | 按明确基线列本地提交、最终变更及工作区分类 |
| Java JAR 静态结构比较 | [JAR 比较工具](java_jar_compare.py) | 核普通 JAR 或 Spring Boot 应用类的静态结构差异 |
| Java 目标 JDK 检查 | [目标版本编译工具](java_release_check.py) | 用 `javac --release` 检查显式、可自包含编译的源码 |
| 本地明确文件取证 | [本地适配器](local_evidence.py) | no-follow、逐文件 SHA、字节预算与集合覆盖；不扫描目录或判读取授权 |
| 反证报告结构检查 | [挑战工具](conclusion_challenge.py) | 核候选、矩阵、反证状态与敏感性覆盖；不验事实、理由或来源独立性，始终不作语义接受 |
| 显式页观察覆盖判定 | [覆盖工具](evidence_coverage.py) | 同查询/快照、游标、正控制、sample/complete及停止；不发起来源请求或证明真实权限 |
| 模块规划结构检查 | [模块计划工具](module_plan.py) | 对独立交入的设计合同核覆盖、写集、一致性边界和无环依赖；不确认设计正确、真实基线或实施授权 |
| 文档声明与档案字节检查 | [文档合同检查](document_contracts.py) | 只检查声明位置、覆盖清单与历史字节，不判定目的语义或授权 |
| Mermaid 结构预检 | [Mermaid 预检工具](mermaid_preflight.py) | 检查指定 Markdown 中常见图块的部分结构，实际渲染另验 |
| 历史公开来源定位 | [历史来源工具](public_history.py) | 仅供旧回执核原公开版本；当前运行仍读取当前定义 |
| 工作区、沙箱、命令型并发与构建 | [执行工具](execution/README.md) | 按平台、工具与隔离模式分别准入，不支持任意工程 |
| Loop 决策与发现账本 | [判定](loop_policy.py)、[发现账本](finding_ledger.py) | 纯判定不自动执行模型或外部操作 |
| 巡检补证与缺陷收口 | [巡检控制](inspection_loop.py)、[缺陷控制](defect_loop.py) | 具体采集与业务行为依赖显式适配器 |
| 目标 Graph 的校验、运行与证据门禁 | [定义](goal_graph.py)、[运行器](goal_graph_run.py)、[证据核验](goal_graph_evidence.py) | 节点类型与 handler 必须满足合同，不执行任意输入代码 |
| 原生派工、研发链与恢复 | [原生适配](native_agents.py)、[执行链](native_flow.py)、[恢复](native_recovery.py) | 需要正常宿主能力和授权，不自动注册全局角色 |

## Maven Surefire 报告汇总

从项目根运行。每个 `--report` 指定一份普通文件中的 Surefire 单 `testsuite` XML 报告，可以重复使用该参数汇总多份报告。

```sh
python3 -B tools/surefire_tally.py --report path/to/TEST-example.xml
```

JSON 汇总给出 `tests`、`executed`、`passed`、`skipped`、`failures` 和 `errors`。带重跑标记的用例数和标记数分别列在 `rerun_marked_cases` 与 `rerun_markers`。逐份报告记录 SHA-256 和计数，省略路径、测试名与 XML 内容。

成功解析时退出 0 并标记 `PARSED_ONLY`，报告中的失败和错误照实计入。无效报告或重复指定同一物理文件时退出 2。核对本轮 Maven 命令、候选身份和使用的报告来源后，再据此判断验收。

## Git 改动清单

从本项目根运行，将 `checkout` 替换为待核查的 Git 工作树根目录。以下示例选择当前提交的第一父提交作为基线。

```sh
checkout=/path/to/checkout
base_sha=$(git -C "$checkout" rev-parse --verify 'HEAD^1')
python3 -B tools/git_change_inventory.py --repo "$checkout" --base "$base_sha"
```

`--repo` 接受相对或绝对路径。`--base` 接受仓库对象格式对应的完整 SHA-1 或 SHA-256，所指提交须是当前 `HEAD` 的祖先，也可以等于 `HEAD`。

| JSON 字段 | 含义 |
| --- | --- |
| `base`、`head` | 实际读取的基线和当前提交 |
| `commits` | 基线之后的提交，拓扑上从旧到新排列 |
| `committed_paths` | 基线与 `HEAD` 的最终树差异路径 |
| `staged`、`unstaged`、`untracked`、`conflicts` | 已暂存、未暂存、未跟踪与冲突的路径。一个路径可以同时出现在已暂存和未暂存两类 |

重命名按旧路径和新路径分别显示。输出限于路径和提交身份，省略文件改动内容、忽略文件及子模块工作区内的改动。

工具适用于可信工作树和 Git 配置。它设置 `GIT_OPTIONAL_LOCKS=0`、禁用引用替换，并复核读取前后的 `HEAD`。各分类是分次读取，应保持工作区静止以取得可比结果。本地读取无需访问远端。浅克隆、grafts、会重定向 Git 读取位置的环境变量或读取失败均退出 2。

## Java JAR 静态结构比较

从本项目根运行以下命令。`--package` 可选，指定后比较该包和子包。省略时比较支持范围内的所有类。

```sh
python3 -B tools/java_jar_compare.py --before-jar before.jar --after-jar after.jar --package example.catalog
```

| JSON 字段 | 含义 |
| --- | --- |
| `before_sha256`、`after_sha256` | 两个完整 JAR 的 SHA-256，摘要相同也可以比较 |
| `before_class_count`、`after_class_count`、`package` | 本次范围内的类数和包过滤条件 |
| `added_classes`、`removed_classes` | 新增、移除类的全限定名 |
| `changed_classes` | 共有类的类型标志、父类、接口、字段和方法变化 |

字段和方法按名称及 JVM descriptor 匹配，descriptor 变化表现为移除旧成员和新增成员。泛型 `Signature` 属性和 JVM 标志分别报告。

使用 Python 标准库直接读取 ZIP 和 class，文件在内存中解析，无须解包或启动 Java。普通 JAR 的应用类从根目录读取，Spring Boot JAR 的应用类从 `BOOT-INF/classes/` 读取，跳过嵌套库。包过滤前检查所选应用类目录。其相对路径 `META-INF/versions/` 下若有按 Java 版本放置的类，则退出 2。

若指定的包在两侧均无匹配、输入无效或解析失败，则退出 2。比较完成退出 0，是否有差异以 JSON 内容为准。方法实现和运行行为由实际测试验证。

## Java 目标 JDK 检查

需要可信的 JDK 9+，并确认其 `javac` 支持要检查的目标版本。用绝对路径指定编译器，每个 `--source` 指定一个获准读取的普通 Java 源文件。可重复传入 `--source`，将所列文件一起编译。

将以下示例保存为 `Example.java`。

```java
import java.util.List;
import java.util.stream.Stream;

final class Example {
    static List<Integer> values() {
        return Stream.of(1).toList();
    }
}
```

从本项目根运行以下命令，替换编译器和源码路径。使用同时支持这两个目标的编译器时，示例的 Java 11 检查为 `REJECTED`，Java 17 检查为 `COMPILED`。

```sh
javac=/absolute/path/to/javac
source=path/to/Example.java
python3 -B tools/java_release_check.py --javac "$javac" --release 11 --source "$source"
python3 -B tools/java_release_check.py --javac "$javac" --release 17 --source "$source"
```

工具在临时目录使用 `javac --release` 编译，传入 `-proc:none` 及空的 classpath 和 sourcepath，并清除环境中的 Java 与 javac 选项。源码需只依赖目标版本的 JDK 和此次列出的其他源码。生成的类留在临时目录，项目构建、第三方依赖和实际运行另行验证。

| 退出码 | 含义 |
| --- | --- |
| 0 | JSON 状态为 `COMPILED`，编译通过 |
| 1 | JSON 状态为 `REJECTED`，编译器拒绝 |
| 2 | 输入或执行错误 |

标准错误流中的原生编译器诊断可能包含源码片段，适合在本机查看。公开分享前核对诊断内容。

## Mermaid 结构预检

从本项目根指定一份 UTF-8 Markdown 文件。工具只读取该文件，不调用渲染器或网络。

```sh
python3 -B tools/mermaid_preflight.py README.md
python3 -B tools/mermaid_preflight.py README.md --strict
```

支持常见顶层反引号与波浪线 Mermaid 围栏，跳过普通代码块和 HTML 注释。`flowchart` 与 `graph` 检查引号、管道标签和括号配对。`sequenceDiagram` 检查常见命名块与 `end` 配对。空图块、未闭合的围栏或注释、其他图类型以及未发现图都会产生警告。

JSON 包含整体 `status`、原文 SHA-256 `sha256`、图块 `diagrams` 和发现 `findings`。图块与发现携带原 Markdown 行号。

| 退出码 | 含义 |
| --- | --- |
| 0 | `PASS`，检查范围内未发现问题 |
| 1 | `FAIL`，存在错误。开启 `--strict` 时，仅有警告也使整体失败 |
| 2 | `WARNING`，有警告且没有错误。输入错误同样退出 2，并在标准错误流报告 |

该命令覆盖静态结构的一个子集。需要确认发布页面的语法支持和显示效果时，用目标平台的渲染结果验收。

[执行计划与工具适配 Skill](../skills/task-execution/SKILL.md)供责任 Agent 选择现有接口。工具内部组合其他工具是实现依赖，不新增框架层级；scripts 中的命令行入口是 Tools 的启动适配，也不另成一层。文档调用规则由助手/使用者遵循，现有 CLI 不验证调用者是不是 Brain 或 Agent。

返回：[项目入口](../README.md)。
