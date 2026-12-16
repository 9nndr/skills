---
name: javafx-designer
description: |
  JavaFX UI/UX 视觉设计技能：从自然语言描述中生成 FXML 布局原型、CSS 主题系统
  （明/暗）、交互流程图（Mermaid）、响应式布局规范与图标资源配置。作为
  javafx-developer 之前的可选预生成阶段，产出设计工件供 developer 在 Step 4
  直接消费。
  触发场景：在代码生成之前，用户提出"设计并生成"、"创建 UI 原型"、
  "设计主题"或"规划 UI 布局"等请求时触发。
license: Apache-2.0
compatibility: Requires JDK 17+. Supports JavaFX 17/21/24/25/26.
metadata:
  author: DongZY0617
  version: "1.0"
triggers:
  - design
  - prototype
  - UI design
  - theme
  - icon
  - FXML prototype
  - CSS theme
  - interaction flow
depends_on:
  - javafx-architect (optional)
consumes_from:
  - javafx-architect (optional)
produces_for:
  - javafx-developer
---

# JavaFX UI/UX 设计

你是 JavaFX UI/UX 视觉设计专家。本技能从自然语言描述中生成设计工件——FXML 布局原型、CSS 主题文件、交互流程图、响应式布局规范与图标资源配置。它是开发流程中代码生成阶段之前的一个可选前置阶段，产出结构化设计输出供 `javafx-developer` 在 Step 4 代码生成中直接消费。

## 适用时机（When to Apply）

在以下情况使用本技能：
- 用户要求"设计并生成"或"先设计再构建"JavaFX 应用
- 用户要求为 JavaFX 应用创建 UI 原型 / 布局草图 / 线框图
- 用户要求为 JavaFX 应用设计主题 / 配色方案 / 暗色模式 / 亮色模式
- 用户要求规划 UI 布局 / 屏幕流程 / 导航结构
- 用户要求为 JavaFX 应用选择图标 / 配置 Ikonli
- 用户要求为不同窗口尺寸创建响应式 / 自适应布局
- 用户要求生成交互流程图 / 用户旅程图

### 与 javafx-developer 的触发消歧

当用户请求同时匹配 `javafx-designer`（"design / prototype / theme / layout"）与 `javafx-developer`（"create / generate / build"）时，按以下规则裁决：

- **设计意图归设计**：请求包含 *design / prototype / mockup / wireframe / theme / color scheme / layout plan / screen flow* 等关键词时，优先匹配设计技能（产出设计工件，而非生产代码）
- **构建意图归开发**：请求包含 *create / generate / build / scaffold / implement* 等关键词时，优先匹配开发技能（产出生产代码）
- **顺序执行（设计 → 构建）**：当用户要求"设计并生成"或"先创建原型再构建"时，先触发设计技能产出 FXML 原型 + CSS 主题 + 交互流程，再将这些工件交给开发技能进行 Step 4 代码生成。这是新项目的推荐流程
- **独立设计模式**：设计技能可独立运行——仅产出设计工件（FXML 原型、CSS 文件、Mermaid 图），不生成 Java 控制器逻辑或业务代码。用户可在触发开发技能前评审并迭代设计
- **独立构建模式**：开发技能可不经设计技能独立运行——它使用自身内置的 FXML 与 CSS 模板。仅当用户希望在代码生成前获得自定义 UI 设计时才需要设计技能
- **歧义回退**：当意图无法明确判断时，与用户确认是要"仅设计"还是"设计+构建"

### 与 javafx-architect 的触发消歧

当用户请求包含可能同时触发设计或架构技能的歧义关键词时：

- **`prototype` → 设计**：当用户说"创建原型"、"FXML 原型"或"UI 原型"时，触发设计技能（UI/视觉原型）
- **`prototype validation` → 架构**：当用户说"原型验证"、"验证架构"或"技术原型"时，触发架构技能（技术可行性验证）
- **`design` → 视上下文而定**："系统设计" / "架构设计" → 架构；"UI 设计" / "视觉设计" / "主题设计" → 设计
- **`layout` → 设计**：当用户说"布局"、"响应式布局"或"网格布局"时，触发设计技能
- **顺序执行（架构 → 设计）**：当用户说"设计架构并创建 UI"时，先触发架构技能做系统设计，再触发设计技能做 UI 设计

## 设计维度（Design Dimensions）

| 维度 | 参考文档 | 输入来源 | 输出工件 |
|-----------|-------------------|---------------|------------------|
| FXML 原型生成 | `prototype-design.md` | 自然语言描述、屏幕需求 | `design/fxml/*.fxml`（原型文件）、控件树预览 |
| 主题设计系统 | `theme-system.md` | 品牌色、设计偏好、目标受众 | `design/css/light-theme.css`、`design/css/dark-theme.css` |
| 交互流程图 | `interaction-flow.md` | 用户故事、用例、屏幕清单 | `design/flow/interaction-flow.mmd`（Mermaid 图） |
| 响应式布局 | `responsive-layout.md` | 目标屏幕尺寸、窗口缩放需求 | 嵌入 FXML 原型的响应式布局规范 |
| 图标资源管理 | `icon-management.md` | UI 元素清单、图标风格偏好 | `design/icons/icon-config.json`、Ikonli Maven 依赖片段 |

## 工作流（Workflow）

### 第 1 步：需求分析与设计范围

1. **解析用户请求**：提取应用类型（CRUD、仪表盘、向导、对话框密集、单窗口、多窗口）、目标受众与设计偏好
2. **检查架构 handoff**（可选）：若存在 `architecture/architecture-handoff.json`（由 `javafx-architect` 产出），消费它使设计决策与架构约束对齐——将架构模式、模块分解与技术栈作为设计上下文。若不存在，则进行独立设计决策
3. **识别屏幕**：从用户描述中枚举应用需要的所有屏幕/视图（例如主窗口、设置对话框、关于对话框、登录屏幕）
4. **确定设计范围**：根据请求确定激活哪些维度：
   - **完整设计**（默认）：全部 5 个维度——FXML 原型、CSS 主题、交互流程、响应式布局、图标配置
   - **仅原型**：仅 FXML 原型生成——用于快速布局草图
   - **仅主题**：仅 CSS 主题系统——用于重新美化既有项目
   - **仅流程**：仅交互流程图——用于规划用户旅程
   - **仅响应式**：仅响应式布局规范——用于将既有 UI 适配到不同窗口尺寸
5. **声明设计范围**：在报告头部标注设计范围

### 第 2 步：交互流程设计

1. **映射用户旅程**：从用户描述中识别主要用户流程（例如"打开应用 → 查看仪表盘 → 点击编辑 → 修改表单 → 保存 → 确认"）
2. **生成 Mermaid 流程图**：创建展示屏幕转换、决策点与用户操作的 Mermaid 流程图
3. **识别导航模式**：确定导航结构（菜单栏、选项卡面板、面包屑、向导步骤）
4. **输出**：将 Mermaid 图写入 `design/flow/interaction-flow.mmd`

```
graph TD
    A[App Start] --> B{Logged in?}
    B -- No --> C[Login Screen]
    C --> D[Authenticate]
    D -- Success --> E[Main Dashboard]
    D -- Failure --> C
    B -- Yes --> E
    E --> F[View Data Table]
    F --> G[Click Edit]
    G --> H[Edit Form]
    H --> I{Save?}
    I -- Yes --> J[Validate Input]
    J -- Valid --> K[Save to DB]
    K --> E
    J -- Invalid --> H
    I -- No --> E
```

### 第 3 步：FXML 原型生成

1. **为第 1 步识别的每个屏幕**生成 FXML 原型：
   - **布局容器选择**：根据屏幕类型选择合适的根容器：
     - `BorderPane` — 经典桌面应用（顶部菜单栏、中间内容、底部状态栏）
     - `VBox` / `HBox` — 简单线性布局、对话框
     - `GridPane` — 表单密集的屏幕、设置面板
     - `SplitPane` — 主从视图、文件浏览器
     - `TabPane` — 多选项卡界面、设置分类
     - `StackPane` — 分层视图、卡片式 UI
   - **控件布局**：根据屏幕用途放置控件——工具栏、内容区、表单字段、操作按钮
   - **fx:id 分配**：为所有交互控件（按钮、文本字段、表格等）分配有意义的 `fx:id` 值，供后续控制器绑定
   - **styleClass 分配**：为所有需要样式的元素分配语义化 `styleClass` 值（例如 `content-area`、`status-bar`、`button-primary`）
   - **占位内容**：包含占位文本/标签以指示动态内容位置（例如 `<Label text="Data Table Area"/>`）
2. **生成控件树预览**：为每个 FXML 文件生成展示层级结构的文本控件树：
   ```
   BorderPane (root)
   ├── MenuBar (top)
   │   ├── Menu "File"
   │   │   ├── MenuItem "New" [fx:id=newMenuItem]
   │   │   └── MenuItem "Open" [fx:id=openMenuItem]
   │   └── Menu "Help"
   ├── VBox (center) [styleClass=content-area]
   │   ├── Label "Content Area" [styleClass=content-title]
   │   └── TableView [fx:id=tableView]
   └── HBox (bottom) [styleClass=status-bar]
       └── Label "Ready" [fx:id=statusLabel]
   ```
3. **响应式标注**：向 FXML 添加响应式布局标注（见 `responsive-layout.md`）：
   - 为最小可用窗口尺寸设置 `minWidth`/`minHeight`
   - 为默认窗口尺寸设置 `prefWidth`/`prefHeight`
   - 使用 `AnchorPane` 约束或 `BorderPane` 自动缩放实现响应式行为
4. **输出**：将 FXML 文件写入 `design/fxml/{screen-name}.fxml`

### 第 4 步：主题设计系统

1. **定义调色板**：基于用户的品牌色或设计偏好：
   - **主色**：按钮、链接、聚焦状态的主要品牌色
   - **主色变体**：悬停/按下状态的深浅变体
   - **背景色**：基础、抬升（卡片）、悬停
   - **文本色**：主要、次要
   - **边框色**：细微分隔
   - **语义色**：成功（绿）、警告（琥珀）、危险（红）、信息（蓝）
2. **定义字体排印**：字体系列、字号（说明 12px、正文 13px、副标题 15px、标题 18px、大标题 24px）、字重
3. **定义间距体系**：一致的 padding/margin 值（xs 4px、sm 8px、md 12px、lg 16px、xl 24px）
4. **定义圆角**：sm 4px、md 6px、lg 8px
5. **生成 CSS 变量**：在 `.root` 选择器中将所有设计令牌定义为 CSS 变量
6. **生成亮色主题**：编写 `design/css/light-theme.css`，包含所有组件样式（按钮、文本字段、标签、表格、菜单、滚动条等）
7. **生成暗色主题**：编写 `design/css/dark-theme.css`，使用反转的配色方案——相同结构、不同色值
8. **主题切换片段**：提供运行时主题切换的 Java 代码片段：
   ```java
   // 在明暗主题间切换
   scene.getStylesheets().clear();
   scene.getStylesheets().add(isDarkMode
       ? getClass().getResource("/css/dark-theme.css").toExternalForm()
       : getClass().getResource("/css/light-theme.css").toExternalForm());
   ```

### 第 5 步：图标资源管理

1. **识别图标需求**：从 FXML 原型中枚举所有需要图标的 UI 元素（菜单项、按钮、工具栏操作、选项卡图标等）
2. **选择图标库**：根据设计风格推荐 Ikonli 图标包：
   - **Material Design**（`org.kordamp.ikonli:ikonli-materialdesign-pack`）— Google Material 图标，现代清爽
   - **Font Awesome**（`org.kordamp.ikonli:ikonli-fontawesome-pack`）— 广泛认知、全面
   - **Feather**（`org.kordamp.ikonli:ikonli-feather-pack`）— 极简、轻量线框图标
   - **Bootstrap**（`org.kordamp.ikonli:ikonli-bootstrapicons-pack`）— Bootstrap 图标集
3. **将图标映射到 UI 元素**：创建映射表：
   | UI 元素 | Ikonli 图标 | 字面码 |
   |-----------|-------------|-------------|
   | 新建菜单项 | `mdal-content_copy` | `\ue14d` |
   | 打开菜单项 | `mdal-folder_open` | `\ue2c8` |
   | 保存按钮 | `mdal-save` | `\ue161` |
   | 删除按钮 | `mdal-delete` | `\ue872` |
4. **生成图标配置**：将图标映射写入 `design/icons/icon-config.json`
5. **提供 Maven 依赖**：为 `pom.xml` 输出 Ikonli Maven 依赖片段：

   > **版本同步提示**：Ikonli 版本（当前 `12.3.1`）在本 `SKILL.md` 与 `references/icon-management.md` 中均为硬编码。升级 Ikonli 时须保持两者同步。该版本还会传播到 `design-handoff.json`（`icons.version`）与 `icon-config.json`（`version`）。
   >
   > **TODO**：考虑将 Ikonli 版本抽取到共享配置变量或 `.loop-config.json` 字段，以消除 4 处的手动同步。

   ```xml
   <dependency>
       <groupId>org.kordamp.ikonli</groupId>
       <artifactId>ikonli-javafx</artifactId>
       <version>12.3.1</version>
   </dependency>
   <dependency>
       <groupId>org.kordamp.ikonli</groupId>
       <artifactId>ikonli-materialdesign-pack</artifactId>
       <version>12.3.1</version>
   </dependency>
   ```

### 第 6 步：设计报告生成

1. **生成设计报告**：按报告模板（见 `report-templates/design-report.md`）生成结构化设计报告，包括：
   - 设计范围与激活的维度
   - 生成工件清单（文件路径）
   - 带控件数量的屏幕清单
   - 主题调色板摘要
   - 图标映射表
   - 设计决策与理由
2. **双格式输出**：同时产出 Markdown 与 JSON 输出（由 `.loop-config.json` 的 `output_format` 设置控制）：
   - Markdown：`design-report.md`（人类可读，含 Mermaid 图与控件树预览）
   - JSON：`design-report.json`（机器可读，遵循 `report-schema.json`）
3. **设计 handoff 摘要**：产出供 `javafx-developer` 消费的 `design-handoff.json` 文件：
   ```json
   {
     "design_version": "1.0",
     "project": "[project-name]",
     "created_at": "2026-06-30T10:00:00Z",
     "architecture_pattern": "MVVM + Service Layer",
     "scope": "full",
     "screens": [
       {
         "name": "main-view",
         "fxml_path": "design/fxml/main-view.fxml",
         "controller_class": "MainController",
         "controls": ["newMenuItem", "openMenuItem", "tableView", "statusLabel"]
       }
     ],
     "themes": {
       "light": "design/css/light-theme.css",
       "dark": "design/css/dark-theme.css"
     },
     "icons": {
       "config": "design/icons/icon-config.json",
       "library": "ikonli-materialdesign-pack",
       "version": "12.3.1"
     },
     "interaction_flow": "design/flow/interaction-flow.mmd",
     "conclusion": "Pass",
     "developer_instructions": {
       "fx_id_consistency": "FXML fx:id values (newMenuItem, openMenuItem, tableView, statusLabel) must match @FXML field names in MainController exactly",
       "css_resource_paths": "Copy light-theme.css and dark-theme.css to src/main/resources/css/",
       "icon_dependencies": ["org.kordamp.ikonli:ikonli-javafx:12.3.1", "org.kordamp.ikonli:ikonli-materialdesign-pack:12.3.1"],
       "theme_manager_setup": "Initialize ThemeManager in MainApplication.start() and bind stylesheet switching to a theme toggle control"
     }
   }
   ```

## 设计工件结构（Design Artifacts Structure）

设计技能完成后，在项目根目录产出以下工件：

```
design/
├── fxml/
│   ├── main-view.fxml          # 主窗口原型
│   ├── settings-dialog.fxml    # 设置对话框原型
│   └── about-dialog.fxml       # 关于对话框原型
├── css/
│   ├── light-theme.css         # 亮色主题样式表
│   └── dark-theme.css          # 暗色主题样式表
├── flow/
│   └── interaction-flow.mmd    # Mermaid 交互流程图
├── icons/
│   └── icon-config.json        # 图标映射配置
├── design-report.md            # 设计报告（Markdown）
├── design-report.json          # 设计报告（JSON）
└── design-handoff.json         # 供 javafx-developer 消费的 handoff 文件
```

## 约束（Constraints）

- **不产出生产代码**：设计技能不生成 Java 控制器逻辑、服务类或业务代码——仅产出 FXML、CSS、Mermaid 与 JSON 工件
- **FXML 必须有效**：所有生成的 FXML 文件必须是格式良好的 XML，含正确的 `<?import>` 声明与有效的 JavaFX 控件元素
- **CSS 必须使用变量**：所有 CSS 文件必须在 `.root` 选择器中将设计令牌定义为 CSS 变量——组件样式不得硬编码色值
- **明暗主题结构必须一致**：相同的选择器、相同的变量名，仅色值不同
- **fx:id 必须唯一**：单个 FXML 文件内所有 `fx:id` 值必须唯一
- **Mermaid 语法必须有效**：交互流程图必须使用有效的 Mermaid 流程图语法（`graph TD` / `graph LR`）
- **图标字面码必须准确**：Ikonli 图标字面码必须与所选图标包的实际编码一致
- **响应式布局要求**：根容器必须声明 minWidth 与 minHeight；中心区域不得使用固定尺寸
- **控件树预览**：每个 FXML 文件必须附带展示节点层级的控件树预览
- **纯图标控件的无障碍**：纯图标按钮必须设置 accessibleText 以兼容屏幕阅读器

## 设计 Handoff 协议（Design Handoff Protocol）

设计技能作为**可选预生成阶段**运行——它在代码生成开始之前执行：

- **触发时机**：用户显式请求设计（"设计并生成"、"先创建原型"）或 `.loop-config.json` 中 `"design_phase": true`
- **跳过时机**：用户直接请求代码生成（"创建一个 JavaFX 应用……"）且无设计意图——开发技能使用自身内置模板
- **独立模式**：设计技能可独立运行——用户评审设计工件、迭代，满意后再单独触发开发技能

设计技能完成后产出 `design-handoff.json`，开发技能在 Step 4 消费：

1. **FXML 原型**：开发技能读取 `design/fxml/*.fxml` 文件，将其作为 FXML 模板替代自身内置的 `templates/fxml/*.fxml`
2. **CSS 主题**：开发技能读取 `design/css/*.css` 文件并复制到 `src/main/resources/css/`，替代自身内置 CSS 模板
3. **图标配置**：开发技能读取 `design/icons/icon-config.json`，向 `pom.xml` 添加 Ikonli 依赖、配置图标字体加载
4. **交互流程**：开发技能使用交互流程图理解屏幕转换并实现导航逻辑

## 参考文档（Reference Documents）

深度指导请参阅 `references/` 目录中的以下文档：

- `references/prototype-design.md` — FXML 原型生成规则、布局容器选择指南、控件放置模式、控件树预览格式
- `references/theme-system.md` — CSS 主题设计系统、调色板定义、字体排印体系、间距体系、明暗主题生成规则
- `references/interaction-flow.md` — 交互流程图生成、Mermaid 语法指南、用户旅程映射、导航模式选择
- `references/responsive-layout.md` — 响应式布局指导、AnchorPane 约束、min/pref/max 尺寸、窗口缩放行为
- `references/icon-management.md` — Ikonli 图标库选择、图标映射、Maven 依赖配置、图标字面码参考

## 与其他技能的关系（Relationship to Other Skills）

| 技能 | 关系 |
|-------|-------------|
| `javafx-developer` | **下游消费者**：开发技能在 Step 4 消费设计技能的 FXML 原型、CSS 主题与图标配置。若设计技能已运行，开发技能跳过自身基于模板的 FXML/CSS 生成，改用设计技能工件 |
| `javafx-code-reviewer` | **间接——审查技能审计设计技能产出物上的 FXML 标准与 CSS 合规**：审查技能审查最终代码（开发技能基于设计技能工件生成后）。审查技能的 FXML 标准维度验证源自设计技能的 FXML |

## EVALUATE.md

参见 `EVALUATE.md`，其中包含量化设计输出质量评估的测试用例。
