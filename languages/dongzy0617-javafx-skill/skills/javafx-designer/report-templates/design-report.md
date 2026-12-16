# 设计报告（Design Report）

> **项目**：{{PROJECT_NAME}}  
> **设计范围**：{{DESIGN_SCOPE}}（全面设计 / 仅原型 / 仅主题 / 仅流程）  
> **生成时间**：{{TIMESTAMP}}

## 1. 设计摘要（Design Summary）

| 项目 | 值 |
|------|-------|
| 应用类型 | {{APP_TYPE}}（CRUD / 仪表盘 / 向导 / 多对话框 / 单窗口 / 多窗口） |
| 设计的界面数 | {{SCREEN_COUNT}} |
| 启用的维度 | {{DIMENSIONS}} |
| 设计工件 | {{ARTIFACT_COUNT}} 个文件 |
| 结论 | {{CONCLUSION}}（通过 / 有条件通过 / 不通过） |

## 2. 界面清单（Screen Inventory）

| 界面名称 | FXML 文件 | 根容器 | 控件数 | fx:id 数 |
|-------------|-----------|----------------|---------------|-------------|
| {{SCREEN_NAME}} | `design/fxml/{{SCREEN_FILE}}` | {{ROOT_CONTAINER}} | {{CONTROL_COUNT}} | {{FXID_COUNT}} |

### 控件树预览（Control Tree Preview）

{{CONTROL_TREE_PREVIEW}}

## 3. 交互流程（Interaction Flow）

**导航模式**：{{NAVIGATION_PATTERN}}（菜单栏 / 选项卡窗格 / 向导步骤 / 面包屑 / 抽屉）

```mermaid
{{MERMAID_DIAGRAM}}
```

## 4. 主题设计（Theme Design）

### 调色板（Color Palette）

| Token | 浅色主题 | 深色主题 | 用途 |
|-------|-------------|------------|-------|
| -fx-primary | #{{LIGHT_PRIMARY}} | #{{DARK_PRIMARY}} | 按钮、链接、焦点 |
| -fx-bg-base | #{{LIGHT_BG_BASE}} | #{{DARK_BG_BASE}} | 主背景 |
| -fx-text-primary | #{{LIGHT_TEXT_PRIMARY}} | #{{DARK_TEXT_PRIMARY}} | 主要文本 |
| -fx-success | #{{SUCCESS}} | #{{SUCCESS}} | 成功状态 |
| -fx-danger | #{{DANGER}} | #{{DANGER}} | 错误状态 |

### 排版（Typography）

| 级别 | 字号 | 字重 | 用途 |
|-------|------|--------|-------|
| 说明文字 | 12px | 常规 | 辅助文本、状态栏 |
| 正文 | 13px | 常规 | 默认文本 |
| 标题 | 18px | 加粗 | 章节标题 |
| 大标题 | 24px | 加粗 | 窗口标题 |

### 主题文件（Theme Files）

| 主题 | 文件路径 |
|-------|-----------|
| 浅色 | `design/css/light-theme.css` |
| 深色 | `design/css/dark-theme.css` |

## 5. 图标配置（Icon Configuration）

**图标库**：{{ICON_LIBRARY}}（Ikonli {{ICON_PACK}} v{{ICON_VERSION}}）

| UI 元素 | fx:id | 图标字面量 | 图标代码 |
|-----------|-------|-------------|-----------|
| {{UI_ELEMENT}} | {{FXID}} | {{ICON_LITERAL}} | {{ICON_CODE}} |

**Maven 依赖**：
```xml
{{IKONLI_DEPENDENCIES}}
```

## 6. 响应式布局（Responsive Layout）

| 断点 | 宽度范围 | 布局行为 |
|------------|-------------|-----------------|
| 紧凑 | < 600px | {{COMPACT_BEHAVIOR}} |
| 中等 | 600-1024px | {{MEDIUM_BEHAVIOR}} |
| 宽大 | > 1024px | {{LARGE_BEHAVIOR}} |

**最小窗口尺寸**：{{MIN_WIDTH}} x {{MIN_HEIGHT}}  
**默认窗口尺寸**：{{PREF_WIDTH}} x {{PREF_HEIGHT}}

## 7. 生成工件（Generated Artifacts）

| 工件 | 路径 | 类型 |
|----------|------|------|
| {{ARTIFACT_NAME}} | `{{ARTIFACT_PATH}}` | {{ARTIFACT_TYPE}} |

## 8. 设计交接（Design Handoff）

**交接文件**：`design/design-handoff.json`

```json
{{DESIGN_HANDOFF_JSON}}
```

## 9. 警告（Warnings）

{{WARNINGS}}

（若无警告，输出"无警告"。）

## 10. 循环状态（Loop State）

- **下一步操作**：{{NEXT_ACTION}}（生成中 | 独立完成 | 重新设计）
- **设计阶段**：{{DESIGN_PHASE}}（预生成 | 独立 | 重新设计）
