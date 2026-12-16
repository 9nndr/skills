# 面向 JavaFX 桌面应用的 STRIDE 威胁建模

本文档定义了在架构设计阶段开展威胁建模的方法论。它采用针对 JavaFX 桌面应用适配的 STRIDE 框架，产出一份结构化的威胁模型，该模型会流入 `architecture-handoff.json`，并被 `testing` 的安全测试维度交叉引用。

## 1. STRIDE 框架概述

STRIDE 是微软的一种威胁分类框架，将威胁分为六类。对于 JavaFX 桌面应用，每一类都被适配到桌面上下文（本地文件系统、嵌入式数据库、网络 API、WebView、自动更新通道）。

| STRIDE 类别 | 被违背的属性 | JavaFX 桌面示例 |
|-----------------|-------------------|------------------------|
| **S**poofing（欺骗） | 认证 | MITM 提供的伪造更新清单；伪造的数据库文件替换本地 SQLite |
| **T**ampering（篡改） | 完整性 | 从外部路径加载被修改的 FXML；被篡改的偏好文件改变应用行为 |
| **R**epudiation（抵赖） | 不可否认性 | 用户否认执行了破坏性操作，因为未保留审计日志 |
| **I**nformation Disclosure（信息泄露） | 机密性 | 密码以明文存储于偏好中；崩溃日志包含敏感数据 |
| **D**enial of Service（拒绝服务） | 可用性 | 畸形输入导致死循环；大文件导致 OutOfMemoryError |
| **E**levation of Privilege（权限提升） | 授权 | 非特权用户修改配置文件以启用管理员功能 |

## 2. 攻击面识别

在识别威胁之前，先枚举应用的攻击面——所有不可信数据进入或跨越信任边界的入口点。

### 2.1 JavaFX 桌面攻击面清单

| 攻击面 | 信任边界 | 不可信输入来源 |
|----------------|----------------|----------------------|
| 用户输入字段 | UI → Controller | 用户在 TextField、TextArea、ComboBox 中输入的文字 |
| 文件导入/导出 | OS → App | 通过 FileChooser 选择的文件（任意格式、任意大小） |
| 本地数据库 | App → Storage | 针对 SQLite/H2 的 SQL 查询（通过构造的数据注入） |
| 网络 API 调用 | App → Remote | 来自 REST API 的 HTTP 响应（JSON/XML 载荷） |
| WebView 内容 | Remote → UI | 在 WebEngine 中加载的网页（XSS、恶意 JS） |
| 自动更新清单 | Remote → App | 来自更新服务器的 JSON 清单（伪造版本、恶意 URL） |
| 偏好/配置 | Storage → App | 用户主目录中的 `.properties` / `.json` 文件（磁盘上被篡改） |
| FXML 加载 | Resource → UI | 运行时加载的 FXML 文件（通过 `fx:include` 或脚本注入） |
| 命令行参数 | OS → App | `Application.getParameters()`（用构造的参数脚本化启动） |
| 拖放 | OS → UI | 类型和来源未知的拖放文件 |
| 剪贴板 | OS → UI | 来自任意来源的粘贴内容 |
| 序列化 | Storage → App | 反序列化的 Java 对象（若用 ObjectInputStream 则存在 gadget 链） |

### 2.2 数据流图（DFD）

生成一个展示信任边界和数据流的 PlantUML DFD。使用以下语法：

```plantuml
@startuml
!include https://raw.githubusercontent.com/plantuml-stdlib/C4-Model/master/C4_Context.puml

' Trust boundaries as rectangles
rectangle "User Trust Boundary" {
  actor "End User" as User
}

rectangle "Application Trust Boundary" {
  rectangle "JavaFX UI Layer" as UI {
    component "FXML Controllers" as Ctrl
    component "WebView" as WV
  }
  rectangle "Business Logic" as Logic {
    component "Services" as Svc
    component "Input Validator" as Val
  }
  rectangle "Data Layer" as Data {
    component "Repository" as Repo
    component "Preferences" as Prefs
  }
}

rectangle "External Trust Boundary" {
  database "Local SQLite" as DB
  cloud "REST API" as API
  cloud "Update Server" as Upd
}

User --> Ctrl : user input
User --> WV : web interaction
Ctrl --> Val : validate
Val --> Svc : sanitized input
Svc --> Repo : query
Repo --> DB : JDBC
Svc --> API : HTTPS
UI --> Upd : check for updates
@enduml
```

保存为 `architecture/uml/threat-model-dfd.puml`。

## 3. 威胁识别工作表

对每个攻击面条目应用 STRIDE 来识别潜在威胁。使用以下结构化工作表格式：

### 3.1 威胁条目格式

每个识别出的威胁都被记录为一条结构化条目：

```json
{
  "threat_id": "TM-001",
  "stride_category": "Tampering",
  "attack_surface": "Auto-update manifest",
  "description": "Attacker serves a forged update manifest via DNS hijacking or MITM, directing the app to download a malicious installer",
  "affected_component": "UpdateChecker.checkForUpdate()",
  "risk_rating": "High",
  "likelihood": "Medium",
  "impact": "Critical",
  "mitigation": "Enforce HTTPS with certificate pinning; verify installer SHA-256 checksum against a hardcoded or signed expected hash; reject manifests without valid signature",
  "residual_risk": "Low — after HTTPS + checksum verification + signature validation"
}
```

### 3.2 风险评级矩阵

| 可能性 \ 影响 | 低 | 中 | 高 | 严重 |
|---------------------|-----|--------|------|----------|
| 低 | 低 | 低 | 中 | 中 |
| 中 | 低 | 中 | 高 | 高 |
| 高 | 中 | 高 | 高 | 严重 |

### 3.3 JavaFX 的 STRIDE 威胁目录

以下目录提供了一份常见威胁基线。架构师应选择适用的威胁并添加项目专属威胁。

#### Spoofing（S）

| ID | 威胁 | 缓解 |
|----|--------|------------|
| TM-S-01 | 通过 MITM 伪造更新清单 | HTTPS + 证书固定 + 安装包签名验证 |
| TM-S-02 | 伪造的数据库文件替换本地 SQLite | 文件权限；数据库加密（SQLCipher） |
| TM-S-03 | 通过 DNS 劫持伪造 REST API 响应 | HTTPS + TLS 证书校验；API 密钥认证 |
| TM-S-04 | 剪贴板粘贴冒充可信数据 | 无论来源如何都校验所有粘贴内容 |

#### Tampering（T）

| ID | 威胁 | 缓解 |
|----|--------|------------|
| TM-T-01 | 被篡改的偏好文件改变应用行为 | 对偏好文件签名；加载时校验模式；故障安全默认值 |
| TM-T-02 | 从外部路径加载被修改的 FXML | 只从 classpath 加载 FXML；拒绝外部路径 |
| TM-T-03 | 恶意命令行参数 | 白名单接受的参数；拒绝未知参数 |
| TM-T-04 | 被篡改的 JAR 依赖（供应链） | 校验依赖校验和；使用锁定的依赖版本 |

#### Repudiation（R）

| ID | 威胁 | 缓解 |
|----|--------|------------|
| TM-R-01 | 用户否认破坏性操作（无审计日志） | 为删除/覆盖/导出操作编写审计日志 |
| TM-R-02 | 用户否认修改关键设置 | 记录设置变更及时间戳和旧/新值 |
| TM-R-03 | 管理员否认禁用安全功能 | 记录与安全相关的配置变更 |

#### Information Disclosure（I）

| ID | 威胁 | 缓解 |
|----|--------|------------|
| TM-I-01 | 密码以明文存储于偏好中 | 使用 SecurePreferences 或 OS 钥匙串（java.security.KeyStore） |
| TM-I-02 | 崩溃日志包含敏感用户数据 | 净化崩溃报告；写入前对凭据/令牌脱敏 |
| TM-I-03 | 数据库文件可被其他用户读取 | 文件系统权限；数据库加密 |
| TM-I-04 | API 密钥硬编码在源代码中 | 外部化到环境变量或 JAR 之外的配置中 |
| TM-I-05 | WebView localStorage 泄漏敏感数据 | 登出时清除 WebView 存储；禁用持久存储 |

#### Denial of Service（D）

| ID | 威胁 | 缓解 |
|----|--------|------------|
| TM-D-01 | 畸形输入导致死循环 | 带超时的输入校验；拒绝超过最大长度的输入 |
| TM-D-02 | 大文件导入导致 OutOfMemoryError | 流式处理；文件大小限制；拒绝 > N MB 的文件 |
| TM-D-03 | 快速 UI 事件压垮事件处理器 | 对事件处理做防抖/节流；新事件到来时取消挂起的工作 |
| TM-D-04 | 恶意 API 响应导致无限重试 | 熔断器；最大重试次数；带上限的指数退避 |

#### Elevation of Privilege（E）

| ID | 威胁 | 缓解 |
|----|--------|------------|
| TM-E-01 | 修改配置文件启用管理员功能 | 运行时权限检查；不信任用于授权的配置 |
| TM-E-02 | 反序列化 gadget 链执行代码 | 避免 ObjectInputStream；使用带类型白名单的 JSON |
| TM-E-03 | FXML 脚本注入执行任意代码 | 禁用 FXML `<fx:script>`；只从可信 classpath 加载 FXML |
| TM-E-04 | ServiceLoader 利用加载恶意实现 | 在 module-info.java 中密封包；限制 ServiceLoader 提供者 |

## 4. 缓解措施设计

### 4.1 缓解优先级

缓解措施按风险评级进行优先级排序：

| 风险评级 | 缓解截止时间 | 架构动作 |
|-------------|--------------------|--------------------|
| 严重 | 实现之前 | 必须在架构设计中解决；需要 ADR |
| 高 | 实现之前 | 必须在架构设计中解决；建议 ADR |
| 中 | 实现期间 | 记录为开发者指令；由 code-reviewer 评审 |
| 低 | 尽力而为 | 记录用于未来改进；由 tester 监控 |

### 4.2 缓解措施类别

1. **预防性** —— 阻止威胁发生（输入校验、认证、授权）
2. **检测性** —— 威胁发生时检测到它（审计日志、异常检测）
3. **纠正性** —— 检测后做出响应（自动回滚、优雅降级、用户告警）
4. **补偿性** —— 当主要缓解不可行时的替代控制（无法加密时使用文件权限）

### 4.3 安全 ADR

对于严重和高风险威胁，创建一份记录缓解决策的安全 ADR：

```markdown
# ADR-SEC-001: Enforce HTTPS with Certificate Pinning for Update Server

## Status
Accepted (2026-06-30)

## Context
Threat TM-001 identifies that the auto-update manifest can be forged via MITM attack.
The update checker currently fetches the manifest over plain HTTPS without certificate
pinning, allowing an attacker with a valid CA certificate to intercept and modify
the manifest.

## Decision
We will implement certificate pinning for the update server connection. The app will
ship with the expected server certificate hash and reject connections that do not match.

## Consequences
**Positive:**
- Prevents MITM attacks on the update channel
- Ensures only genuine update manifests are accepted

**Negative:**
- Certificate rotation requires app update (pinned hash must be updated)
- Adds complexity to the update infrastructure

## Threats Addressed
- TM-S-01 (Spoofing: Forged update manifest)
- TM-T-01 (Tampering: Modified update URL)
```

## 5. 威胁到测试的可追溯性矩阵

每个威胁都必须映射到 `testing` 中至少一个安全测试用例。架构师产出测试阶段消费的可追溯性矩阵。

### 5.1 矩阵格式

```json
{
  "traceability_matrix": [
    {
      "threat_id": "TM-001",
      "threat_summary": "Forged update manifest via MITM",
      "test_case_id": "SEC-TM-001",
      "test_description": "Fuzz update manifest URL with forged JSON; verify app rejects unsigned installers",
      "test_type": "fuzz",
      "coverage_status": "covered"
    },
    {
      "threat_id": "TM-I-01",
      "threat_summary": "Password stored in plaintext in preferences",
      "test_case_id": "SEC-TM-002",
      "test_description": "Scan preference files for plaintext credentials; verify encryption",
      "test_type": "static",
      "coverage_status": "covered"
    },
    {
      "threat_id": "TM-E-03",
      "threat_summary": "FXML script injection executes arbitrary code",
      "test_case_id": "SEC-TM-003",
      "test_description": "Attempt to load FXML with <fx:script> tag; verify execution is rejected",
      "test_type": "dynamic",
      "coverage_status": "covered"
    }
  ]
}
```

### 5.2 覆盖状态值

| 状态 | 含义 |
|--------|---------|
| `covered` | 威胁有对应的测试用例来验证其缓解措施 |
| `partially_covered` | 测试覆盖了威胁的某些但非全部方面 |
| `not_covered` | 没有测试用例；威胁已记录但未测试（必须标记为警告） |
| `not_applicable` | 威胁不适用于本项目（例如没有 WebView → WebView 威胁为 N/A） |

## 6. 威胁模型交接协议

威胁模型包含在 `architecture-handoff.json` 的 `threat_model` 键下：

```json
{
  "threat_model": {
    "methodology": "STRIDE",
    "dfd_diagram": "architecture/uml/threat-model-dfd.puml",
    "attack_surfaces": [
      {
        "name": "User input fields",
        "trust_boundary": "UI → Controller",
        "untrusted_source": "User-typed text"
      },
      {
        "name": "Auto-update manifest",
        "trust_boundary": "Remote → App",
        "untrusted_source": "JSON manifest from update server"
      }
    ],
    "threats": [
      {
        "threat_id": "TM-001",
        "stride_category": "Spoofing",
        "attack_surface": "Auto-update manifest",
        "description": "Attacker serves forged update manifest via MITM",
        "affected_component": "UpdateChecker.checkForUpdate()",
        "risk_rating": "High",
        "likelihood": "Medium",
        "impact": "Critical",
        "mitigation": "HTTPS + certificate pinning + SHA-256 checksum verification",
        "residual_risk": "Low"
      }
    ],
    "security_adrs": [
      "architecture/adr/ADR-SEC-001-https-certificate-pinning.md"
    ],
    "traceability_matrix": [
      {
        "threat_id": "TM-001",
        "test_case_id": "SEC-TM-001",
        "test_description": "Fuzz update manifest with forged JSON",
        "coverage_status": "covered"
      }
    ],
    "uncovered_threats": [],
    "summary": {
      "total_threats": 12,
      "critical": 1,
      "high": 3,
      "medium": 5,
      "low": 3,
      "covered": 10,
      "partially_covered": 1,
      "not_covered": 1,
      "not_applicable": 0
    }
  }
}
```

## 7. 条件执行

威胁建模根据以下规则**条件执行**：

| 条件 | 动作 |
|-----------|--------|
| 用户明确要求威胁建模 / 安全分析 | 执行完整的 STRIDE 分析 |
| `.loop-config.json` 中为 `"threat_modeling": true` | 执行完整的 STRIDE 分析 |
| 项目有网络通信、数据库或 WebView | 执行（从系统设计自动检测） |
| 项目是独立的离线应用，无网络、无数据库、无文件 I/O | 跳过（攻击面最小） |
| 用户明确说"跳过威胁建模" | 跳过，并在报告中记录 |

当被跳过时，`threat_model` 不出现在交接 JSON 中，架构师报告会注明"Threat modeling skipped: minimal attack surface"（威胁建模已跳过：攻击面最小）或"Threat modeling skipped per user request"（威胁建模已按用户要求跳过）。

## 8. 威胁建模检查清单

在最终确定威胁模型之前，验证：

- [ ] 攻击面清单完整（所有入口点已枚举）
- [ ] DFD 图已生成，信任边界清晰标注
- [ ] 对每个攻击面条目应用了 STRIDE
- [ ] 每个威胁都有唯一 ID（TM-XXX 格式）
- [ ] 每个威胁都有风险评级（可能性 × 影响）
- [ ] 严重和高危威胁已设计缓解措施
- [ ] 严重和高危威胁已有安全 ADR
- [ ] 每个威胁都映射到可追溯性矩阵中至少一个测试用例
- [ ] 未覆盖的威胁已列在 `uncovered_threats[]` 中
- [ ] 汇总统计准确（总数、按严重度、按覆盖）
- [ ] `threat_model` 小节包含在 `architecture-handoff.json` 中
