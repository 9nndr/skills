# 一致性维度清单

本文件定义"完全一样"的判定维度。对齐时逐维度比对 `ruoyi-ui` 基准值与 `ruoyi-javafx` 当前值，每个维度都要做到"提取基准 → 复现 → 核对"闭环。

## 维度总览

| 维度 | ruoyi-ui 基准来源 | JavaFX 落点 | 关键约束 |
|------|------------------|-------------|----------|
| 颜色 | `assets/styles/variables.scss`、`element-variables.scss`、组件内联 `style`/`scoped style` | `resources/css/light.css` 的 `.root` 变量 | 禁止硬编码；变量名不得与 JavaFX 内置属性冲突 |
| 字号字重 | `variables.scss` 的 `$font-size-*`、Element 默认值 | CSS `-fx-font-size`/`-fx-font-weight` | 正文 13px、标题分级一致 |
| 间距 padding/margin | `variables.scss` 的 `$spacing-*`、组件 `padding`/`margin` | FXML `padding` 属性、CSS `-fx-padding` | 表格 cell 12 10、操作按钮 2 4 6 等（见 project_memory） |
| 圆角 | `element-variables.scss` 的 `$--border-radius-*` | CSS `-fx-background-radius` | 按钮 4、卡片 8 等 |
| 阴影 | `element-ui.scss` 的 `box-shadow` | CSS `-fx-effect: dropshadow(...)` | dialog/card 阴影方向与模糊半径一致 |
| 边框 | `variables.scss` 的 `$--border-color-*`、组件 `border` | CSS `-fx-border-color`/`-fx-border-width` | 表格容器无边框无圆角 |
| 图标 | `assets/icons/svg/*.svg` + `components/SvgIcon` | `resources/assets/icons/svg/*.svg`（同名复用） | 图标必须同名同源，颜色跟随当前色 |
| 文案 | `.vue` 模板内的中文文案、`placeholder`、按钮文字 | FXML `text`、Java 代码字符串 | 中英文案、空格、标点一致 |
| 交互行为 | `.vue` 的 `@click`/`@change`/`disabled`/`loading`、Element 组件默认行为 | Java 事件处理器、`setDisable`、加载态节点 | Switch 改状态前弹确认框；Toast 自动消失等 |
| 动画 | `transition.scss`、组件 `transition`、CSS `transition` | JavaFX `Transition`/`Timeline`、CSS 过渡 | Switch 200ms 滑动；Toast 淡出 |
| 响应式 | `mixin.scss` 媒体查询、`vue.config.js`、布局 `flex`/`grid` | FXML 容器策略、`minWidth`/`prefWidth`、`CONSTRAINED_RESIZE_POLICY` | 表格列宽自适应规则见 project_memory |

## 逐维度指引

### 1. 颜色

**提取基准值**：先读 `ruoyi-ui/src/assets/styles/variables.scss` 与 `element-variables.scss` 拿到变量定义（如 `$--color-primary: #409eff`）；再读目标组件的 `<style>` 块，确认它用的是变量还是内联色值；记录四态：default / hover / active / disabled。

**在 JavaFX 复现**：在 `resources/css/light.css` 的 `.root` 里定义同名语义变量（如 `-ruoyi-primary`、`-ruoyi-primary-hover`、`-ruoyi-primary-disabled`），组件样式引用变量。**禁止在组件选择器里写死十六进制色值**。

**核对**：四态色值逐一对齐；半透明叠加（如 hover 用 `rgba`）在 JavaFX 用 `-fx-background-color: rgba(...)` 或调整 opacity 复现。

### 2. 字号字重

**提取**：`variables.scss` 的 `$font-size-base`（通常 14px）、`$font-size-small`（13px）、`$font-size-large`；标题用 Element 的 `h1`~`h6` 或 `font-weight: 600`。

**复现**：JavaFX CSS `-fx-font-size`、`-fx-font-weight`。project_memory 已规定表格 cell 14px、操作按钮 14px、表头 14px。

### 3. 间距 padding/margin

**提取**：组件 `<style>` 的 `padding`/`margin`；`variables.scss` 的 `$spacing-*`。

**复现**：FXML 用 `padding="8 14 8 12"`（上 右 下 左）；CSS 用 `-fx-padding: 8 14 8 12`。project_memory 已规定大量间距值（Toast 8 14 8 12、操作按钮 2 4 6、表格 cell 12 10、表头 0 10 等），优先遵循。

### 4. 圆角

**提取**：`element-variables.scss` 的 `$--border-radius-base`(4)、`$--border-radius-small`(2)、`$--border-radius-medium`(6)。

**复现**：`-fx-background-radius`（注意 JavaFX 背景半径与边框半径要同时设）。project_memory 规定表格容器**无圆角**。

### 5. 阴影

**提取**：`element-ui.scss` 里 dialog/popover/dropdown 的 `box-shadow`（如 `0 2px 12px 0 rgba(0,0,0,.1)`）。

**复现**：`-fx-effect: dropshadow(gaussian, rgba(0,0,0,0.1), 12, 0, 0, 2)`。方向、模糊半径、偏移、透明度四个参数逐一对齐。

### 6. 边框

**提取**：`variables.scss` 的 `$--border-color-base`(`#dcdfe6`)、`$--border-color-light`(`#e4e7ed`)；组件 `border` 写法。

**复现**：`-fx-border-color`、`-fx-border-width`、`-fx-border-insets`。project_memory 规定表格容器**无边框**、表格 filler 与表头背景一致、聚焦边框移除。

### 7. 图标

**提取**：`.vue` 里 `<svg-icon icon-class="xxx" />` 的 `icon-class`；对应 `assets/icons/svg/xxx.svg`。

**复现**：`ruoyi-javafx` 已在 `resources/assets/icons/svg/` 复制了同名 svg（见目录，二者图标集一致）。通过 `IconUtil` 加载。**颜色**跟随 `currentColor`/`-fx-text-fill`，状态色（primary/success/danger）要随场景切换。

### 8. 文案

**提取**：`.vue` 模板字面量、`placeholder`、`el-button` 文字、`el-form-item label`、弹窗标题。

**复现**：FXML `text`、Java 字符串。中英文案、空格、标点全角/半角必须一致（如"修改" vs "修 改"）。

### 9. 交互行为

**提取**：`.vue` 的 `@click`/`@change`/`@input`、`:disabled`、`v-loading`、Element 组件默认交互（如 `el-switch` 切换前可弹确认、`el-select` 下拉、`el-table` 行 hover 高亮 `#f5f7fa`）。

**复现**：Java 事件处理器；`setDisable(true)`；加载态用 `ProgressIndicator` 叠加。project_memory 已规定：行 hover `#f5f7fa`、仅 checkbox 列点击选中、修改/删除按钮随选中态启用、Switch 切换前确认框等。

### 10. 动画

**提取**：`transition.scss`、组件 `transition` 属性、CSS `transition: all .3s`。

**复现**：JavaFX `FadeTransition`/`TranslateTransition`/`Timeline`；CSS 不支持过渡时用代码动画。project_memory 规定 Switch 200ms 滑动、Toast 2s 自动淡出。

### 11. 响应式

**提取**：`mixin.scss` 媒体查询、布局容器的 `flex`/`grid`、`vue.config.js` 的相关配置；侧边栏折叠、表格横向滚动等行为。

**复现**：FXML 容器策略（`BorderPane` 自动伸缩、`SplitPane`、`AnchorPane` 约束）；列宽 `CONSTRAINED_RESIZE_POLICY` + `minWidth` 保底；窗口太窄出横向滚动条。project_memory 已规定表格列宽自适应、`prefWidth`/`minWidth` 数值、主窗口 `StackPane` 切换用 `setRoot` 不闪烁。

## 提取基准值的标准工作流

1. 打开目标 `.vue`，定位目标元素的 `class` 与 `<style>` 块。
2. 若 `class` 是 Element 内置（如 `el-button--primary`），查 `element-variables.scss` 与 `element-ui.scss` 得到具体值。
3. 若 `class` 是项目自定义，查 `variables.scss`/`ruoyi.scss`/`sidebar.scss`/`btn.scss`。
4. 记录四态值与响应式断点。
5. 与 `ruoyi-javafx` 当前值比对，填入差异表。

## 复现完成核对清单

- [ ] 所有色值走 CSS 变量，无硬编码十六进制
- [ ] 四态（default/hover/active/disabled）齐全
- [ ] 间距/圆角/阴影/边框逐项对齐
- [ ] 图标同名同源，状态色随场景
- [ ] 文案逐字一致
- [ ] 交互行为（确认框/加载态/hover/选中）一致
- [ ] 动画时长与缓动一致
- [ ] 响应式行为一致
- [ ] CSS 变量名不与 JavaFX 内置属性冲突
- [ ] CSS 文件无 UTF-8 BOM
