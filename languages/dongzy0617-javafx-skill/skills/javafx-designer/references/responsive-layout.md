# 响应式布局指南

JavaFX 不支持 CSS 媒体查询，因此响应式行为通过属性监听器、绑定、布局约束和尺寸策略实现。本文档定义了生成的 FXML 中使用的策略、尺寸规则、容器行为、监听器模式、断点及常见自适应模式。

## JavaFX 响应式策略

| 策略 | 机制 | 适用时机 |
|----------|-----------|---------------|
| 布局约束 | `AnchorPane` 锚点、`BorderPane` 区域 | 让控件随窗口拉伸 |
| 绑定 | `widthProperty` / `heightProperty` 绑定 | 动态计算尺寸 |
| 监听器 | 在场景尺寸上使用 `addListener` | 在断点处切换界面结构 |
| 尺寸策略 | `minWidth` / `prefWidth` / `maxWidth` | 在容器内约束控件 |
| SplitPane 分隔条 | `setResizable` + `dividerPositions` | 在区域之间分配空间 |

JavaFX CSS 中**没有媒体查询**。所有自适应逻辑都位于 FXML 属性或 Java 控制器代码中。

## 最小 / 首选 / 最大尺寸

每个可调整大小的根元素都应声明三个尺寸层级，以便窗口行为可预测。

| 属性 | 用途 | 典型值 |
|----------|---------|---------------|
| `minWidth` / `minHeight` | 界面不损坏前的最小可用窗口 | 600 x 400 |
| `prefWidth` / `prefHeight` | 首次显示时的默认窗口尺寸 | 1024 x 768 |
| `maxWidth` / `maxHeight` | 最大窗口（不限则使用 `MAX_VALUE`） | `Infinity` |

```xml
<BorderPane minWidth="600.0" minHeight="400.0"
            prefWidth="1024.0" prefHeight="768.0"
            maxWidth="Infinity" maxHeight="Infinity">
</BorderPane>
```

指南：
- 在**根**元素上设置 `minWidth`/`minHeight`，使操作系统阻止窗口缩小到可用范围以下。
- 设置 `prefWidth`/`prefHeight`，使舞台以舒适的默认尺寸打开。
- 除非设计需要固定的最大值（例如对话框），否则避免设置 `maxWidth`/`maxHeight`。

## AnchorPane 约束

`AnchorPane` 通过锚定相对的两个边缘，让单个控件拉伸以填满可用空间。同时锚定左右两边的控件会水平拉伸；同时锚定上下两边的控件会垂直拉伸。

| 约束 | 效果 |
|-----------|--------|
| `AnchorPane.leftAnchor` | 固定左边缘；控件向右增长 |
| `AnchorPane.rightAnchor` | 固定右边缘；控件向左增长 |
| `AnchorPane.topAnchor` | 固定上边缘 |
| `AnchorPane.bottomAnchor` | 固定下边缘 |

```xml
<AnchorPane>
    <TableView fx:id="table" AnchorPane.leftAnchor="16.0"
               AnchorPane.rightAnchor="16.0"
               AnchorPane.topAnchor="16.0"
               AnchorPane.bottomAnchor="16.0"/>
</AnchorPane>
```

四个边使用统一的 `16.0` 边距可创建一致的内容内边距，同时让表格填满窗口。只需设置你需要的锚点：固定一个边缘可使控件在该侧保持固定，另一侧保持自由。

## BorderPane 自动调整大小行为

`BorderPane` 将窗口划分为五个区域，并带有确定性的调整大小规则。

| 区域 | 调整大小行为 | 典型内容 |
|--------|-----------------|-----------------|
| `center` | 双向增长以填满剩余空间 | 表格、编辑器、图表 |
| `top` | 固定高度，全宽 | MenuBar、ToolBar |
| `bottom` | 固定高度，全宽 | StatusBar |
| `left` | 固定宽度，全高 | 导航侧边栏 |
| `right` | 固定宽度，全高 | 详情 / 检查器面板 |

放置在 `top`/`bottom` 中的子元素应设置显式的 `prefHeight`；`left`/`right` 中的子元素应设置显式的 `prefWidth`。center 子元素不得设置固定尺寸，以便吸收增长。

## SplitPane 可调整面板

`SplitPane` 通过可拖动的分隔条在两个或多个面板之间划分空间。

| 属性 | 用途 |
|-----------|---------|
| `setResizable(true/false)` | 允许/禁止面板随窗口调整大小 |
| `dividerPositions` | 每个分隔条的初始位置（0.0–1.0） |
| `SplitPane.setDividerPosition()` | 在运行时更新 |

```xml
<SplitPane fx:id="split" dividerPositions="0.3" orientation="HORIZONTAL">
    <items>
        <ListView fx:id="navList" minWidth="180.0"/>
        <BorderPane fx:id="detail"/>
    </items>
</SplitPane>
```

在主导面板上使用 `minWidth`，使其永不折叠到可用宽度以下。设置 `dividerPositions`，使主从比例在默认窗口尺寸下合理。

## 窗口调整大小监听器模式

对于仅靠约束无法表达的架构性自适应，可向场景的宽度属性附加一个监听器，并在断点处切换布局。

```java
scene.widthProperty().addListener((obs, oldVal, newVal) -> {
    double width = newVal.doubleValue();
    if (width < 600) {
        applyCompactLayout();   // hide sidebar, stack toolbar
    } else if (width < 1024) {
        applyMediumLayout();    // collapsed sidebar, full toolbar
    } else {
        applyLargeLayout();     // expanded sidebar, multi-column
    }
});
```

最佳实践：
- 保持监听器轻量——切换可见性或交换 managed/unmanaged 状态，不要重建场景图。
- 结合 `setManaged(false)` 与 `setVisible(false)`，将节点完全从布局计算中移除。
- 如果逻辑代价高昂，可对快速调整大小事件进行防抖。

## 响应式断点

采用三个断点，与常见 Web 实践保持一致，以像素表示。

| 断点 | 宽度范围 | 布局意图 |
|-----------|-------------|---------------|
| 紧凑 | < 600 px | 单列，隐藏侧边栏，堆叠工具栏 |
| 中等 | 600–1024 px | 折叠侧边栏（仅图标），单内容列 |
| 宽屏 | > 1024 px | 展开侧边栏，多列仪表盘，宽表格 |

将每个断点映射到一个调整场景图的 Java 方法（参见上述监听器模式）。

## 常见响应式模式

### 侧边栏折叠
在紧凑宽度下，隐藏或折叠左侧导航为仅图标的窄条。

```java
void applyCompactLayout() {
    navSidebar.setManaged(false);
    navSidebar.setVisible(false);
    toolbar.setWrapText(true);
}
```

### 工具栏换行
允许 `ToolBar` 换行其项目，而非溢出屏幕。由于没有内置换行，变通方案是将项目拆分为 `VBox` 中的多行 `ToolBar`，并在断点处切换其可见性。

### 表格列隐藏
在窄窗口下隐藏低优先级列，以保持主要列可读。

```java
void applyCompactLayout() {
    emailColumn.setVisible(false);
    phoneColumn.setVisible(false);
}
void applyLargeLayout() {
    emailColumn.setVisible(true);
    phoneColumn.setVisible(true);
}
```

### 自适应表单布局
在宽窗口下，将标签和字段并排放置在 `GridPane`（两列）中。在紧凑窗口下，切换到标签位于字段上方的单列 `VBox`。实现方式是切换承载字段的父容器，或更改 `GridPane` 的列约束。

## 响应式校验清单

| # | 检查项 |
|---|-------|
| 1 | 根元素声明 `minWidth` 和 `minHeight` |
| 2 | 根元素声明 `prefWidth` 和 `prefHeight` |
| 3 | BorderPane 的 center 区域没有固定尺寸 |
| 4 | 拉伸控件锚定在相对的边缘上 |
| 5 | SplitPane 面板具有防止折叠的 `minWidth` |
| 6 | 场景宽度监听器覆盖全部三个断点 |
| 7 | 隐藏节点同时使用 `setManaged(false)` 和 `setVisible(false)` |
| 8 | 本应增长的内容没有硬编码像素宽度 |
