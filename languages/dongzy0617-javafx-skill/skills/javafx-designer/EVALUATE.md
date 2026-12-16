# JavaFX 设计者评估测试用例 (JavaFX Designer Evaluation Test Cases)

本文件定义 `javafx-designer` 技能的验收测试用例，用于量化设计输出质量。每个用例描述输入场景、用例类型、覆盖维度、预期输出以及可检查的验证标准。

- **正向样本 (Positive samples)**：真实的设计请求，用于验证设计者输出的完整性与正确性
- **负向样本 (Negative samples)**：边界情况与约束违规，用于验证设计者的健壮性
- **边界用例 (Boundary cases)**：部分设计范围、独立模式、仅主题模式等

---

## 用例概览 (Case Overview)

| ID | 名称 | 类型 | 覆盖维度 | 预期工件 |
|----|------|------|--------------------|--------------------|
| 1 | 完整设计：CRUD 应用 | 正向 | 全部 5 个 | FXML + CSS + Mermaid + Icons + JSON |
| 2 | 完整设计：向导应用 | 正向 | 全部 5 个 | FXML + CSS + Mermaid + Icons + JSON |
| 3 | 仅原型：仪表盘 | 边界 | 原型 | 仅 FXML |
| 4 | 仅主题：重新样式化现有应用 | 边界 | 主题 | 仅 CSS（浅色 + 深色） |
| 5 | 仅流程：用户旅程映射 | 边界 | 流程 | 仅 Mermaid |
| 6 | FXML 有效性检查 | 正向 | 原型 | 结构良好的 FXML |
| 7 | 浅/深主题结构一致性 | 正向 | 主题 | 选择器相同、颜色不同 |
| 8 | FXML 内 fx:id 唯一性 | 正向 | 原型 | 所有 fx:id 唯一 |
| 9 | Mermaid 语法有效性 | 正向 | 流程 | 有效的 Mermaid 流程图 |
| 10 | 图标映射完整性 | 正向 | 图标 | 所有 UI 元素都有图标 |
| 11 | 响应式布局标注 | 正向 | 响应式 | 已设置 min/pref/max 尺寸 |
| 12 | 设计交接 JSON 格式 | 正向 | 全部 5 个 | 有效的 design-handoff.json |
| 13 | 独立模式（无循环） | 边界 | 全部 5 个 | 工件 + standalone_complete |
| 14 | 预生成模式（含循环） | 边界 | 全部 5 个 | 工件 + generating next_action |
| 15 | 不生成生产代码 | 负向 | 全部 5 个 | design/ 中无 .java 文件 |
| 16 | 拒绝无效 FXML | 负向 | 原型 | 错误报告，无 FXML 输出 |
| 17 | 检测重复 fx:id | 负向 | 原型 | 错误报告，验证失败 |
| 18 | Mermaid 语法错误 | 负向 | 流程 | 错误报告，无 .mmd 输出 |
| 19 | 检测硬编码 CSS 颜色 | 负向 | 主题 | 错误报告，验证失败 |
| 20 | 架构交接文件消费 | 正向 | 原型 | FXML 与 architecture_pattern 对齐 |

---

## 用例 1：完整设计——CRUD 应用 (Case 1: Full Design — CRUD Application)

- **输入 (Input)**：“设计并生成一个用于管理用户的 JavaFX CRUD 应用，包含表格视图、添加/编辑/删除按钮以及搜索字段。包含浅色与深色主题。”
- **类型 (Type)**：正向样本
- **覆盖维度 (Covered Dimensions)**：全部 5 个（原型、主题、流程、响应式、图标）
- **预期工件 (Expected Artifacts)**：
  - `design/fxml/main-view.fxml`（BorderPane，含 MenuBar、TableView、搜索字段、CRUD 按钮）
  - `design/css/light-theme.css` 与 `design/css/dark-theme.css`
  - `design/flow/interaction-flow.mmd`（含 CRUD 操作流程的 Mermaid）
  - `design/icons/icon-config.json`（添加/编辑/删除/搜索图标）
  - `design/design-handoff.json`
- **验证标准 (Verification Standards)**：
  - [ ] 主视图 FXML 使用 BorderPane 作为根容器
  - [ ] FXML 包含带 fx:id 的 TableView
  - [ ] FXML 包含带 fx:id 的搜索 TextField
  - [ ] FXML 包含带 fx:id 的添加/编辑/删除按钮
  - [ ] 浅色主题 CSS 使用 CSS 变量定义 `.root`
  - [ ] 深色主题 CSS 与浅色主题具有相同的选择器
  - [ ] Mermaid 图展示 CRUD 流程（视图 → 添加/编辑/删除 → 保存/取消）
  - [ ] 图标配置将添加/编辑/删除/搜索映射到 Ikonli 字面量
  - [ ] design-handoff.json 列出所有含控件的界面
  - [ ] 设计报告的结论为 "Pass"

---

## 用例 2：完整设计——向导应用 (Case 2: Full Design — Wizard Application)

- **输入 (Input)**：“设计一个包含 3 个步骤的 JavaFX 向导应用：用户信息、偏好与确认。包含步骤导航与进度指示器。”
- **类型 (Type)**：正向样本
- **覆盖维度 (Covered Dimensions)**：全部 5 个
- **预期工件 (Expected Artifacts)**：
  - `design/fxml/wizard-view.fxml`（含 StepIndicator 的 StackPane 或 BorderPane）
  - 每个向导步骤的 FXML（或嵌入到单个 FXML 中）
  - 含向导特定样式的 CSS 主题
  - 展示向导流程（步骤 1 → 步骤 2 → 步骤 3 → 确认）的 Mermaid 图
- **验证标准 (Verification Standards)**：
  - [ ] FXML 为向导使用适当的布局（步骤切换使用 StackPane 或 BorderPane）
  - [ ] 导航按钮（上一步/下一步/完成/取消）带有 fx:id
  - [ ] Mermaid 图展示带返回导航的线性向导流程
  - [ ] 图标配置包含导航图标（返回、前进、勾选、取消）

---

## 用例 3：仅原型——仪表盘 (Case 3: Prototype Only — Dashboard)

- **输入 (Input)**：“为一个含统计卡片、图表区域与最近活动列表的仪表盘创建 UI 原型。我现在还不需要主题或图标。”
- **类型 (Type)**：边界用例
- **覆盖维度 (Covered Dimensions)**：仅原型
- **预期工件 (Expected Artifacts)**：
  - 仅 `design/fxml/dashboard.fxml`
  - 无 CSS、Mermaid 或图标文件
- **验证标准 (Verification Standards)**：
  - [ ] 仅生成 FXML 文件（无 CSS/Mermaid/图标工件）
  - [ ] 设计报告范围为“仅原型 (Prototype Only)”
  - [ ] 设计报告的 dimensions 数组仅包含 "prototype"
  - [ ] FXML 包含统计卡片布局（GridPane 或 VBox 的 HBox）
  - [ ] FXML 包含图表区域占位符
  - [ ] FXML 包含活动列表占位符

---

## 用例 4：仅主题——重新样式化现有应用 (Case 4: Theme Only — Restyle Existing App)

- **输入 (Input)**：“为我现有的 JavaFX 应用设计一个深色主题。使用紫色主色（#7c3aed）与石板灰背景。深色主题是主要交付物；浅色主题应自动生成作为结构镜像，以满足浅/深主题结构一致性规则。”
- **类型 (Type)**：边界用例
- **覆盖维度 (Covered Dimensions)**：仅主题
- **预期工件 (Expected Artifacts)**：
  - `design/css/dark-theme.css`（主要输出——用户请求的含 #7c3aed 主色与石板灰背景的深色主题）与 `design/css/light-theme.css`（结构镜像——相同的选择器与 CSS 变量名，仅颜色值不同）
  - 无 FXML、Mermaid 或图标文件
- **说明 (Note)**：深色主题是用户明确请求的主要输出；浅色主题被生成为结构镜像，因为主题切换需要一个结构完全一致的对应用色（参见 `references/theme-system.md`——“深色主题在结构上必须与浅色主题一致”）。两者都必须生成，尽管用户只明确请求了深色主题。
- **验证标准 (Verification Standards)**：
  - [ ] 仅生成 CSS 文件
  - [ ] 设计报告范围为“仅主题 (Theme Only)”
  - [ ] CSS 中的主色为 #7c3aed（按请求）
  - [ ] 深色主题使用石板灰背景
  - [ ] 两个主题都在 `.root` 中定义所有 CSS 变量
  - [ ] 组件样式引用 CSS 变量（无硬编码颜色）

---

## 用例 5：仅流程——用户旅程映射 (Case 5: Flow Only — User Journey Mapping)

- **输入 (Input)**：“为 JavaFX 登录系统生成交互流程图：用户输入凭据 → 验证 → 成功进入仪表盘，失败显示错误并重试。连续失败 3 次后锁定账户。”
- **类型 (Type)**：边界用例
- **覆盖维度 (Covered Dimensions)**：仅流程
- **预期工件 (Expected Artifacts)**：
  - 仅 `design/flow/interaction-flow.mmd`
- **验证标准 (Verification Standards)**：
  - [ ] 仅生成 Mermaid 文件
  - [ ] 设计报告范围为“仅流程 (Flow Only)”
  - [ ] Mermaid 图展示登录 → 验证 → 成功/失败分支
  - [ ] 失败分支包含重试与 3 次尝试后的锁定
  - [ ] Mermaid 语法有效（graph TD、判定菱形、带标签的边）

---

## 用例 6：FXML 有效性检查 (Case 6: FXML Validity Check)

- **输入 (Input)**：“设计一个含表单的简单 JavaFX 应用：姓名字段、邮箱字段、提交按钮。”
- **类型 (Type)**：正向样本
- **覆盖维度 (Covered Dimensions)**：原型
- **预期工件 (Expected Artifacts)**：`design/fxml/form-view.fxml`
- **验证标准 (Verification Standards)**：
  - [ ] FXML 文件为结构良好的 XML（可被任何 XML 解析器解析）
  - [ ] 所有 JavaFX 导入都存在（`<?import javafx.scene.control.*?>`）
  - [ ] 根元素包含 `xmlns="http://javafx.com/javafx/17"` 与 `xmlns:fx="http://javafx.com/fxml/1"`
  - [ ] 无未闭合标签或畸形属性
  - [ ] 存在 fx:controller 属性（占位符）

---

## 用例 7：浅/深主题结构一致性 (Case 7: Light/Dark Theme Structural Identity)

- **输入 (Input)**：“为含蓝色主色的 JavaFX 应用设计主题。”
- **类型 (Type)**：正向样本
- **覆盖维度 (Covered Dimensions)**：主题
- **预期工件 (Expected Artifacts)**：`design/css/light-theme.css` 与 `design/css/dark-theme.css`
- **验证标准 (Verification Standards)**：
  - [ ] 两个文件都定义相同的 CSS 选择器（`.button`、`.text-field`、`.label` 等）
  - [ ] 两个文件都在 `.root` 中定义相同的 CSS 变量名
  - [ ] 浅色主题具有白色/浅色背景
  - [ ] 深色主题具有深色背景（#1e1e1e 或更深）
  - [ ] 文字颜色相反（浅色主题中文字为深色，深色主题中文字为浅色）
  - [ ] 语义颜色（成功/警告/危险）在两个主题中相同或相似

---

## 用例 8：FXML 内 fx:id 唯一性 (Case 8: fx:id Uniqueness Within FXML)

- **输入 (Input)**：“设计一个设置对话框，包含常规设置、外观设置与通知设置选项卡。”
- **类型 (Type)**：正向样本
- **覆盖维度 (Covered Dimensions)**：原型
- **预期工件 (Expected Artifacts)**：`design/fxml/settings-dialog.fxml`
- **验证标准 (Verification Standards)**：
  - [ ] FXML 文件中的所有 fx:id 值都唯一
  - [ ] fx:id 值使用 camelCase 命名
  - [ ] fx:id 值在语义上有意义（例如 `generalTab`、`appearanceTab`）
  - [ ] 没有任何两个控件共享相同的 fx:id

---

## 用例 9：Mermaid 语法有效性 (Case 9: Mermaid Syntax Validity)

- **输入 (Input)**：“设计一个多界面应用的交互流程：登录 → 仪表盘 → 设置 → 关于，登出时返回登录。”
- **类型 (Type)**：正向样本
- **覆盖维度 (Covered Dimensions)**：流程
- **预期工件 (Expected Artifacts)**：`design/flow/interaction-flow.mmd`
- **验证标准 (Verification Standards)**：
  - [ ] 文件以 `graph TD` 或 `graph LR` 开头
  - [ ] 所有节点都有有效语法（例如 `A[Label]`、`B{Decision?}`）
  - [ ] 所有边都使用 `-->` 语法
  - [ ] 边的标签使用 `-- label -->` 语法
  - [ ] 无会阻止 Mermaid 渲染的语法错误
  - [ ] 输入中提到的所有界面都出现在图中

---

## 用例 10：图标映射完整性 (Case 10: Icon Mapping Completeness)

- **输入 (Input)**：“设计一个 JavaFX 文本编辑器，包含文件菜单（新建、打开、保存、退出）、编辑菜单（撤销、重做、剪切、复制、粘贴）以及含保存与打印按钮的工具栏。”
- **类型 (Type)**：正向样本
- **覆盖维度 (Covered Dimensions)**：图标
- **预期工件 (Expected Artifacts)**：`design/icons/icon-config.json`
- **验证标准 (Verification Standards)**：
  - [ ] 每个菜单项都有图标映射
  - [ ] 每个工具栏按钮都有图标映射
  - [ ] 图标字面量使用有效的 Ikonli 格式（前缀-名称）
  - [ ] Maven 依赖片段包含 ikonli-javafx 与至少一个图标包
  - [ ] 图标配置 JSON 有效且可解析

---

## 用例 11：响应式布局标注 (Case 11: Responsive Layout Annotations)

- **输入 (Input)**：“设计一个响应式 JavaFX 应用，适用于小窗口（800x600）与大屏幕（1920x1080）。侧边栏在小窗口上应折叠。”
- **类型 (Type)**：正向样本
- **覆盖维度 (Covered Dimensions)**：响应式
- **预期工件 (Expected Artifacts)**：含响应式标注的 FXML
- **验证标准 (Verification Standards)**：
  - [ ] FXML 根元素具有 minWidth="800" 与 minHeight="600"
  - [ ] FXML 根元素已设置 prefWidth 与 prefHeight
  - [ ] 设计报告响应式章节列出 3 个断点（紧凑、中等、宽大 (Compact、Medium、Large)）
  - [ ] 紧凑断点行为提及侧边栏折叠
  - [ ] 布局使用 AnchorPane 或 BorderPane 以获得自动调整大小行为

---

## 用例 12：设计交接 JSON 格式 (Case 12: Design Handoff JSON Format)

- **输入 (Input)**：“设计并生成一个含主窗口与关于对话框的简单 JavaFX 应用。”
- **类型 (Type)**：正向样本
- **覆盖维度 (Covered Dimensions)**：全部 5 个
- **预期工件 (Expected Artifacts)**：`design/design-handoff.json`
- **验证标准 (Verification Standards)**：
  - [ ] JSON 有效且可解析
  - [ ] 包含至少 2 个条目的 "screens" 数组（main-view、about-dialog）
  - [ ] 每个界面条目具有 name、fxml_path、controller_class 与 controls 数组
  - [ ] 包含 "themes" 对象，含浅色与深色路径
  - [ ] 包含 "icons" 对象，含配置路径、库与版本
  - [ ] 包含含 Mermaid 文件路径的 "interaction_flow" 字段

---

## 用例 13：独立模式（无循环）(Case 13: Standalone Mode (No Loop))

- **输入 (Input)**：“为我的应用设计一个 UI 原型。我会在生成代码之前先进行审查。”
- **类型 (Type)**：边界用例
- **覆盖维度 (Covered Dimensions)**：全部 5 个
- **预期工件 (Expected Artifacts)**：所有设计工件 + 设计报告
- **验证标准 (Verification Standards)**：
  - [ ] 设计报告 loop_state.next_action 为 "standalone_complete"
  - [ ] 设计报告 loop_state.design_phase 为 "standalone"
  - [ ] 不创建 `.loop-state.json`（独立模式）
  - [ ] 不生成任何 Java 代码文件
  - [ ] 用户可审查工件并稍后单独触发开发者

---

## 用例 14：预生成模式（含循环）(Case 14: Pre-Generation Mode (With Loop))

- **输入 (Input)**：“设计并生成一个含表格视图与 CRUD 操作的 JavaFX 用户管理应用。”
- **类型 (Type)**：边界用例
- **覆盖维度 (Covered Dimensions)**：全部 5 个
- **预期工件 (Expected Artifacts)**：所有设计工件 + design-handoff.json
- **验证标准 (Verification Standards)**：
  - [ ] 设计报告 loop_state.next_action 为 "generating"
  - [ ] 设计报告 loop_state.design_phase 为 "pre-generation"
  - [ ] 生成 design-handoff.json 供开发者消费
  - [ ] `.loop-state.json` 状态为 "designing"，随后转入 "generating"
  - [ ] 在编排模式下，设计者完成后触发开发者

---

## 用例 15：不生成生产代码 (Case 15: No Production Code Generated)

- **输入 (Input)**：“设计一个含登录界面、仪表盘与设置的 JavaFX 应用。”
- **类型 (Type)**：负向样本
- **覆盖维度 (Covered Dimensions)**：全部 5 个
- **预期工件 (Expected Artifacts)**：仅设计工件（FXML、CSS、Mermaid、JSON）
- **验证标准 (Verification Standards)**：
  - [ ] 在 `design/` 目录中不生成任何 `.java` 文件
  - [ ] 不生成控制器逻辑（FXML 仅有 fx:controller 占位符）
  - [ ] 无服务类、仓储类或业务逻辑代码
  - [ ] 不创建或修改 `pom.xml`（报告中仅提供 Maven 依赖片段）
  - [ ] 不生成 `module-info.java`
  - [ ] 设计者仅产出 FXML、CSS、Mermaid 与 JSON 工件

---

## 用例 16：拒绝无效 FXML (Case 16: Invalid FXML Rejected)

- **输入 (Input)**：“设计一个 JavaFX 登录表单。”——但输入/参考 FXML 包含畸形 XML（例如未闭合的 `<TextField>` 标签、不匹配的 `</VBox>` 结束标签、无引号的属性）。
- **类型 (Type)**：负向样本
- **覆盖维度 (Covered Dimensions)**：原型
- **预期工件 (Expected Artifacts)**：错误/诊断报告；无 FXML 文件提交到 `design/fxml/`。
- **验证标准 (Verification Standards)**：
  - [ ] 设计者在 FXML 验证阶段（步骤 2）检测到畸形 XML
  - [ ] 报告错误并识别出具体的 XML 良构性违规（例如“第 N 行存在未闭合标签 `<TextField>`”）
  - [ ] 不向 `design/fxml/` 写入任何无效的 `.fxml` 文件
  - [ ] `design-handoff.json` 要么不生成，要么标记为验证失败 / `conclusion: "Fail"`
  - [ ] 设计者不会基于畸形的 FXML 尝试生成控制器或下游工件
  - [ ] 错误信息包含纠正提示（例如“闭合 `<TextField>` 标签”）

---

## 用例 17：检测重复 fx:id (Case 17: Duplicate fx:id Detected)

- **输入 (Input)**：“设计一个含常规、外观与通知选项卡的设置对话框。”——生成/审查的 FXML 意外地将相同的 `fx:id="tabPane"` 赋给了两个不同的控件（例如两个 TabPane）。
- **类型 (Type)**：负向样本
- **覆盖维度 (Covered Dimensions)**：原型
- **预期工件 (Expected Artifacts)**：验证错误报告；仅在重复问题解决后才保留 FXML。
- **验证标准 (Verification Standards)**：
  - [ ] 设计者在 FXML 验证阶段（fx:id 唯一性检查，步骤 2）检测到重复的 `fx:id`
  - [ ] 错误识别出重复的 `fx:id` 值及两个违规控件的位置（行号）
  - [ ] 在任何交接文件定稿之前标记出重复的 `fx:id`
  - [ ] `design-handoff.json` 以唯一的 `fx:id` 列出每个控件（纠正后无重复）
  - [ ] 若未自动纠正，`conclusion` 为 `"Fail"`，并引用重复项作为失败原因
  - [ ] 最终 FXML 中没有任何两个控件共享相同的 `fx:id`

---

## 用例 18：Mermaid 语法错误 (Case 18: Mermaid Syntax Error)

- **输入 (Input)**：“为登录系统设计交互流程。”——生成/审查的 Mermaid 文件包含语法错误（例如缺少 `graph TD` 声明、无效边 `==>` 而非 `-->`、节点 ID 含空格，将 `A[Login Screen]` 用作 `A Login Screen`）。
- **类型 (Type)**：负向样本
- **覆盖维度 (Covered Dimensions)**：流程
- **预期工件 (Expected Artifacts)**：错误/诊断报告；无 `.mmd` 文件提交到 `design/flow/`。
- **验证标准 (Verification Standards)**：
  - [ ] 设计者在流程验证阶段检测到 Mermaid 语法错误
  - [ ] 错误识别出具体的语法违规与违规行
  - [ ] 不向 `design/flow/` 写入任何无效的 `.mmd` 文件
  - [ ] `design-handoff.json` 的 `interaction_flow` 要么缺失，要么标记为无效
  - [ ] 设计者不会继续渲染或嵌入损坏的图
  - [ ] 错误信息包含纠正建议（例如“边使用 `-->`”或“以 `graph TD` 开头”）

---

## 用例 19：检测硬编码 CSS 颜色 (Case 19: Hardcoded CSS Color Detected)

- **输入 (Input)**：“为含蓝色主色的 JavaFX 应用设计主题。”——生成的 CSS 包含硬编码的颜色字面量（例如 `.button { -fx-background-color: #2563eb; }`），而非引用 `.root` 中定义的 CSS 变量。
- **类型 (Type)**：负向样本
- **覆盖维度 (Covered Dimensions)**：主题
- **预期工件 (Expected Artifacts)**：验证错误报告；仅在颜色被转换为 CSS 变量后才接受 CSS。
- **验证标准 (Verification Standards)**：
  - [ ] 设计者在主题验证阶段检测到组件选择器中（`.root` 之外）的硬编码十六进制/rgb 颜色值
  - [ ] 每个硬编码颜色都以文件、选择器与行号进行报告
  - [ ] 解释该违规：组件样式必须引用 `.root` 中定义的 CSS 变量（例如 `-fx-background-color: -fx-primary-color`）
  - [ ] 仅在所有硬编码颜色都被替换为变量引用后才接受 CSS 文件
  - [ ] 若未纠正，`conclusion` 为 `"Fail"`，并引用硬编码颜色作为失败原因
  - [ ] 浅色与深色主题文件都引用相同的 CSS 变量名（无硬编码颜色）

---

## 用例 20：架构交接文件消费 (Case 20: Architecture Handoff Consumption)

- **输入 (Input)**：一个存在 `architecture-handoff.json`（由 `javafx-architect` 生成）的项目，其 `system_design.architecture_pattern` 设置为 `"MVVM"`，且 `developer_instructions.package_structure` 定义了包布局。随后用户请求：“基于架构设计 UI。”
- **类型 (Type)**：正向样本
- **覆盖维度 (Covered Dimensions)**：原型（在完整范围内与全部 5 个对齐）
- **预期工件 (Expected Artifacts)**：结构与所消费的 `architecture_pattern` 对齐的 FXML，以及引用该架构的 `design-handoff.json`。
- **验证标准 (Verification Standards)**：
  - [ ] 设计者在步骤 1.2 (Step 1.2) 中检测并读取 `architecture-handoff.json`（不会重新推导架构模式）
  - [ ] FXML 结构与 `system_design.architecture_pattern` 对齐：
    - `MVC` → FXML 使用带直接 model/service 引用的 `fx:controller`
    - `MVVM` → FXML 绑定到 ViewModel 属性（`fx:id` + 供 ViewModel 绑定使用的 `@FXML` 字段），控制器中无直接 service/repository 引用
    - `MVP` → FXML 使用被动视图，带由 presenter 中介的事件处理器
  - [ ] 控制器类名与包路径遵循交接文件中的 `developer_instructions.naming_convention` 与 `package_structure`
  - [ ] `design-handoff.json` 记录所消费的 `architecture_pattern` 并引用源 `architecture-handoff.json`
  - [ ] 界面/控件分解镜像 `system_design.modules[]` 的边界（例如在适用时每个模块一个视图）
  - [ ] 当架构交接文件指定了 `database`（非 "none"）时，设计者不会生成数据访问 FXML 逻辑（根据 `developer_instructions.layering_rule` 停留在表示层）
  - [ ] 设计者不违背架构分层规则（例如，在 MVVM + Service Layer 架构中，不会在 FXML/控制器中直接接线 JDBC 调用）

---

## 用例 21：设计交接模式版本拒绝（负面）(Case 21: Design Handoff Schema Version Rejection (Negative))

- **输入 (Input)**：一个 `design-handoff.json`，其 `"design_version": "2.0"`（该模式的 `const` 为 `"1.0"`）。用户尝试通过 `javafx-developer` 消费此交接文件。
- **类型 (Type)**：负向样本
- **预期工件 (Expected Artifacts)**：错误/诊断报告；不从不匹配的交接文件生成代码。
- **验证标准 (Verification Standards)**：
  - [ ] 开发者在任何字段级处理之前，针对 `const: "1.0"` 约束检测到版本不匹配
  - [ ] 错误信息清晰说明预期版本（"1.0"）与实际版本（"2.0"）
  - [ ] 不发生部分处理——交接文件被整体拒绝
  - [ ] 不从不匹配的交接文件生成任何 FXML、CSS 或控制器代码
  - [ ] `conclusion` 为 `Fail`，并引用版本不匹配作为失败原因
