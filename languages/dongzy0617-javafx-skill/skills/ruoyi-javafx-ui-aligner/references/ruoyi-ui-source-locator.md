# ruoyi-ui 源码定位指引

本文件指导如何在 `ruoyi-ui/src/` 中按"目标"定位对应的基准源码，并映射到 `ruoyi-javafx` 的对应实现。Step 1 必须据此实际读取文件。

## 目录速查

| 目标类型 | ruoyi-ui 路径 | ruoyi-javafx 对应 |
|---------|--------------|-------------------|
| 业务页面 | `views/<模块>/<功能>/index.vue` | `resources/fxml/pages/<模块>/<功能>.fxml` + `controller/page/<...>Controller.java` |
| 仪表盘 | `views/dashboard/*.vue`、`views/index.vue` | `resources/fxml/pages/dashboard.fxml` + `DashboardController` |
| 登录/注册 | `views/login.vue`、`views/register.vue` | `resources/fxml/login.fxml`/`register.fxml` + `LoginController`/`RegisterController` |
| 整体布局 | `layout/index.vue` + `layout/components/*` | `resources/fxml/main.fxml` + `MainController` |
| 顶栏 Navbar | `layout/components/Navbar.vue` | `resources/fxml/navbar.fxml` + `NavbarController` |
| 侧边栏 | `layout/components/Sidebar/*` | `resources/fxml/sidebar.fxml` + `SidebarController` |
| 标签栏 | `layout/components/TagsView/*` | `resources/fxml/tags-view.fxml` + `TagsViewController` |
| 内容区 | `layout/components/AppMain.vue` | main.fxml 内容容器 |
| 设置面板 | `layout/components/Settings/index.vue` | `resources/fxml/layout-settings.fxml` + `LayoutSettingsController` |
| 通用组件 | `components/<Name>/index.vue` | `ruoyi-javafx` 对应自定义控件/util |
| 分页 | `components/Pagination/index.vue` | 列表页底部自定义分页 |
| 右侧工具栏 | `components/RightToolbar/index.vue` | 列表页工具区 |
| 面包屑 | `components/Breadcrumb/index.vue` | `router/BreadcrumbResolver` |
| 图标选择 | `components/IconSelect/index.vue` | 菜单表单图标选择 |
| 全屏 | `components/Screenfull/index.vue` | Navbar 全屏按钮 |
| 设计变量 | `assets/styles/variables.scss` | `resources/css/light.css` 的 `.root` |
| Element 变量 | `assets/styles/element-variables.scss` | `resources/css/light.css` 的 `.root` |
| Element 覆写 | `assets/styles/element-ui.scss` | `resources/css/light.css`/`main.css` |
| 按钮样式 | `assets/styles/btn.scss` | `resources/css/light.css` 按钮 |
| 侧边栏样式 | `assets/styles/sidebar.scss` | `resources/css/light.css`/`main.css` sidebar |
| 全局工具类 | `assets/styles/ruoyi.scss`、`index.scss` | `resources/css/main.css` |
| 过渡动画 | `assets/styles/transition.scss` | JavaFX Transition 代码 |
| 图标资源 | `assets/icons/svg/*.svg` | `resources/assets/icons/svg/*.svg`（同名） |
| 图标注册 | `assets/icons/index.js` | `util/IconUtil.java` |
| API 接口 | `api/<模块>/*.js` | `retrofit/api/Sys*Api.java` |

## 页面定位细则

业务页面在 `ruoyi-ui/src/views/` 下，结构与 `ruoyi-javafx` 的 `pages` 基本对应：

| ruoyi-ui 页面 | ruoyi-javafx 对应 |
|--------------|-------------------|
| `views/system/user/index.vue` | `fxml/pages/system/user.fxml` + `UserManagementController` |
| `views/system/role/index.vue` | `fxml/pages/system/role.fxml` + `RoleManagementController` |
| `views/system/menu/index.vue` | `fxml/pages/system/menu.fxml` + `MenuManagementController` |
| `views/system/dept/index.vue` | （待实现，参照 dept） |
| `views/system/config/index.vue` | （待实现） |
| `views/system/dict/index.vue` | （待实现） |
| `views/system/post/index.vue` | （待实现） |
| `views/dashboard/index.vue`（或 `views/index.vue`） | `fxml/pages/dashboard.fxml` |

> 对齐"待实现"页面时，基准源码照常读 `ruoyi-ui` 对应 `index.vue`，JavaFX 侧暂无实现则在对齐报告中标注"新建"。

## 样式定位细则

样式是颜色/字号/间距等维度的基准源头，按以下顺序查找：

1. **`assets/styles/variables.scss`** —— 项目设计变量源头（primary 色、字号、间距、边框色等）。**对齐颜色/字号/间距时必读**。
2. **`assets/styles/element-variables.scss`** —— Element UI 主题变量覆盖（`$--color-primary`、`$--border-radius-*`、`$--font-size-*` 等）。
3. **`assets/styles/element-ui.scss`** —— 对 Element 组件的样式覆写（如 `.el-table` 的 padding、hover 色）。
4. **`assets/styles/btn.scss`** —— 按钮工具类（`.btn-preview`/`.btn-add`/`.btn-edit` 等，决定操作按钮配色）。
5. **`assets/styles/sidebar.scss`** —— 侧边栏样式。
6. **`assets/styles/ruoyi.scss`** —— 全局工具类与项目自定义样式。
7. **`assets/styles/transition.scss`** —— 过渡动画名与时长。
8. **组件 `<style scoped>`** —— 单组件内联样式，常含该组件特有的间距/色值。

## 图标定位细则

- 图标名 = `assets/icons/svg/<name>.svg` 的文件名（不含扩展名）。
- `.vue` 中 `<svg-icon icon-class="user" />` 即引用 `user.svg`。
- `ruoyi-javafx` 在 `resources/assets/icons/svg/` 已有同名副本，对齐时确认同名存在即可。
- 树形/UI 操作类图标分别在 `assets/icons/tree-svg/`、`assets/icons/ui-svg/`。

## 定位工作流

1. 从用户描述识别"目标"（如"用户管理页的表格行 hover"）。
2. 按本表定位 `ruoyi-ui` 文件：`views/system/user/index.vue`（页面）+ `assets/styles/element-ui.scss`（`.el-table` hover）+ `assets/styles/variables.scss`（hover 色变量）。
3. 实际读取这些文件，提取基准值。
4. 按"ruoyi-javafx 对应"列定位当前实现文件并读取。
5. 进入 Step 2 输出确认清单。
