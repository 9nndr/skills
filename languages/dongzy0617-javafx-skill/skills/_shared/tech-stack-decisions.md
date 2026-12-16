# Technology Stack Decisions — Authoritative Reference

> **单一真相源**：本文件是 JavaFX 技能集"技术栈决策清单"的跨技能共享权威定义。
> 所有涉及技术选型的技能（architect / developer / designer / requirements）均引用本文件，禁止在各技能内部重新定义决策项。
> 外部集成层/developer 在生成阶段前强制向用户确认以下全部决策项（Step 1.5 等价流程）。

---

## 1. 决策流程

```
外部集成层/developer Step 1 (Init Loop)
    ↓
Tech Stack Confirmation (等价 orchestrator Step 1.5)  ← 本文件定义
    ├── 检查 .loop-config.json 是否已有 tech_stack 字段
    ├── 已有 → 跳过确认，直接使用
    ├── 未有 → 向用户展示全部 A~K 决策项，等待用户逐项确认
    └── 用户确认后 → 写入 .loop-config.json 的 tech_stack 字段
    ↓
Step 2+ (Requirements / Architect / Design / Generate)
    ↓ 各阶段消费 tech_stack，不再自行推荐
```

**核心原则**：技术栈决策权属于用户，不属于 skill。Skill 可提供选项和推荐默认值，但最终决定必须由用户做出。

---

## 2. 决策项总览

| 类别 | 决策项数 | 编号范围 |
|------|---------|----------|
| A. 后端框架与启动方式 | 2 | A1–A2 |
| B. 数据库与持久层 | 4 | B1–B4 |
| C. 版本矩阵 | 2 | C1–C2 |
| D. 模块化与项目结构 | 4 | D1–D4 |
| E. UI 与第三方库 | 3 | E1–E3 |
| F. 安全与认证 | 2 | F1–F2 |
| G. 日志与监控 | 2 | G1–G2 |
| H. 测试策略 | 4 | H1–H4 |
| I. 打包与部署 | 3 | I1–I3 |
| J. 网络通信 | 2 | J1–J2 |
| K. 项目语言 | 2 | K1–K2 |
| **合计** | **30** | A1–K2 |

---

## 3. 决策项详细定义

### A. 后端框架与启动方式

#### A1 — 后端框架 (backend_framework)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.backend_framework` |
| **选项** | `spring_boot` / `pure_javafx` / `guice` / `none` |
| **推荐默认** | `pure_javafx`（小型桌面应用）/ `spring_boot`（需数据库+服务层+配置管理） |
| **影响范围** | pom 依赖、启动类、Bean 管理方式、配置文件（application.yml）、事务管理 |
| **关联决策** | A2（启动方式）、B2（ORM 依赖 Spring 时需 spring_boot）、F1（Spring Security 依赖 spring_boot） |
| **参考文档** | `javafx-developer/references/spring-boot-integration.md` |

#### A2 — 启动方式 (launch_method)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.launch_method` |
| **选项** | `spring_application` / `application_launch` / `hybrid` |
| **推荐默认** | 与 A1 联动：`spring_boot` → `spring_application`；`pure_javafx` → `application_launch` |
| **影响范围** | 启动类结构、生命周期管理、线程模型、Spring 容器初始化时机 |
| **关联决策** | A1（后端框架） |
| **选项说明** | `spring_application`：`SpringApplication.run()` 启动，在 `ApplicationReadyEvent` 中拉起 JavaFX；`application_launch`：`Application.launch()` 启动 JavaFX，手动初始化后端；`hybrid`：JavaFX 启动后通过 `SpringApplication` 手动启动上下文 |

### B. 数据库与持久层

#### B1 — 数据库类型 (database)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.database` |
| **选项** | `mysql` / `h2` / `sqlite` / `postgresql` / `none` |
| **推荐默认** | `h2`（桌面应用零安装）/ `mysql`（多用户/生产环境） |
| **影响范围** | pom 依赖、JDBC 连接配置、打包方式（内嵌 vs 外部服务）、数据迁移脚本 |
| **关联决策** | B2（ORM）、B3（迁移工具）、B4（连接池）、I1（打包方式） |
| **参考文档** | `javafx-architect/references/database-design.md`、`javafx-developer/references/database-integration.md` |

#### B2 — ORM 框架 (orm)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.orm` |
| **选项** | `mybatis_plus` / `mybatis` / `spring_data_jpa` / `jdbc` / `none` |
| **推荐默认** | `mybatis_plus`（国内主流）/ `spring_data_jpa`（Spring Boot 项目） |
| **影响范围** | DAO 层结构、实体类注解、Mapper XML/注解、配置文件 |
| **关联决策** | A1（spring_data_jpa 需 spring_boot）、B1（数据库类型） |
| **约束** | `spring_data_jpa` 要求 `backend_framework` 为 `spring_boot` |

#### B3 — 数据库迁移工具 (migration_tool)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.migration_tool` |
| **选项** | `flyway` / `liquibase` / `none` |
| **推荐默认** | `flyway`（使用数据库时）/ `none`（`database` 为 `none` 或 `h2` 内存模式时） |
| **影响范围** | 迁移脚本目录（`db/migration/`）、启动时自动执行策略、版本管理 |
| **关联决策** | B1（数据库类型） |
| **约束** | `database` 为 `none` 时此项必须为 `none` |

#### B4 — 连接池 (connection_pool)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.connection_pool` |
| **选项** | `hikari_cp` / `druid` / `none` |
| **推荐默认** | `hikari_cp`（使用外部数据库时）/ `none`（`database` 为 `none` 或 `h2` 内嵌时） |
| **影响范围** | 连接池配置、性能调优、资源管理 |
| **关联决策** | B1（数据库类型）、A1（Spring Boot 内置 HikariCP） |
| **约束** | `database` 为 `none` 或 `h2` 内嵌时此项应为 `none` |

### C. 版本矩阵

#### C1 — JDK 版本 (jdk_version)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.jdk_version` |
| **选项** | `17` / `21` / `24` / `25` |
| **推荐默认** | `21`（最新 LTS）/ `17`（保守稳定） |
| **影响范围** | 编译目标（`<release>`）、语法特性（records/sealed/virtual threads）、LTS 保障 |
| **关联决策** | C2（JavaFX 版本需与 JDK 兼容） |
| **兼容矩阵** | 见 `javafx-developer/SKILL.md` JavaFX Version Matrix |

#### C2 — JavaFX 版本 (javafx_version)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.javafx_version` |
| **选项** | `17` / `21` / `24` / `25` / `26` |
| **推荐默认** | `25`（最新 LTS）/ `21`（保守 LTS） |
| **影响范围** | pom 依赖版本、`--enable-native-access=javafx.graphics`（24+）、CSS 特性支持 |
| **关联决策** | C1（JDK 版本）、D1（模块化影响 opens 配置） |
| **约束** | JavaFX 24+ 需配置 `--enable-native-access=javafx.graphics`；JDK 版本需 ≥ JavaFX 最低要求 |

### D. 模块化与项目结构

#### D1 — 模块化 (modular)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.modular` |
| **选项** | `true` / `false` |
| **推荐默认** | `true`（推荐 JPMS 模块化） |
| **影响范围** | `module-info.java` 是否生成、`requires`/`opens`/`exports` 声明、反射访问配置、Surefire `--add-exports`/`--add-opens` 参数 |
| **关联决策** | C2（JavaFX 版本影响 opens 需求）、B2（ORM 可能需要 opens 模型包） |

#### D2 — 构建工具 (build_tool)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.build_tool` |
| **选项** | `maven` / `gradle_kotlin` / `gradle_groovy` |
| **推荐默认** | `maven` |
| **影响范围** | `pom.xml` vs `build.gradle.kts`/`build.gradle`、插件配置、依赖管理语法 |
| **关联决策** | 无 |

#### D3 — 架构模式 (architecture_pattern)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.architecture_pattern` |
| **选项** | `mvc` / `mvvm` / `mvp` |
| **推荐默认** | `mvc`（简单应用）/ `mvvm`（复杂 UI 状态/数据绑定） |
| **影响范围** | 文件结构、Controller/ViewModel/Presenter 职责划分、数据绑定方式 |
| **关联决策** | E3（FXML vs 纯代码影响 View 层实现） |
| **参考文档** | `javafx-developer/references/architecture-patterns.md` |

#### D4 — 包命名规范 (package_base)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.package_base` |
| **选项** | 自定义字符串（如 `com.example`、`com.company.project`） |
| **推荐默认** | `com.example` |
| **影响范围** | 所有 Java 文件的 `package` 声明、`module-info.java` 模块名、目录结构 |
| **关联决策** | D1（模块名基于包名） |

### E. UI 与第三方库

#### E1 — UI 增强库 (ui_libraries)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.ui_libraries` |
| **选项** | `[]`（纯 JavaFX）/ `["controlsfx"]` / `["materialfx"]` / `["formsfx"]` / `["ikonli"]` / 组合 |
| **推荐默认** | `[]`（纯 JavaFX） |
| **影响范围** | pom 依赖、FXML 命名空间、可用控件类型、CSS 样式约定 |
| **关联决策** | E2（主题）、E3（FXML） |
| **参考文档** | `javafx-developer/references/third-party-libraries.md` |

#### E2 — CSS 主题 (css_theme)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.css_theme` |
| **选项** | `light` / `dark` / `dual`（可切换）/ `material` / `custom` |
| **推荐默认** | `light` |
| **影响范围** | CSS 文件结构、颜色变量定义、主题切换逻辑（dual 时） |
| **关联决策** | E1（MaterialFX 配合 material 主题） |
| **约束** | CSS 中不得使用 `var()` 函数（JavaFX 不支持），使用 looked-up color（`-fx-xxx`） |

#### E3 — FXML vs 纯代码 (ui_layout)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.ui_layout` |
| **选项** | `fxml` / `pure_java` / `mixed` |
| **推荐默认** | `fxml` |
| **影响范围** | 是否生成 `.fxml` 文件、Controller 绑定方式、`javafx.fxml` 模块依赖、`opens` 声明 |
| **关联决策** | D1（模块化时 controller 包需 opens to javafx.fxml）、D3（架构模式） |

### F. 安全与认证

#### F1 — 用户认证 (authentication)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.authentication` |
| **选项** | `spring_security` / `custom` / `none` |
| **推荐默认** | `none`（桌面工具）/ `custom`（需登录的桌面应用） |
| **影响范围** | 安全配置、登录界面、权限拦截、会话管理 |
| **关联决策** | A1（spring_security 需 spring_boot）、F2（密码存储） |
| **约束** | `spring_security` 要求 `backend_framework` 为 `spring_boot` |

#### F2 — 密码存储 (password_storage)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.password_storage` |
| **选项** | `bcrypt` / `pbkdf2` / `plaintext`（仅演示）/ `n_a` |
| **推荐默认** | `bcrypt`（有认证时）/ `n_a`（无认证时） |
| **影响范围** | 密码哈希工具类、安全合规、数据库 schema（密码字段） |
| **关联决策** | F1（认证方式） |
| **约束** | `authentication` 为 `none` 时此项应为 `n_a`；`plaintext` 仅允许演示项目，生产环境必须用 `bcrypt` 或 `pbkdf2` |

### G. 日志与监控

#### G1 — 日志框架 (logging_framework)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.logging_framework` |
| **选项** | `slf4j_logback` / `log4j2` / `jul` / `none` |
| **推荐默认** | `slf4j_logback` |
| **影响范围** | pom 依赖、日志配置文件（`logback.xml`/`log4j2.xml`）、日志格式、日志输出目标 |
| **关联决策** | A1（Spring Boot 内置 Logback） |

#### G2 — 日志级别 (log_level)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.log_level` |
| **选项** | `DEBUG` / `INFO` / `WARN` / `ERROR` |
| **推荐默认** | `INFO` |
| **影响范围** | 日志配置文件的 `level` 设置、日志输出量 |
| **关联决策** | G1（日志框架） |

### H. 测试策略

#### H1 — 单元测试框架 (test_framework)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.test_framework` |
| **选项** | `junit5` / `junit4` / `testng` |
| **推荐默认** | `junit5` |
| **影响范围** | pom 测试依赖、测试类基类、断言 API、参数化测试 |
| **关联决策** | H2（TestFX 依赖 JUnit 5） |

#### H2 — UI 测试框架 (ui_test_framework)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.ui_test_framework` |
| **选项** | `testfx` / `testfx_monocle`（无头）/ `none` |
| **推荐默认** | `testfx_monocle`（CI 环境）/ `testfx`（本地开发） |
| **影响范围** | pom 测试依赖、Surefire `--add-opens`/`--add-exports` 配置、无头参数（`-Dtestfx.headless`）、`-Dprism.order=sw` |
| **关联决策** | C2（JavaFX 版本影响所需 opens/exports）、D1（模块化影响反射访问）、H1（TestFX 依赖 JUnit 5） |
| **约束** | `testfx_monocle` 需要 monocle 依赖且版本与 JavaFX 版本匹配 |

#### H3 — Mock 框架 (mock_framework)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.mock_framework` |
| **选项** | `mockito` / `easymock` / `none` |
| **推荐默认** | `mockito` |
| **影响范围** | pom 测试依赖、Mock 配置、`@ExtendWith(MockitoExtension.class)` |
| **关联决策** | H1（测试框架） |

#### H4 — 覆盖率工具与阈值 (coverage)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.coverage_tool` / `tech_stack.coverage_threshold` |
| **选项** | tool: `jacoco` / `none`；threshold: 0.0–1.0 |
| **推荐默认** | `jacoco`，threshold `0.60` |
| **影响范围** | pom 插件配置、质量门禁、覆盖率报告路径（`target/site/jacoco/`） |
| **关联决策** | 无 |
| **约束** | threshold 范围 0.0–1.0；`none` 时跳过覆盖率检查 |

### I. 打包与部署

#### I1 — 打包方式 (packaging)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.packaging` |
| **选项** | `jpackage` / `fat_jar` / `none` |
| **推荐默认** | `jpackage`（生产分发）/ `fat_jar`（开发阶段） |
| **影响范围** | `javafx-maven-plugin`/`jpackage` 配置、输出格式（exe/dmg/deb/msi）、jlink runtime image |
| **关联决策** | B1（内嵌数据库可打包进 jpackage）、D2（构建工具影响插件配置） |
| **参考文档** | `_shared/packaging-reference.md` |

#### I2 — CI/CD (ci_cd)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.ci_cd` |
| **选项** | `github_actions` / `gitlab_ci` / `none` |
| **推荐默认** | `none` |
| **影响范围** | CI 配置文件（`.github/workflows/` 或 `.gitlab-ci.yml`）、构建流水线、触发条件 |
| **关联决策** | I1（打包方式）、H4（覆盖率门禁） |

#### I3 — 自动更新 (auto_update)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.auto_update` |
| **选项** | `custom` / `none` |
| **推荐默认** | `none` |
| **影响范围** | 更新检查逻辑、版本管理、下载/安装流程 |
| **关联决策** | I1（打包方式） |

### J. 网络通信

#### J1 — HTTP 客户端 (http_client)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.http_client` |
| **选项** | `retrofit` / `okhttp` / `java_http_client` / `none` |
| **推荐默认** | `none`（离线桌面应用）/ `java_http_client`（需网络请求时） |
| **影响范围** | pom 依赖、API 客户端结构、请求/响应序列化 |
| **关联决策** | J2（通信格式） |
| **参考文档** | `javafx-developer/references/networking-retrofit.md` |

#### J2 — API 通信格式 (api_format)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.api_format` |
| **选项** | `json` / `xml` / `protobuf` / `n_a` |
| **推荐默认** | `json`（有网络通信时）/ `n_a`（无网络通信时） |
| **影响范围** | 序列化库、DTO 结构、请求头 Content-Type |
| **关联决策** | J1（HTTP 客户端） |
| **约束** | `http_client` 为 `none` 时此项应为 `n_a` |

### K. 项目语言

#### K1 — 代码注释语言 (code_comment_language)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.code_comment_language` |
| **选项** | `en` / `zh` |
| **推荐默认** | `en`（英文注释，国际化团队推荐）/ `zh`（中文注释，国内团队推荐） |
| **影响范围** | 所有 Java 源文件的 Javadoc 注释、行内注释、`@req`/`@param`/`@return` 描述文本；FXML 注释；CSS 注释 |
| **关联决策** | K2（文档语言通常与注释语言一致，但可独立选择） |
| **消费方** | `javafx-developer` Step 4（代码生成时按选定语言写注释） |

#### K2 — 文档语言 (documentation_language)

| 属性 | 值 |
|------|-----|
| **config key** | `tech_stack.documentation_language` |
| **选项** | `en` / `zh` |
| **推荐默认** | `en`（英文文档，国际化推荐）/ `zh`（中文文档，国内团队推荐） |
| **影响范围** | `requirements.md`、`architecture/` 产物、`design/` 产物、`docs/` 全部文档（API reference、user manual、architecture doc、changelog）、`README.md`、各技能 report（Markdown 格式） |
| **关联决策** | K1（代码注释语言） |
| **消费方** | `javafx-requirements`（需求文档）、`javafx-architect`（架构文档）、`javafx-designer`（设计文档）、`javafx-developer`（按需生成交付文档） |

---

## 4. 决策项依赖约束矩阵

部分决策项之间存在约束关系，外部集成层/developer 在写入 `tech_stack` 前必须验证以下约束：

| 约束 ID | 条件 | 要求 | 违反时处理 |
|---------|------|------|-----------|
| CON-01 | `backend_framework` = `spring_boot` | `launch_method` 应为 `spring_application` | 警告并提示用户 |
| CON-02 | `backend_framework` = `pure_javafx` | `orm` 不得为 `spring_data_jpa` | 阻止，要求用户重新选择 |
| CON-03 | `backend_framework` = `pure_javafx` | `authentication` 不得为 `spring_security` | 阻止，要求用户重新选择 |
| CON-04 | `database` = `none` | `orm` 应为 `none` | 自动修正为 `none` |
| CON-05 | `database` = `none` | `migration_tool` 必须为 `none` | 自动修正为 `none` |
| CON-06 | `database` = `none` 或 `h2`（内嵌） | `connection_pool` 应为 `none` | 警告并提示用户 |
| CON-07 | `database` = `none` | `migration_tool` 必须为 `none` | 自动修正为 `none` |
| CON-08 | `javafx_version` ≥ `24` | pom 需配置 `--enable-native-access=javafx.graphics` | developer 自动添加 |
| CON-09 | `javafx_version` 选择的最低 JDK > `jdk_version` | 不兼容 | 阻止，要求用户调整版本组合 |
| CON-10 | `authentication` = `none` | `password_storage` 应为 `n_a` | 自动修正为 `n_a` |
| CON-11 | `authentication` = `none` 且项目非演示 | `password_storage` 不得为 `plaintext` | 阻止，要求用户选择 `bcrypt` |
| CON-12 | `http_client` = `none` | `api_format` 必须为 `n_a` | 自动修正为 `n_a` |
| CON-13 | `ui_layout` = `fxml` | `modular` = `true` 时 controller 包需 `opens to javafx.fxml` | developer 自动添加 |
| CON-14 | `ui_test_framework` = `testfx_monocle` | monocle 依赖版本需与 `javafx_version` 匹配 | developer 验证版本兼容性 |

---

## 5. tech_stack JSON Schema

```json
{
  "tech_stack": {
    "backend_framework": "pure_javafx | spring_boot | guice | none",
    "launch_method": "spring_application | application_launch | hybrid",
    "database": "mysql | h2 | sqlite | postgresql | none",
    "orm": "mybatis_plus | mybatis | spring_data_jpa | jdbc | none",
    "migration_tool": "flyway | liquibase | none",
    "connection_pool": "hikari_cp | druid | none",
    "jdk_version": "17 | 21 | 24 | 25",
    "javafx_version": "17 | 21 | 24 | 25 | 26",
    "modular": true,
    "build_tool": "maven | gradle_kotlin | gradle_groovy",
    "architecture_pattern": "mvc | mvvm | mvp",
    "package_base": "com.example",
    "ui_libraries": [],
    "css_theme": "light | dark | dual | material | custom",
    "ui_layout": "fxml | pure_java | mixed",
    "authentication": "spring_security | custom | none",
    "password_storage": "bcrypt | pbkdf2 | plaintext | n_a",
    "logging_framework": "slf4j_logback | log4j2 | jul | none",
    "log_level": "DEBUG | INFO | WARN | ERROR",
    "test_framework": "junit5 | junit4 | testng",
    "ui_test_framework": "testfx | testfx_monocle | none",
    "mock_framework": "mockito | easymock | none",
    "coverage_tool": "jacoco | none",
    "coverage_threshold": 0.60,
    "packaging": "jpackage | fat_jar | none",
    "ci_cd": "github_actions | gitlab_ci | none",
    "auto_update": "custom | none",
    "http_client": "retrofit | okhttp | java_http_client | none",
    "api_format": "json | xml | protobuf | n_a",
    "code_comment_language": "en | zh",
    "documentation_language": "en | zh"
  }
}
```

---

## 6. 引用关系

| 引用方 | 引用位置 | 用途 |
|--------|----------|------|
| 外部集成层/developer | Tech Stack Confirmation | 执行决策确认流程，写入 `.loop-config.json` |
| `javafx-architect` | Step 2 System Design | 消费已确认的 `tech_stack`，不再自行推荐技术栈 |
| `javafx-developer` | Step 2 Version & Toolchain Selection | 消费已确认的 `tech_stack`，生成对应的 pom/build 配置；消费 `packaging`、`ci_cd` 生成打包/CI 配置；消费 `test_framework`、`ui_test_framework`、`mock_framework` 配置测试环境 |
| `javafx-designer` | Step 1 | 消费 `css_theme`、`ui_libraries`、`ui_layout` 进行 UI 设计；消费 `documentation_language` 生成设计文档 |
| `javafx-requirements` | Step 1 | 消费 `documentation_language` 按选定语言生成需求文档 |
| `.loop-config.json` | `tech_stack` 字段 | 持久化用户确认的全部决策项 |

---

*本文件为技术栈决策的单一真相源。若各技能内部存在与此文件冲突的技术推荐，以本文件为准。*
