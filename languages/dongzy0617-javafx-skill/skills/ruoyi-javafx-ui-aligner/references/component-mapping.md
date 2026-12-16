# Vue 组件 → JavaFX 控件映射表

本文件给出 `ruoyi-ui`（Vue + Element UI）组件到 `ruoyi-javafx` 控件的映射，以及每个映射的视觉对齐要点。对齐时先按此表找到对应物，再按 `alignment-dimensions.md` 逐维度核对。

## 映射总表

| Element 组件 | ruoyi-ui 典型位置 | JavaFX 控件 | ruoyi-javafx 典型位置 | 备注 |
|-------------|------------------|-------------|----------------------|------|
| `el-table` | `views/system/*/index.vue` | `TableView` | `pages/system/*.fxml` + `*ManagementController` | 列宽/行高/cell 样式见 project_memory |
| `el-table-column` | 同上 | `TableColumn` | 同上 | CONSTRAINED_RESIZE_POLICY + minWidth |
| `el-table` 操作列按钮 | `el-button` 文本型 | `Button` 文本链接样式 | `ActionTableCell` | 修改蓝/删除红/重置密码橙 |
| `el-table` 选择列 | `type="selection"` | `CheckBox` + `SimpleBooleanProperty` | checkbox 列 | 仅 checkbox 点击选中 |
| `el-table` 状态列 | `el-switch` in cell | `Switch` + `StatusSwitchTableCell` | `control/Switch.java` | 见 Switch 专项 |
| `el-button` | 顶部工具栏/表单 | `Button` | FXML | 主/次/危险/文字四型对齐 |
| `el-input` | 搜索框/表单 | `TextField` | FXML | placeholder 对齐 |
| `el-input` textarea | 表单备注 | `TextArea` | FXML | |
| `el-select` | 表单/筛选 | `ComboBox` | FXML | 下拉项样式对齐 |
| `el-tree` | 菜单/部门 | `TreeView` | `MenuTreeCell`/`DeptTreeManager` | TreeCell.updateItem 复用节点 |
| `el-form` / `el-form-item` | 弹窗表单 | `GridPane` + `Label` | `*FormDialog` | label 右对齐/必填星号 |
| `el-dialog` | 新增/编辑弹窗 | `Stage`+`Dialog` 或嵌套窗 | `*FormDialog` | 标题/关闭按钮/圆角阴影 |
| `el-pagination` | 列表底部 | 自定义 `Pagination` 或 HBox | 列表页 | 页码/每页条数/总数对齐 |
| `el-switch` | 状态切换 | `Switch`（自定义） | `control/Switch.java` | 见 Switch 专项 |
| `el-checkbox` | 多选 | `CheckBox` | FXML | |
| `el-radio` / `el-radio-group` | 单选 | `RadioButton` + `ToggleGroup` | FXML | |
| `el-tag` | 状态标签/角色标签 | `Label` + styleClass | FXML | 背景色/圆角/字号 |
| `el-tooltip` | 悬浮提示 | `Tooltip` | FXML/代码 | |
| `el-dropdown` | 用户菜单/操作菜单 | `DropdownMenuUtil` | `util/DropdownMenuUtil.java` | |
| `el-breadcrumb` | 面包屑 | 自定义面包屑 | `router/BreadcrumbResolver` | |
| `el-menu` / 侧边栏 | 左侧菜单 | `TreeView` + `SidebarController` | `sidebar.fxml` | 折叠/图标/高亮 |
| `el-card` | dashboard 卡片 | `Pane`/`TitledPane` + styleClass | `dashboard.fxml` | 阴影/圆角 |
| `el-tabs` / `el-tab-pane` | 标签页 | `TabPane` 或 tags-view | `tags-view.fxml` | 标签栏样式见 project_memory |
| `el-date-picker` | 日期选择 | `DatePicker` | FXML | |
| `el-image` | 头像/图片 | `ImageView` | FXML | |
| `el-badge` | 角标 | `Label` 叠加 | 自定义 | |
| `el-alert` | 提示条 | `Alert` 或 `ToastUtil` | `util/ToastUtil.java` | Toast 风格见 project_memory |
| `el-message` (ElMessage) | 全局提示 | `ToastUtil` | `util/ToastUtil.java` | ElMessage 风格见 project_memory |
| `el-loading` | 加载遮罩 | `ProgressIndicator` 叠加 | 自定义 | |
| `el-scrollbar` | 滚动容器 | `ScrollPane` | FXML | 滚动条样式见 project_memory |
| `el-empty` | 空状态 | `Label`/`StackPane` 占位 | 自定义 | |
| `el-cascader` | 级联选择 | 自定义（无原生） | 自定义 | 需变通实现 |
| `el-upload` | 文件上传 | 自定义 | 自定义 | |
| `el-steps` | 步骤条 | 自定义 | 自定义 | |
| `el-collapse` | 折叠面板 | `TitledPane`/`Accordion` | FXML | |
| `el-divider` | 分割线 | `Separator` | FXML | |
| `el-progress` | 进度条 | `ProgressBar`/`ProgressIndicator` | FXML | |
| `el-switch` 主题切换 | 主题 | `ThemeUtil` | `util/ThemeUtil.java` | |

## 专项对齐要点

### el-table → TableView

- **列宽**：`CONSTRAINED_RESIZE_POLICY` + 按 `prefWidth` 比例 + `minWidth` 保底（操作列 minWidth 220、电话列 120、创建时间 120 等，见 project_memory）。
- **行高/cell**：cell 居中、padding 12 10、字号 14；表头居中、padding 0 10。
- **hover**：行 hover 背景 `#f5f7fa`。
- **选择**：仅 checkbox 列点击选中（`setRowFactory` 消费鼠标事件）；修改/删除按钮随 `viewModel.getSelectedIds()` 启用。
- **状态列**：用 `StatusSwitchTableCell`，`'0'` 为启用。
- **操作列**：文本链接样式，修改蓝/删除红/重置密码橙，14px、6px 间距、2 4 padding。
- **容器**：无边框无圆角、filler 与表头背景一致、移除聚焦边框。

### el-switch → Switch（自定义控件）

- 实现：`com.ruoyi.javafx.control.Switch`，cell 用 `StatusSwitchTableCell`。
- 布局：`Pane` + `Region` 绝对定位（**不可**用 StackPane+Label，会导致偏移）。
- 动画：knob 200ms 平滑滑动。
- 交互：点击不触发行选中；切换前弹确认框；成功无需手动确认。
- 状态码：`'0'` 为启用。

### el-message (ElMessage) → ToastUtil

- 容器：嵌入主窗口 `StackPane`（mainRootContainer），**不可**用独立 Stage。
- 位置：顶部居中；尺寸严格内容自适应，最大宽 400px；`mouseTransparent(true)`。
- 样式：ElMessage 风格——浅底、3px 主题色左边框、圆角、阴影；左边框色 success `#67c23a`/error `#f56c6c`/warning orange/info gray；padding 8 14 8 12；图标+文字紧凑布局。
- 行为：2s 自动淡出。

### el-dialog → FormDialog

- 标题栏、关闭按钮（×）、圆角、阴影对齐。
- 表单用 `GridPane`，label 右对齐，必填项星号。
- 底部按钮区（取消/确定）右对齐。

### 侧边栏 el-menu → Sidebar

- 折叠/展开行为；菜单图标来自 `assets/icons/svg`；选中项高亮（背景色 + 左边框或文字色）。
- 子菜单展开箭头来自 `tree-svg/arrow-down.svg`、`arrow-up.svg`。

### 标签栏 tags-view → TagsView

- 标签样式（圆角、padding、关闭按钮）、选中态、hover 态对齐。
- 横向滚动行为。

## 无直接对应的处理

当 Element 组件在 JavaFX 无原生对应（如 `el-cascader`、`el-steps`、`el-upload`、富文本 `Editor`）：

1. **不得跳过**：必须用自定义控件/Canvas/VBox 组合变通实现，达到相同视觉与交互。
2. **记录策略**：在对齐报告"实现策略"栏说明用了什么 JavaFX 组合复现。
3. **复用**：若 `ruoyi-javafx` 已有类似自定义实现（如 `DropdownMenuUtil`、`TreeDisclosureHelper`），优先复用而非重造。

## 图标映射

`ruoyi-ui/src/assets/icons/svg/` 与 `ruoyi-javafx/src/main/resources/assets/icons/svg/` 图标集**已同名同步**（见两目录文件名一致）。对齐时：

- 同名图标直接复用，无需重新生成。
- 颜色跟随 `-fx-text-fill`/`currentColor`，状态色随场景。
- 新增图标需同时加入两边并保持同名。
