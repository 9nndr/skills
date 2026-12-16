# Ikonli 图标库管理

本文档定义了如何在 JavaFX 应用中选择、配置和应用 Ikonli 图标字体。内容包括库概览、图标包对比、Maven 配置、字面量格式、映射流程、FXML 与 Java 中的用法、尺寸与着色、图标配置 JSON 结构，以及常用映射参考表。

## Ikonli 概览

Ikonli 是 Kordamp 出品的 JavaFX 图标库，通过字体字形渲染矢量图标。它提供 `FontIcon` 控件，行为类似 `Label`，但只从内置图标字体中绘制单个字形。由于图标基于字体，因此在任何尺寸下都能清晰缩放，并可通过 CSS 继承颜色，无需任何图片资源。

### 工作原理
1. 图标字体（`.ttf`）被打包在图标包 JAR 中。
2. 每个字形对应一个 Unicode 码点（例如 `\ue14d`）。
3. `FontIcon` 接收一个图标字面量（`prefix-name`），并将其解析为正确的字形和字体。
4. 尺寸和颜色通过 CSS 属性（`-fx-icon-size`、`-fx-icon-color`）控制。

## 图标包对比

为保持视觉一致性，每个项目应只选择一个图标包。混用多个包会产生不一致的笔画粗细和样式。

| 图标包 | Maven 构件 | 前缀 | 样式 | 覆盖范围 | 最适合场景 |
|------|----------------|--------|-------|----------|----------|
| Material Design | `ikonli-materialdesign-pack` | `mdal-`（Material Design）/ `mdi-` | 实心 + 描边，现代风格 | 4000+ 个图标 | 通用桌面应用、Material 风格界面 |
| Font Awesome | `ikonli-fontawesome-pack` | `fa-`（实心）/ `far-`（常规） | 实心 + 常规，广泛认可 | 1500+ 个图标 | 面向 Web 习惯的界面、覆盖面广 |
| Feather | `ikonli-feather-pack` | `fi-` | 极简线条图标，1px 笔画 | 280+ 个图标 | 简洁、轻量的仪表盘 |
| Bootstrap Icons | `ikonli-bootstrapicons-pack` | `bi-` | Bootstrap 图标集，均衡 | 1800+ 个图标 | Bootstrap 风格的应用 |

选择建议：功能全面的桌面应用优先选用 Material Design；极简设计选用 Feather；当用户期望 Web 常见图标时选用 Font Awesome；Bootstrap 主题界面选用 Bootstrap。

## Maven 依赖配置

添加核心 `ikonli-javafx` 模块，外加恰好一个图标包。两者的版本均使用 **12.3.1**。

```xml
<!-- Core JavaFX integration -->
<dependency>
    <groupId>org.kordamp.ikonli</groupId>
    <artifactId>ikonli-javafx</artifactId>
    <version>12.3.1</version>
</dependency>

<!-- Icon pack: choose one -->
<dependency>
    <groupId>org.kordamp.ikonli</groupId>
    <artifactId>ikonli-materialdesign-pack</artifactId>
    <version>12.3.1</version>
</dependency>
```

一旦图标包 JAR 位于类路径上，字体便会自动加载，无需手动调用 `Font.loadFont()`。

## 图标字面量格式

图标字面量的格式为 `prefix-name`，其中 `prefix` 标识图标包，`name` 是图标标识符，使用下划线表示空格。

| 图标包 | 字面量示例 | Unicode 码 |
|------|----------------|--------------|
| Material Design | `mdal-save` | `\ue161` |
| Font Awesome 实心 | `fa-save` | `\uf0c7` |
| Font Awesome 常规 | `far-save` | `\uf0c7` |
| Feather | `fi-save` | `\ue8a0` |
| Bootstrap | `bi-save` | `\uf1a1` |

字面量是唯一事实来源——FXML、Java 和 JSON 均引用它。

## 图标映射流程

1. **枚举 UI 元素**：遍历 FXML 原型，列出每个需要图标的元素（菜单项、工具栏按钮、标签页图标、列表单元格）。
2. **选择图标**：针对每个元素，从所选图标包的目录中挑选与操作最匹配的图标名称。
3. **映射到 FontIcon**：为每个元素记录其字面量及对应的 Unicode 码。
4. **生成配置**：将完整映射输出到 `design/icons/icon-config.json`。
5. **在 FXML/Java 中应用**：插入 `<FontIcon>` 元素，或构造 `new FontIcon(literal)`。

## FXML 中的 FontIcon 用法

```xml
<?import org.kordamp.ikonli.javafx.FontIcon?>
<?import org.kordamp.ikonli.materialdesign.MaterialDesignAL?>

<MenuItem fx:id="saveMenuItem" text="Save">
    <graphic>
        <FontIcon iconLiteral="mdal-save" iconSize="16"/>
    </graphic>
</MenuItem>

<Button fx:id="deleteButton" text="Delete">
    <graphic>
        <FontIcon iconLiteral="mdal-delete" iconSize="18"/>
    </graphic>
</Button>
```

## Java 中的 FontIcon 用法

```java
import org.kordamp.ikonli.javafx.FontIcon;

FontIcon saveIcon = new FontIcon("mdal-save");
saveIcon.setIconSize(16);

Button saveButton = new Button("Save", saveIcon);

// Icon-only button
FontIcon deleteIcon = new FontIcon("mdal-delete");
deleteIcon.setIconSize(18);
Button deleteButton = new Button("", deleteIcon);
deleteButton.setAccessibleText("Delete");
```

## 图标尺寸与着色

图标尺寸和颜色通过 `FontIcon` 专属的 CSS 属性以及标准文本填充（text-fill）控制。

| 属性 | 用途 | 示例 |
|----------|---------|---------|
| `-fx-icon-size` | 字形像素尺寸 | `-fx-icon-size: 18px;` |
| `-fx-icon-color` | 字形颜色 | `-fx-icon-color: -fx-text-primary;` |

```css
.menu-item > .graphic {
    -fx-icon-size: 16px;
    -fx-icon-color: -fx-text-secondary;
}
.button-primary > .graphic {
    -fx-icon-size: 18px;
    -fx-icon-color: -fx-text-on-primary;
}
.button-danger:hover > .graphic {
    -fx-icon-color: -fx-text-on-primary;
}
```

## 图标配置 JSON 格式

图标映射会持久化到 `design/icons/icon-config.json`，以便 `javafx-developer` 自动接线图标。该结构列出每个 UI 元素、其字面量及 Unicode 码。

```json
{
  "library": "ikonli-materialdesign-pack",
  "version": "12.3.1",
  "prefix": "mdal-",
  "elements": [
    { "ui_element": "newMenuItem", "icon_literal": "mdal-content_copy", "icon_code": "ue14d", "category": "file" },
    { "ui_element": "openMenuItem", "icon_literal": "mdal-folder_open", "icon_code": "ue2c8", "category": "file" },
    { "ui_element": "saveButton", "icon_literal": "mdal-save", "icon_code": "ue161", "category": "file" },
    { "ui_element": "deleteButton", "icon_literal": "mdal-delete", "icon_code": "ue872", "category": "edit" }
  ]
}
```

字段说明：`library` 和 `version` 与 Maven 坐标一致；`prefix` 是图标包前缀；每条记录的 `ui_element` 与 FXML 中的某个 `fx:id` 对应；`icon_literal` 是用于 `<FontIcon>` 的值；`icon_code` 是用于校验的 Unicode 字形；`category` 用于对图标分组以便文档化。

## 常用图标映射表

以下字面量使用 Material Design（`mdal-`）图标包。若选择其他图标包，请替换为相应的前缀。

### 文件操作
| UI 元素 | 图标字面量 | Unicode | 含义 |
|-----------|--------------|---------|---------|
| newMenuItem | `mdal-content_copy` | `ue14d` | 新建文件 |
| openMenuItem | `mdal-folder_open` | `ue2c8` | 打开文件 |
| saveMenuItem / saveButton | `mdal-save` | `ue161` | 保存 |
| closeMenuItem | `mdal-close` | `ue5cd` | 关闭 |
| printMenuItem | `mdal-print` | `ue8ad` | 打印 |
| exportMenuItem | `mdal-file_download` | `ue2c6` | 导出 |

### 编辑操作
| UI 元素 | 图标字面量 | Unicode | 含义 |
|-----------|--------------|---------|---------|
| undoMenuItem | `mdal-undo` | `ue166` | 撤销 |
| redoMenuItem | `mdal-redo` | `ue15a` | 重做 |
| cutMenuItem | `mdal-content_cut` | `ue14e` | 剪切 |
| copyMenuItem | `mdal-content_copy` | `ue14d` | 复制 |
| pasteMenuItem | `mdal-content_paste` | `ue14f` | 粘贴 |
| deleteButton | `mdal-delete` | `ue872` | 删除 |
| editButton | `mdal-edit` | `ue254` | 编辑 |
| findMenuItem | `mdal-search` | `ue8b6` | 查找 |

### 导航
| UI 元素 | 图标字面量 | Unicode | 含义 |
|-----------|--------------|---------|---------|
| backButton | `mdal-arrow_back` | `ue5cb` | 后退 |
| forwardButton | `mdal-arrow_forward` | `ue5cb` | 前进 |
| homeButton | `mdal-home` | `ue88a` | 主页 |
| refreshButton | `mdal-refresh` | `ue5d5` | 刷新 |
| upButton | `mdal-arrow_upward` | `ue5d8` | 向上 |

### 视图
| UI 元素 | 图标字面量 | Unicode | 含义 |
|-----------|--------------|---------|---------|
| zoomInButton | `mdal-zoom_in` | `ue8ff` | 放大 |
| zoomOutButton | `mdal-zoom_out` | `ue900` | 缩小 |
| fullscreenButton | `mdal-fullscreen` | `ue5d0` | 全屏 |
| fullscreenExitButton | `mdal-fullscreen_exit` | `ue5d1` | 退出全屏 |
| settingsMenuItem | `mdal-settings` | `ue8b8` | 设置 |
| helpMenuItem | `mdal-help` | `ue887` | 帮助 |

务必对照所选图标包版本的官方 Ikonli 图标目录校验字面量，因为不同版本之间码点可能发生变化。
