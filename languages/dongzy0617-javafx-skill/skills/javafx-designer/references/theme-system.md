# CSS 主题设计系统

本文档定义了用于生成 JavaFX CSS 主题的设计令牌（design-token）系统和组件样式模式。内容包括颜色调色板、CSS 变量命名、排版、间距、圆角、组件模式，以及浅色/深色主题生成规则。

## 颜色调色板定义

调色板由品牌色、表面色、文本色、边框色和语义色组成。每个令牌都有一个基础值以及派生的变体。

### 品牌色
| 令牌 | 用途 | 派生方式 |
|-------|---------|-----------|
| Primary | 按钮、链接、焦点环、激活状态 | 用户品牌色 |
| Primary hover | 悬停的主要控件 | 基础色提亮 8% |
| Primary pressed | 按下的主要控件 | 基础色加深 8% |
| Secondary | 次要按钮、切换开关 | 互补色或中性灰 |
| Accent | 高亮、徽标 | 与 primary 不同的醒目色相 |

### 语义色
| 令牌 | 含义 | 浅色值 | 深色值 |
|-------|---------|-------------|-----------|
| Success | 确认、有效状态 | `#2e7d32` | `#4caf50` |
| Warning | 警告、待处理状态 | `#ed6c02` | `#ffb74d` |
| Danger | 错误、破坏性操作 | `#d32f2f` | `#ef5350` |
| Info | 信息性横幅 | `#0288d1` | `#29b6f6` |

### 派生深色/浅色变体
- **提亮**：对于悬停状态，向白色方向增加亮度。
- **加深**：对于按下状态，向黑色方向降低亮度。
- **反转表面**：浅色主题使用白色/近白色背景；深色主题使用 `#1e1e1e` 基础色和 `#2d2d2d` 提升表面。
- **保持对比度**：在两种主题中，文本与其表面之间都必须达到 WCAG AA（4.5:1）。

## CSS 变量命名约定

所有令牌都在 `.root` 选择器中声明为 CSS 变量，以便组件从不硬编码值。名称使用 `-fx-` 前缀，后跟一个类别和一个角色。

| 类别 | 命名模式 | 示例 |
|----------|---------------|---------|
| 品牌 | `-fx-primary`、`-fx-primary-hover`、`-fx-secondary`、`-fx-accent` | `-fx-primary: #1976d2;` |
| 背景 | `-fx-bg-base`、`-fx-bg-elevated`、`-fx-bg-hover` | `-fx-bg-base: #ffffff;` |
| 文本 | `-fx-text-primary`、`-fx-text-secondary`、`-fx-text-disabled` | `-fx-text-primary: #212121;` |
| 边框 | `-fx-border-color`、`-fx-border-subtle` | `-fx-border-color: #e0e0e0;` |
| 语义 | `-fx-success`、`-fx-warning`、`-fx-danger`、`-fx-info` | `-fx-danger: #d32f2f;` |
| 间距 | `-fx-spacing-xs` ... `-fx-spacing-xl` | `-fx-spacing-lg: 16px;` |
| 圆角 | `-fx-radius-sm`、`-fx-radius-md`、`-fx-radius-lg` | `-fx-radius-md: 6px;` |
| 排版 | `-fx-font-family`、`-fx-font-size-body`、`-fx-font-weight-bold` | `-fx-font-size-body: 13px;` |

```css
.root {
    -fx-primary: #1976d2;
    -fx-bg-base: #ffffff;
    -fx-text-primary: #212121;
    -fx-border-color: #e0e0e0;
}
```

## 排版尺度

| 令牌 | 值 | 用途 |
|-------|-------|-------|
| `-fx-font-family` | `"Segoe UI", "San Francisco", "Inter", system-ui` | 全局默认 |
| `-fx-font-size-caption` | `12px` | 辅助文本、表格单元格次要文本 |
| `-fx-font-size-body` | `13px` | 默认正文文本 |
| `-fx-font-size-subtitle` | `15px` | 章节副标题 |
| `-fx-font-size-title` | `18px` | 对话框/屏幕标题 |
| `-fx-font-size-headline` | `24px` | 仪表盘大标题 |
| `-fx-font-weight-normal` | `Normal`（400） | 正文文本 |
| `-fx-font-weight-medium` | `500` | 标签、菜单项 |
| `-fx-font-weight-bold` | `Bold`（700） | 标题、强调 |

## 间距系统

一致的间距能营造视觉节奏。将这些值用于内边距、外边距和间距。

| 令牌 | 值 | 适用场景 |
|-------|-------|-------------|
| `-fx-spacing-xs` | `4px` | 图标与标签之间的紧凑间距 |
| `-fx-spacing-sm` | `8px` | 控件组内部的默认间距 |
| `-fx-spacing-md` | `12px` | 表单行之间的间距 |
| `-fx-spacing-lg` | `16px` | 内容区域周围的内边距 |
| `-fx-spacing-xl` | `24px` | 主要章节分隔 |

## 圆角系统

| 令牌 | 值 | 用途 |
|-------|-------|-------|
| `-fx-radius-sm` | `4px` | 小型控件：徽章、标签 |
| `-fx-radius-md` | `6px` | 按钮、文本框、下拉框 |
| `-fx-radius-lg` | `8px` | 卡片、对话框、面板 |

## 组件样式模式

每个组件类都引用令牌，而非字面值。

### 按钮
```css
.button-primary {
    -fx-background-color: -fx-primary;
    -fx-text-fill: -fx-text-on-primary;
    -fx-background-radius: -fx-radius-md;
    -fx-padding: 8px 16px;
}
.button-primary:hover { -fx-background-color: -fx-primary-hover; }
.button-secondary {
    -fx-background-color: -fx-bg-elevated;
    -fx-text-fill: -fx-text-primary;
    -fx-border-color: -fx-border-color;
    -fx-background-radius: -fx-radius-md;
}
.button-danger {
    -fx-background-color: -fx-danger;
    -fx-text-fill: -fx-text-on-primary;
}
```

### 文本框、标签、表格、菜单、滚动条、对话框
| 组件 | styleClass | 关键属性 |
|-----------|-----------|----------------|
| 文本框 | `.text-field` | `border-color`、`radius-md`，焦点环使用 `-fx-primary` |
| 标签 | `.title-label` / `.caption-text` | `font-size` 令牌、`text-fill` 令牌 |
| 表格 | `.data-table` | 单元格内边距 `spacing-sm`，表头 `-fx-bg-elevated` |
| 菜单栏 | `.app-menubar` | 背景基础色，悬停 `-fx-bg-hover` |
| 滚动条 | `.scroll-bar` | 滑块 `-fx-border-subtle`，轨道透明 |
| 对话框 | `.dialog-pane` | `radius-lg`，内边距 `spacing-xl` |

## 浅色主题生成规则

1. **背景**：基础 `#ffffff`，提升 `#f5f5f5`，悬停 `#eeeeee`。
2. **文本**：主要 `#212121`，次要 `#757575`，禁用 `#bdbdbd`。
3. **边框**：细微 `#e0e0e0`，强烈 `#9e9e9e`。
4. **On-primary 文本**：白色（`#ffffff`），以便文本在彩色按钮上可读。
5. **阴影**：使用浅色投影 `derive(#000000, -85%)` 作为层级提示。

```css
.root {
    -fx-bg-base: #ffffff;
    -fx-bg-elevated: #f5f5f5;
    -fx-text-primary: #212121;
    -fx-text-secondary: #757575;
    -fx-border-color: #e0e0e0;
}
```

## 深色主题生成规则

1. **背景**：基础 `#1e1e1e`，提升 `#2d2d2d`，悬停 `#383838`。
2. **文本**：主要 `#e0e0e0`，次要 `#a0a0a0`，禁用 `#5a5a5a`。
3. **边框**：细微 `#3a3a3a`，强烈 `#5a5a5a`。
4. **语义色**提亮（参见调色板表），以便在深色表面上发光。
5. **On-primary 文本**：根据 primary 亮度选择白色或近白色。

```css
.root {
    -fx-bg-base: #1e1e1e;
    -fx-bg-elevated: #2d2d2d;
    -fx-text-primary: #e0e0e0;
    -fx-text-secondary: #a0a0a0;
    -fx-border-color: #3a3a3a;
}
```

深色主题在**结构上必须与浅色主题完全一致**——相同的选择器、相同的变量名，只有变量值不同。

## 主题切换实现

主题在运行时通过操作场景的样式表列表来应用。将两个文件存储在 `src/main/resources/css/` 中，并切换唯一的活动样式表。

```java
public class ThemeManager {
    private static final String LIGHT = "/css/light-theme.css";
    private static final String DARK  = "/css/dark-theme.css";

    public static void apply(Scene scene, boolean darkMode) {
        scene.getStylesheets().clear();
        String path = darkMode ? DARK : LIGHT;
        scene.getStylesheets().add(
            ThemeManager.class.getResource(path).toExternalForm());
    }

    public static void toggle(Scene scene) {
        boolean dark = scene.getStylesheets().stream()
            .anyMatch(s -> s.contains("dark-theme"));
        apply(scene, !dark);
    }
}
```

从菜单项切换：
```java
darkModeMenuItem.setOnAction(e -> ThemeManager.toggle(scene));
```

由于两种主题都定义了相同的变量，因此切换是即时的，无需重新配置任何控件。
