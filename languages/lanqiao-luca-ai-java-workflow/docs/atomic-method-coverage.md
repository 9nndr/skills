**目的**：说明本轮公开原子盘点的覆盖、补齐、缺口与排除范围，使后续补充有明确依据。

**适用于**：维护本 Java/Spring 框架方法目录的使用者；本表是限定范围的作者盘点，不是全量迁移或独立运行验收。

# 原子方法覆盖盘点

## 盘点范围与判断

初次盘点于 2026-11-04 检查本地方法入口的 74 份顶层 Markdown 目的及目录元信息，并定向展开文档目的、原子属性、加载、执行接续、上下文拆解、文档保留与诊断反证正文。2026-11-10 按同一层级刷新为 76 份，新增两份执行端协作入口。本轮定向展开 SQL 审计、八类查询风险及其 Skill，其余候选按已读目的/标题记录读取深度。数量是入口文件数，含导航、模板与专项材料。

没有遍历所有子目录、企业适配、历史证据、工具实现和业务资料。下表按任务方法归组，不把文件同名当完整覆盖；未展开的候选仅作后续定位，不能声明正文已审。私人路径、公司专项坐标、生产规则、运行样本及本机固定授权不进入公开内容。

## 本次补齐与消费

| 方法 | 当前公开来源 | 实际消费入口与状态 |
| --- | --- | --- |
| 每份文档的目的及适用对象 | [PUR01/PUR02](../standards/document-purpose.md) | [文档维护 Skill](../skills/document-maintenance/SKILL.md)创建/更新消费，[审验 Skill](../skills/document-review/SKILL.md)核当前差异 |
| 原子性质、范围、维护身份 | [属性合同](../standards/atom-properties.md) | 文档维护 Skill 在新建/修改原子时消费；当前原子均有属性，分类语义由作者负责 |
| 按需加载、导航与单源 | [加载合同](../standards/progressive-loading.md) | 文档维护 Skill 按任务采用，不全量扫描知识库 |
| 执行计划、唯一状态与接续 | [执行记录](../standards/execution-records.md) | 文档维护及[执行 Skill](../skills/task-execution/SKILL.md)采用；旧运行不倒填新格式 |
| 上下文负担与单元拆解 | [上下文合同](../standards/context-budget.md) | 方案/执行文件维护按需消费，不自动另开 Agent 或聊天 |
| 文档留存、原件与回收边界 | [保留合同](../standards/document-retention.md) | 文档维护 Skill 消费；没有新增自动删除器或对象存储系统 |

这些正文为面向本公开框架独立编写的适配，不复制私人实现或默认继承其平台授权。本表“补齐”指方法定义和消费接线；不表示原私人工具、原生挂载或所有执行效果已迁入。

## 已有覆盖与剩余缺口

| 方法族 | 公开对应与当前结论 | 仍未完整纳入的部分 |
| --- | --- | --- |
| 分层组装 | [分层合同](../standards/layering.md)已有责任、单源与资源区分 | 私人来源中的全部治理与登记协议未逐项迁入；当前用户确认的 Brain 可选择 Graph/Loop/Workflow/Agent、Tools 与 Standards 平级模型优先 |
| 需求准入与验收 | [需求方法](../standards/requirements.md)覆盖基本澄清和[多选一决策卡](../skills/requirement-clarification/decision-card.md) | [技术方案编制/专业复核](../workflows/technical-design.md)已形成独立公开能力线，其他产品输出模式仍待适配 |
| 最小实现、旧行为与共享规则 | [实现基线](../standards/implementation-baseline.md)、[行为保留](../standards/behavior-preservation.md)、[共享规则](../standards/shared-rules.md)已有覆盖 | [设计到模块](../workflows/design-to-modules.md)现覆盖有效项主责、单仓写集、共享写者、不可拆边界与依赖；结构工具不支持多写者串行补丁协议，新[Spring归档案例](../examples/design-to-spring/README.md)已实际贯通并经分离审查/独立重跑；任意真实工程合流与完整历史治理仍未迁入 |
| 代码审查与定向复核 | [审查合同](../standards/code-review.md)已有冻结、发现与复核 | 未将所有来源中的报告模板和专业审查变体逐项迁入 |
| 语义与原则 | [语义核验](../standards/semantic-review.md)、[原则](../standards/principles.md)有基本覆盖 | [重要结论反证线](../workflows/conclusion-challenge.md)现有共同矩阵、主动反证和敏感性方法及本地真实反例；没有自动追问器、真实模型专业接受或全部私有证伪变体迁入声明 |
| 诊断与实际取证 | [诊断](../standards/diagnosis.md)有竞争解释和区分证据 | [采集能力线](../workflows/evidence-collection.md)现覆盖前检、事实保真、零命中与sample/complete方法，并有显式页观察判定；本地文件适配现能实际读取明确批准文件集合并核 SHA/路径/字节预算/覆盖；网络分页/批量执行、持久执行账与重入门仍未迁入，公司连接器明确排除 |
| 风险驱动验证 | [验证](../standards/verification.md)有当前验收和未运行边界 | 专项环境准入、历史问题复用记录及完整后端访问合同未迁入 |
| SQL 与索引 | [查询审查](../standards/sql-review.md)及[八类访问模式](../standards/sql-query-patterns.md)已有单源方法，原Skill已接入 | [四条SQLite实验](../workflows/examples/sql-query-patterns/README.md)核具体语义和SELECT次数；自动审计器、建议模板、目标数据库计划/性能与部署约束核验仍待适配 |
| 有界恢复与收敛 | [恢复](../standards/recovery.md)、[Loops](../loops/README.md)及目标图已有公开实现 | 仍以各合同和[现有状态](loop-status.md)为准，不因本盘点补关原来未验项目 |
| 交付与验收 | [交付规划](../standards/delivery-planning.md)接入[Git 同步与合入方法](../standards/git-integration.md)，[验证方法](../standards/verification.md)覆盖制品、实例、接口及业务验收 | [本地 Git 演练](../workflows/examples/git-integration/README.md)和[书签标签 JAR 验收](../workflows/examples/bookmark-tags-jar-smoke/README.md)均在本地运行。生产部署和真实认证仍需环境适配 |
| 图表达与多受众渲染 | 目前主要是 README 中的 Mermaid 表达 | 统一图事实、双视图模型、术语映射和渲染质量门禁未迁入；元信息盘点不代全文验证 |
| 研究写作、会议纪要与逐问题答案 | 当前没有专项公开 Skill | 方法有潜在复用价值，尚需独立来源审查和任务适配，不把它们硬套 Java 开发任务 |
| 方法教练与效果观察 | [能力评估线](../agents/capability-evaluator.md)现有同任务、指标分母、原始观察及结构基准；不是完整教练 | 真实模型/人工返工/工程收益未测，场景教练和原接口仍未迁入；不复制本机状态或启动Hook |
| 资产治理、记忆与跨域登记 | 当前仅有任务交接及原件保护的局部规则 | 完整记忆回收、资产处置和跨域注册超出本批适配；不读取或发布个人资料 |

本轮已按方案作者→技术设计Skill→设计输入/构造原子、复核者→复核Skill→专业审验原子、模块规划者→规划Skill→模块原子/结构工具三条相接能力线补入。新增[贯通虚构案例](../workflows/examples/design-to-modules/README.md)核实际结构控制；文档推演不等于真实专业审验或工程实施。

本轮按[采集者](../agents/evidence-collector.md)→采集Skill→EC01–EC04/覆盖工具补入一项，离线案例不证明真实来源接通。

重要结论反证已形成一条限定公开能力线，见[分步执行记录](next-capabilities-plan.md)。后续优先考虑真实来源适配的公开安全合同；先明确使用场景和可公开来源，再沿 Agent→Skill→Standards/Tools 接入。本表没有授权外部访问、自动安装、删除或后台执行。

## 2026-11-10 剩余抽象队列

当前仓库已有20个职责角色。后续按具体方法补齐已有角色的 Skill、原子与案例，逐项核消费和实际效果。

| 方法方向 | 仓库已有部分 | 剩余可抽象内容 | 本轮来源核对深度 |
| --- | --- | --- | --- |
| SQL 查询审查 | 查询审查者、SQL Skill、分页案例 | 本轮已补方案/代码输入、八类方法及四条实际内存反例；下一步是有条件的真实计划取证与建议输出 | 两份原子及 Skill 正文已读，公开方法和夹具独立编写 |
| 项目理解与风险分档 | Brain任务路由、需求澄清、诊断 | 已补项目地图、事实/推断/未知及按后果选择验证深度；后续可增加可执行案例 | 已审项目地图与风险评审正文，公开方法独立编写 |
| 多执行端协作 | Codex原生运行参考、固定案例CLI | 新增CLI/SDK后端的输入冻结、执行交接、隔离和主控验收 | 两个新增入口元信息已核，工具实现待审 |
| Git同步与合入 | 当时已有交付规划，尚无通用合入方法 | 新鲜基线、原工作区保护、冲突复核、目标分支验证的可移植能力 | 后续已有[流程与本地演练](../workflows/git-integration.md)，实际权限由使用者在当前仓库确认 |
| 制品到业务验收 | 当时已有 Spring 测试及构建和 Docker 参考 | 制品身份、实际实例、可达入口与业务行为的分层证据链 | 后续已补[本地 Spring Boot JAR 验收](../workflows/examples/bookmark-tags-jar-smoke/README.md)，专用环境另验 |
| 图表达 | README Mermaid架构图 | 统一事实模型、技术/业务视图、术语映射、全图变更传播与一致性 | 目的与质量门标题已核，尚无公开渲染工具 |
| 决策卡 | 需求已决/未决记录 | 单页选项、依据、代价、待决定问题及确认后的接续 | 此次盘点仅核目的与模板标题，后续已补[多选一决策卡](../skills/requirement-clarification/decision-card.md) |
| 持久取证与恢复 | 本地文件适配、固定输入检查点 | 网络/批量来源适配、执行账、重入核状态及跨版本恢复 | 依公开实现核缺口，连接器需单独准入 |

研究写作、会议纪要、完整方法教练、长期记忆与资产治理仍在原有缺口表中，优先级随 Java/Spring 使用场景判断。平台参数、业务实例、私人记录和固定授权分别留在其原范围。

## 核验边界

文档声明与保全字节由[只读工具](../tools/document_contracts.py)检查。方法意义、分类及上下层消费由内容审阅核对。[新Spring案例](../examples/design-to-spring/README.md)已有真实Java/Spring测试与分离复验，其冻结候选有独立回执。本轮 SQL 实际运行四条固定SQLite内存实验，核语义、SELECT计数及夹具约束状态；目标MySQL计划/性能与生产部署仍待取证。入口盘点、方法接线、静态检查、真实运行及业务效果分别记录，历史回执对应各自原版本。

返回：[项目入口](../README.md)。
