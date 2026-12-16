# 非功能需求参考（Non-Functional Requirements Reference）

> JavaFX 桌面应用中非功能需求（non-functional requirement）的分类、量化方法及验证映射。

## 为什么非功能需求（NFR）很重要

功能需求描述应用做什么。非功能需求描述应用做得有多好。对于 JavaFX 桌面应用，NFR 往往决定了它是可用的工具，还是被弃用的工具：

- 一个启动需要 15 秒的 CRUD 应用，即使每个功能都正常，也会让用户烦躁
- 一个没有输入校验的数据处理应用，即使界面再美观，也是安全隐患
- 一个只能在 Windows 上运行的应用，在混合操作系统的环境中会限制其采用

## JavaFX 的非功能需求类别

### 性能（NFR-PERF-xxx）

性能类 NFR 约束响应性与吞吐量。对于 JavaFX，关键指标包括：

| 指标 | 典型目标 | 测量方法 |
|--------|---------------|-------------------|
| 冷启动时间 | ≤ 3 秒 | 从 `Application.launch()` 到 `primaryStage.show()` 的时间 |
| UI 帧率 | ≥ 60 FPS（16 毫秒/帧） | 通过 PulseLogger 或 FXCanvas 分析进行帧计时 |
| UI 响应性 | 用户操作 ≤ 100 毫秒 | 从事件发生到视觉反馈的时间 |
| 表格渲染时间（1 万行） | ≤ 500 毫秒 | 从数据加载到 TableView 完全渲染的时间 |
| 内存占用（空闲） | ≤ 256MB 堆内存 | 完全加载后的 JVM 堆内存，通过 `Runtime.totalMemory()` 测量 |
| 数据库查询（单条） | ≤ 50 毫秒 | 通过 JDBC 计时测量的查询执行时间 |

**量化模板**：
```markdown
### NFR-PERF-001: Cold Startup Time

- **Description**: The application must launch and display the main window within an acceptable time frame
- **Target**: ≤ 3 seconds from launch to first window visible
- **Measurement**: Time from `Application.launch()` to `primaryStage.show()` completion, measured on a reference machine (Intel i5-1135G7, 16GB RAM, SSD, JDK 23)
- **Verification**: `testing` performance testing dimension — `MainWindowTest#testColdStartupTime`
- **Priority**: Must
- **Rationale**: Users expect desktop apps to launch quickly; > 5s leads to perceived "hang" and force-quits
```

### 安全（NFR-SEC-xxx）

安全类 NFR 约束数据保护与抗攻击能力。当应用处理敏感数据、认证或网络通信时应用：

| 指标 | 目标 | 测量方法 |
|--------|--------|-------------------|
| 输入校验 | 100% 的用户输入得到校验 | 代码评审 + 模糊测试 |
| SQL 注入防护 | 100% 使用参数化查询 | 静态分析（SpotBugs）+ 代码评审 |
| 凭据存储 | 代码中无明文凭据 | 代码评审 + 机密扫描 |
| 路径遍历防护 | 所有文件路径均已净化 | 模糊测试 + 代码评审 |
| 依赖漏洞 | 0 个严重（Critical）CVE | OWASP Dependency-Check |
| WebView 安全 | 不对不受信任的内容启用 `setJavaScriptEnabled` | 代码评审 |

### 兼容性（NFR-COMPAT-xxx）

兼容性类 NFR 约束跨平台行为。JavaFX"一次编写、随处运行"的承诺要求明确平台目标：

| 平台 | 典型目标 | 注意事项 |
|----------|---------------|----------------|
| Windows 10/11 | 必须支持 | MSI/EXE 打包、注册表集成 |
| macOS 12+ | 必须/应当支持 | DMG/PKG 打包、公证、深色模式 |
| Ubuntu 22.04+ | 应当支持 | DEB/RPM 打包、GTK 主题集成 |
| JDK 版本 | 最低支持版本 | 指定下限（如 JDK 17）与上限 |

**量化示例**：
```markdown
### NFR-COMPAT-001: Cross-Platform File Paths

- **Description**: The application must handle file paths correctly across Windows, macOS, and Linux
- **Target**: 100% of file operations use `Path` API (not string concatenation), no hardcoded path separators
- **Measurement**: Static analysis scan for `File.separator` usage and hardcoded `\` or `/` in paths
- **Verification**: `runtime verification` cross-platform configuration check + `testing` on target platforms
- **Priority**: Must
```

### 可用性（NFR-UI-xxx）

可用性类 NFR 约束用户体验质量：

| 指标 | 目标 | 测量方法 |
|--------|--------|-------------------|
| 颜色对比度（文本） | ≥ 4.5:1（WCAG AA） | 自动化对比度检查 |
| 键盘可达性 | 100% 的操作可通过键盘完成 | 手动 + 自动化无障碍测试 |
| 屏幕阅读器支持 | 关键控件具有 ARIA 类标签 | `testing` 无障碍维度 |
| 错误消息 | 用户可读，不显示堆栈跟踪 | 代码评审 + 手动测试 |
| 响应式布局 | 800x600 至 1920x1080 无裁切 | 在边界尺寸下进行视觉验证 |

### 可靠性（NFR-REL-xxx）

可靠性类 NFR 约束故障处理与正常运行时间：

| 指标 | 目标 | 测量方法 |
|--------|--------|-------------------|
| 崩溃恢复 | 下次启动时自动恢复未保存的数据 | 手动崩溃测试 + 数据持久化检查 |
| 优雅降级 | 网络故障时显示离线模式而非崩溃 | 网络模拟测试 |
| 错误日志记录 | 100% 的未捕获异常被记录 | 代码评审 + 崩溃处理器测试 |
| 数据完整性 | 异常退出时无数据损坏 | 事务 + 日志测试 |

### 可维护性（NFR-MAINT-xxx）

可维护性类 NFR 约束长期代码健康：

| 指标 | 目标 | 测量方法 |
|--------|--------|-------------------|
| 测试覆盖率（关键路径） | ≥ 80% 行覆盖率 | JaCoCo 报告 |
| 测试覆盖率（整体） | ≥ 60% 行覆盖率 | JaCoCo 报告 |
| 圈复杂度 | 每个方法 ≤ 15 | PMD/Checkstyle |
| 代码重复 | ≤ 3% 的重复行 | CPD/PMD |
| Javadoc 覆盖率（公共 API） | ≥ 90% | Javadoc 覆盖率指标 |

## 非功能需求量化规则

### 规则 1：每个 NFR 必须有一个数字

**不佳**："应用应该很快"
**良好**："冷启动 ≤ 3 秒"

### 规则 2：每个 NFR 必须有测量方法

**不佳**："应用应该是安全的"
**良好**："由 OWASP Dependency-Check 报告的 0 个严重 CVE"

### 规则 3：每个 NFR 必须映射到一种验证方法

每个 NFR 必须指明由哪个技能/维度进行验证：
- 性能类 NFR → `testing` 性能维度
- 安全类 NFR → `testing` 安全维度 + `javafx-code-reviewer` 安全检查清单
- 兼容性类 NFR → `runtime verification` 跨平台检查 + 在目标平台上的 `testing`
- 可用性类 NFR → `testing` 无障碍维度
- 可维护性类 NFR → `runtime verification` JaCoCo 覆盖率门槛 + `javafx-code-reviewer` 结构评审

### 规则 4：NFR 必须进行优先级排序

使用 MoSCoW 优先级对 NFR 排序：
- **必须（Must）**：不可协商——不满足此要求应用即无法交付
- **应当（Should）**：重要——应当满足，但若有记录在案的可接受差距也可交付
- **可以（Could）**：锦上添花——时间允许时满足，否则记录为未来工作
- **不（Won't）**：明确不在本次发布范围内

## 非功能需求冲突解决

NFR 之间经常冲突。常见的权衡：

| 冲突 | 解决方式 |
|----------|---------------------|
| 性能 vs. 安全 | 加密会增加延迟——对两者进行基准测试，协商可接受的平衡点 |
| 兼容性 vs. 功能 | 平台特定功能限制兼容性——在接口后面隔离平台代码 |
| 可用性 vs. 性能 | 丰富的动画改善体验但消耗 CPU——空闲时使用，负载下禁用 |
| 可维护性 vs. 上市时间 | 测试拖慢初次交付但提升后续速度——设定最低覆盖率，而非零 |

当识别出冲突时，在架构阶段将其记录为 ADR（架构决策记录，Architecture Decision Record）。
