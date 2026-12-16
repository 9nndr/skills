# 交互流程图的生成

本文档定义了如何根据自然语言需求生成 Mermaid 交互流程图。内容包括 Mermaid 语法、用户旅程提取、导航模式选择、屏幕转换识别、决策点建模、示例图及校验规则。

## Mermaid 流程图语法指南

交互流程使用 Mermaid 流程图语法编写，并保存到 `design/flow/interaction-flow.mmd`。

### 方向
- `graph TD` — 自上而下布局（默认，最适合大多数流程）。
- `graph LR` — 从左到右布局（最适合线性向导和登录步骤）。

### 节点形状
| 语法 | 形状 | 用途 |
|--------|-------|---------|
| `A[Text]` | 矩形 | 屏幕 / 状态 |
| `A(Text)` | 圆角 | 操作 / 用户事件 |
| `A{Text}` | 菱形 | 决策 |
| `A((Text))` | 圆形 | 开始 / 结束点 |
| `A>Text]` | 旗标 | 注释 / 标注 |

### 边语法
| 语法 | 含义 |
|--------|---------|
| `A --> B` | 从 A 转换到 B |
| `A -- "label" --> B` | 带标签的转换（例如 是/否） |
| `A -->|label| B` | 另一种标签写法 |
| `A -.-> B` | 虚线（异步 / 可选） |

### 示例
```mermaid
graph TD
    Start((Start)) --> A[Login Screen]
    A --> B{Credentials valid?}
    B -- Yes --> C[Dashboard]
    B -- No --> A
    C --> D[View Records]
    D --> End((End))
```

## 用户旅程映射

使用以下步骤从自然语言描述中提取流程。

1. **识别参与者**：谁在使用应用？（管理员、访客、操作员）。
2. **列出动词**：扫描描述中的动作动词——*open, view, edit, save, delete, export*。
3. **将动词转换为状态**：每个动作都隐含一个前置屏幕和一个后置屏幕。
4. **排列步骤顺序**：按用户实际体验的时间顺序排列步骤。
5. **识别分支**：任何包含 "if"、"when"、"on failure"、"otherwise" 的句子都表示一个决策节点。
6. **标记循环**：重复的步骤（例如 "retry login"）成为回边（back-edge）。
7. **记录入口和出口**：第一个可达的屏幕是入口；退出登录 / 关闭是出口。

示例描述："用户登录，看到仪表盘，可以编辑一条记录，保存时要么返回仪表盘，要么在验证失败时停留在表单上。"

提取结果：`Login → Dashboard → Edit Form → {Save valid?} → Dashboard (yes) / Edit Form (no)`。

## 导航模式选择

根据屏幕数量和用户如何在屏幕之间移动来选择导航结构。

| 模式 | 适用场景 | JavaFX 实现 |
|---------|-------------|----------------------|
| 菜单栏 | 多个顶层屏幕，桌面惯例 | 带 `Menu` / `MenuItem` 的 `MenuBar` |
| 标签页 | 少量权重相同的同级屏幕 | 带 `Tab` 项的 `TabPane` |
| 面包屑 | 层级式下钻（文件夹/分类） | `HBox` 中的 `Button`/`Label` |
| 向导步骤 | 严格的顺序流程 | `StackPane` + 步骤指示器 |
| 抽屉导航 | 紧凑布局，可折叠导航 | `DrawerPane` 或带动画的 `VBox` |

## 屏幕转换识别

为每个流程显式标记四类转换，确保不遗漏任何环节。

| 类别 | 含义 | 图标记 |
|-------|---------|----------------|
| 入口点 | 用户到达的第一个屏幕 | `((Start))` 节点 |
| 出口点 | 终止屏幕（退出登录、关闭、完成） | `((End))` 节点 |
| 循环 | 返回到较早屏幕的转换 | 回边 `A --> A` 或 `C --> A` |
| 错误路径 | 由失败触发的转换 | 标记为 `No` / `Error` 的边 |

## 决策点建模

决策用于建模是/否分支、错误处理和确认操作。

- **是/否分支**：使用菱形 `{Question?}`，带两条分别标记为 `Yes` 和 `No` 的出边。
- **错误处理**：使用菱形 `{Operation succeeded?}`；`No` 边通向错误屏幕或返回源屏幕。
- **确认对话框**：在破坏性操作之前使用菱形 `{Confirm?}`；`Yes` 继续执行，`No` 返回前一个屏幕。
- **每个决策都必须有两条分支**：只有一条出边的菱形是无效的。

```mermaid
graph TD
    A[Delete Record] --> B{Confirm?}
    B -- Yes --> C[Delete from DB]
    B -- No --> A
    C --> D{Success?}
    D -- Yes --> E[Record List]
    D -- No --> F[Show Error]
    F --> E
```

## 常见应用类型的示例图

### CRUD 应用
```mermaid
graph TD
    Start((Start)) --> List[Record List]
    List -->|New| Form[Edit Form]
    List -->|Edit| Form
    Form --> Save{Save?}
    Save -- Yes --> Valid{Valid?}
    Valid -- Yes --> DB[Persist]
    Valid -- No --> Form
    DB --> List
    Save -- No --> List
    List -->|Delete| Confirm{Confirm?}
    Confirm -- Yes --> List
    Confirm -- No --> List
    List --> End((End))
```

### 向导
```mermaid
graph LR
    Start((Start)) --> S1[Step 1]
    S1 -->|Next| S2[Step 2]
    S2 -->|Next| S3[Step 3]
    S3 -->|Finish| Done((Complete))
    S2 -->|Back| S1
    S3 -->|Back| S2
    S1 -->|Cancel| Start
```

### 登录流程
```mermaid
graph TD
    Start((Start)) --> Login[Login Screen]
    Login --> Auth{Authenticated?}
    Auth -- Yes --> Main[Main App]
    Auth -- No --> Retry{Retry?}
    Retry -- Yes --> Login
    Retry -- No --> End((Exit))
    Main --> End
```

### 仪表盘
```mermaid
graph TD
    Start((Start)) --> Dash[Dashboard]
    Dash -->|Select metric| Detail[Detail View]
    Dash -->|Apply filter| Dash
    Detail -->|Back| Dash
    Dash -->|Open settings| Settings[Settings]
    Settings -->|Close| Dash
    Dash --> End((End))
```

## 图校验

在输出 `interaction-flow.mmd` 之前，请验证以下规则。

| # | 规则 | 如何校验 |
|---|------|---------------|
| 1 | 所有屏幕均可达 | 每个节点至少有一条入边（Start 除外） |
| 2 | 无死胡同 | 每个非终止节点至少有一条出边 |
| 3 | 决策有两条分支 | 每个菱形 `{}` 至少有两条带标签的出边 |
| 4 | 单一入口点 | 恰好存在一个 `((Start))` 节点 |
| 5 | 已定义出口点 | 终止状态通向 `((End))` 或显式标记为终止 |
| 6 | 循环是有意的 | 回边对应重试 / 返回 / 取消操作 |
| 7 | 覆盖错误路径 | 可能失败的操作都有 `No` / `Error` 分支 |
| 8 | Mermaid 语法有效 | 图可无解析错误地渲染 |
| 9 | 节点命名一致 | 屏幕节点与 FXML 文件名一致（`main-view`、`login-view`） |
| 10 | 决策边带有标签 | 所有菱形边上都有 Yes/No 或描述性标签 |

任何一条规则未通过的流程都必须修正，直到所有屏幕可达、无死胡同，且每个决策都完整分支。
