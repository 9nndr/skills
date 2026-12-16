# FXML 原型生成规则

本文档定义了如何根据自然语言描述生成 FXML 布局原型。内容包括布局容器选择、控件放置模式、命名规范、控件树预览、占位内容及校验。

## 布局容器选择指南

选择正确的根容器是最重要的布局决策。使用下面的决策树选择最适合屏幕用途的容器。

### 决策树

```
Is the screen a classic desktop window with menu bar + content + status bar?
├── YES → BorderPane
└── NO → Are controls arranged in a simple vertical or horizontal sequence?
        ├── YES (vertical) → VBox
        ├── YES (horizontal) → HBox
        └── NO → Is it a form with aligned labels and fields?
                ├── YES → GridPane
                └── NO → Are there two resizable side-by-side or stacked regions?
                        ├── YES → SplitPane
                        └── NO → Are there multiple categorised pages sharing one window?
                                ├── YES → TabPane
                                └── NO → Do views overlay or swap in the same region?
                                        ├── YES → StackPane
                                        └── NO → Default to VBox (safest fallback)
```

### 容器快速参考

| 容器 | 最适合场景 | 增长方向 | 典型子元素 |
|-----------|----------|----------|------------------|
| `BorderPane` | 桌面主窗口 | center 增长；top/bottom 固定高度；left/right 固定宽度 | MenuBar、ToolBar、TableView、StatusBar |
| `VBox` | 对话框、表单、侧边栏 | 垂直 | Labels、TextFields、Buttons |
| `HBox` | 工具栏、按钮行 | 水平 | Buttons、Separators |
| `GridPane` | 设置面板、数据录入表单 | 两个方向，通过行/列约束 | 列成对的 Labels + 输入控件 |
| `SplitPane` | 主从结构、文件浏览器 | 较大的区域增长 | ListView + 详情面板 |
| `TabPane` | 设置分类、多视图标签页 | 活动标签页内容 | Tab 项 |
| `StackPane` | 卡片式界面、层叠覆盖、启动画面 | 顶部子元素填满区域 | 相互覆盖的 Panes |

## 按屏幕类型的控件放置模式

### CRUD 屏幕
- **顶部**：MenuBar（File、Edit、Help）+ ToolBar（New、Edit、Delete、Refresh）
- **中间**：带占位符 `<Label text="No data"/>` 的 TableView
- **底部**：带 Label（`statusLabel`）和 ProgressBar 的 HBox 状态栏
- **对话框**：基于 `GridPane` 的独立编辑/新建对话框，带 Save/Cancel 按钮

### 仪表盘
- **根**：BorderPane 或指标卡片的 TilePane
- **中间**：图表卡片的 GridPane（PieChart、BarChart、LineChart）
- **顶部**：带筛选 ComboBox 和日期范围控件的 ToolBar

### 向导
- **根**：BorderPane
- **顶部**：进度指示器或步骤面包屑（HBox 中的 Labels）
- **中间**：用于切换步骤内容的 StackPane
- **底部**：带 Back / Next / Finish / Cancel 按钮的 HBox（`backButton`、`nextButton`、`finishButton`、`cancelButton`）

### 对话框
- **根**：VBox 或包裹在 `DialogPane` 中的 GridPane
- **正文**：带 `fx:id` 值的表单字段
- **按钮**：使用 `ButtonType` 的 Apply / OK / Cancel

### 设置
- **根**：带左侧分类 ListView 的 SplitPane 或 BorderPane
- **中间**：包含 GridPane 选项行的 TabPane 或 ScrollPane

## fx:id 命名规范

所有交互控件都应指定 `fx:id`，以便控制器注入它们。

| 规则 | 约定 | 示例 |
|------|-----------|---------|
| 大小写 | camelCase | `userNameField` |
| 后缀 | 按控件类型添加后缀 | `Button` → `saveButton`、`TextField` → `nameField`、`TableView` → `userTable` |
| 语义 | 描述用途，而非位置 | `deleteButton` 而非 `rightButton` |
| 唯一性 | 在单个 FXML 文件内唯一 | 切勿重复使用 id |
| 布尔值 | CheckBox/RadioButton 使用名词 | `autoSaveCheckBox` |

```xml
<Button fx:id="saveButton" text="Save" styleClass="button-primary"/>
<TextField fx:id="searchField" promptText="Search..."/>
<TableView fx:id="userTable" styleClass="data-table"/>
```

## styleClass 命名规范

`styleClass` 值驱动主题化。使用 kebab-case 语义化名称。

| 类别 | 模式 | 示例 |
|----------|---------|---------|
| 区域 | 区域/区域名词 | `content-area`、`status-bar`、`sidebar`、`toolbar` |
| 按钮 | `button-` + 角色 | `button-primary`、`button-secondary`、`button-danger` |
| 输入控件 | 控件名词 | `text-field`、`combo-box`、`data-table` |
| 文本 | 角色 + 类型 | `title-label`、`caption-text`、`error-label` |
| 卡片 | `card-` + 用途 | `card-metric`、`card-chart` |

```xml
<VBox styleClass="content-area">
    <Label text="Dashboard" styleClass="title-label"/>
    <Button text="Delete" styleClass="button-danger"/>
</VBox>
```

## 控件树预览格式

每个 FXML 文件都附带一个基于文本的控件树预览，使用标准树状绘制字符。这让开发者无需打开 FXML 即可一目了然地看到层级结构。

### 格式规则
1. 对下方还有更多兄弟节点的节点使用 `├──`，对最后一个节点使用 `└──`
2. 使用 `│` 延续垂直引导线；子节点缩进四个空格
3. 当控件具有 fx:id 时追加 `[fx:id=name]`
4. 当控件具有 styleClass 时追加 `[styleClass=name]`
5. 为 Labels/Menus 追加带引号的文本（`"Text"`）

### 示例

```
BorderPane (root)
├── MenuBar (top) [styleClass=app-menubar]
│   ├── Menu "File"
│   │   ├── MenuItem "New" [fx:id=newMenuItem]
│   │   └── MenuItem "Open" [fx:id=openMenuItem]
│   └── Menu "Help"
│       └── MenuItem "About" [fx:id=aboutMenuItem]
├── ToolBar (top) [styleClass=app-toolbar]
│   ├── Button "New" [fx:id=newButton]
│   └── Button "Save" [fx:id=saveButton]
├── VBox (center) [styleClass=content-area]
│   ├── Label "User List" [styleClass=title-label]
│   └── TableView [fx:id=userTable] [styleClass=data-table]
└── HBox (bottom) [styleClass=status-bar]
    └── Label "Ready" [fx:id=statusLabel]
```

## 占位内容指南

原型不连接数据，因此占位符用于传达意图。

| 控件 | 占位策略 | 示例 |
|---------|----------------------|---------|
| `Label` | 描述该区域或即将出现的内容 | `text="Data Table Area"` |
| `TextField` | 使用 `promptText` 作为输入提示 | `promptText="Enter username"` |
| `TableView` | 将 `placeholder` 设置为 Label | `<placeholder><Label text="No records"/></placeholder>` |
| `TableView` 列 | 按数据字段命名列 | `text="Name"`、`text="Email"` |
| `ComboBox` | 添加一个示例项 | `<items><FXCollections fx:factory="observableArrayList"><String fx:value="Option A"/></FXCollections></items>` |
| 图表 | 用两个示例系列初始化 | 以便布局尺寸可见 |

占位符应保持中性——切勿伪造可能被误认为生产内容的真实数据。

## FXML 校验清单

在 FXML 文件被视为完成之前，请逐项验证以下每一条。

| # | 检查项 | 如何校验 |
|---|-------|---------------|
| 1 | XML 格式良好 | 每个标签都已闭合；属性使用引号 |
| 2 | 存在 XML 声明 | 首行为 `<?xml version="1.0" encoding="UTF-8"?>` |
| 3 | 所有导入齐全 | 每个使用的控件都有对应的 `<?import javafx.scene.*?>` 行 |
| 4 | 根元素具有 `fx:controller`（如绑定控制器） | `fx:controller="com.example.MainController"` |
| 5 | fx:id 唯一性 | 文件内没有重复的两个 `fx:id` 值 |
| 6 | fx:id 与控制器字段名一致 | 每个 `fx:id` 对应一个 `@FXML` 字段 |
| 7 | styleClass 值为 kebab-case | 类名中没有下划线或 camelCase |
| 8 | 无硬编码颜色 | 样式放在 CSS 中，而非内联 `-fx-background-color` |
| 9 | 存在占位内容 | 空区域具有说明性 Labels |
| 10 | 在根元素上设置最小/首选/最大尺寸 | 已声明 `minWidth`、`prefWidth`、`prefHeight` |
| 11 | 无障碍提示 | 纯图标按钮上有 `accessibleText` |
| 12 | 已生成控件树预览 | 存在 `.tree.txt` 伴随文件或报告章节 |

未通过任何检查的原型都必须在输出设计报告之前予以修正。
