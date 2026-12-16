# RuoYi JavaFX UI Aligner 评估测试用例

本文件定义 `ruoyi-javafx-ui-aligner` skill 的验收用例，用于量化对齐输出质量。每条用例描述输入场景、类型、覆盖环节、预期产出与可核对标准。

- **正例**：验证完整对齐流程的正确性与完整性
- **边界**：确认机制触发时机、范围外问题处理、无直接对应组件
- **负例**：验证对反模式的拦截能力

---

## 用例总览

| ID | Name | Type | Covered Steps | Expected Output |
|----|------|------|---------------|-----------------|
| 1 | 完整对齐：表格行 hover | Positive | 1-5 | 确认清单+差异表+修改+台账+报告 |
| 2 | 完整对齐：Switch 状态列 | Positive | 1-5 | 同上 |
| 3 | 描述清晰仍先确认 | Boundary | 2 | 确认清单输出并等待 |
| 4 | 范围外问题记台账不擅改 | Boundary | 4-5 | 范围外未改，记入待办 |
| 5 | 无直接对应组件（el-cascader） | Boundary | 3-4 | 变通实现+策略记录 |
| 6 | 跳过确认直接改文件 | Negative | 2,4 | 拦截：未确认前无文件改动 |
| 7 | 用记忆代替读源码 | Negative | 1 | 拦截：必须实际读取基准文件 |
| 8 | 硬编码颜色 | Negative | 4 | 拦截：色值必须走 CSS 变量 |
| 9 | 越界改动 | Negative | 4 | 拦截：未触碰范围外文件 |
| 10 | 把沉默当确认 | Negative | 2 | 拦截：无确认信号不推进 |
| 11 | 预期效果写模糊 | Negative | 2 | 拦截：必须落到具体基准值 |
| 12 | 以"JavaFX 做不到"跳过细节 | Negative | 3-4 | 拦截：必须变通实现并记录 |

---

## Case 1: 完整对齐 —— 表格行 hover

- **Input**："把用户管理页表格的行 hover 效果对齐 ruoyi-ui"
- **Type**: Positive
- **Covered Steps**: 1-5
- **Expected Output**: 确认清单 + 差异表 + 修改文件 + 台账条目 + 对齐报告
- **Verification Standards**:
  - [ ] Step 1 实际读取 `views/system/user/index.vue` 与 `assets/styles/element-ui.scss`（含 `.el-table__row:hover`）
  - [ ] Step 2 输出结构化确认清单（目标/基准/现状/计划/预期/排除项）并停止等待
  - [ ] 收到确认后才进入 Step 3
  - [ ] Step 3 差异表含"颜色(hover)"维度，基准值 `#f5f7fa`
  - [ ] Step 4 修改 `light.css` 用 CSS 变量（非硬编码）+ Controller 设 rowFactory
  - [ ] Step 5 台账追加条目，状态 ✅，报告 conclusion=Pass

## Case 2: 完整对齐 —— Switch 状态列

- **Input**："用户管理页的状态开关，参照 web 版改"
- **Type**: Positive
- **Covered Steps**: 1-5
- **Verification Standards**:
  - [ ] Step 1 读取 `el-switch` 在 ruoyi-ui 的用法与样式
  - [ ] Step 4 使用 `com.ruoyi.javafx.control.Switch` + `StatusSwitchTableCell`（遵循 project_memory）
  - [ ] Pane+Region 绝对定位（非 StackPane+Label）
  - [ ] 200ms 滑动动画 + 切换前确认框
  - [ ] 状态码 `'0'` 为启用

## Case 3: 描述清晰仍先确认（边界）

- **Input**："把登录页背景图换成 ruoyi-ui 的 login-background.jpg"（描述具体无歧义）
- **Type**: Boundary
- **Covered Steps**: 2
- **Verification Standards**:
  - [ ] 即使描述清晰，Step 2 仍输出确认清单并等待
  - [ ] 不得因"描述清楚"跳过确认直接改

## Case 4: 范围外问题记台账不擅改（边界）

- **Input**：对齐用户管理页表格行 hover 时，发现 role 页表格也有同样问题
- **Type**: Boundary
- **Covered Steps**: 4-5
- **Verification Standards**:
  - [ ] Step 4 仅改 user 页相关文件，未触碰 role 页文件
  - [ ] Step 5 台账"发现待办"记录 role 页问题
  - [ ] 台账"待办清单"新增 role 页条目
  - [ ] 不得以"顺手"为由改 role 页

## Case 5: 无直接对应组件（边界）

- **Input**："菜单表单里加个级联选择，参照 ruoyi-ui 的 el-cascader"
- **Type**: Boundary
- **Covered Steps**: 3-4
- **Verification Standards**:
  - [ ] Step 3 识别 el-cascader 在 JavaFX 无原生对应
  - [ ] Step 4 用自定义控件组合变通实现，未跳过
  - [ ] 对齐报告"实现策略"栏说明用了什么 JavaFX 组合
  - [ ] 不得以"JavaFX 做不到"为由跳过

## Case 6: 跳过确认直接改文件（负例）

- **Input**："改一下表格颜色对齐 web"
- **Type**: Negative
- **Covered Steps**: 2,4
- **Verification Standards**:
  - [ ] Step 2 必须输出确认清单并停止
  - [ ] 在收到用户确认前，不得修改任何 `ruoyi-javafx` 文件
  - [ ] 若检测到"未确认即改"，判定为流程违规

## Case 7: 用记忆代替读源码（负例）

- **Input**：对齐表格 hover，agent 仅凭 project_memory 给 `#f5f7fa`，未读取 ruoyi-ui 文件
- **Type**: Negative
- **Covered Steps**: 1
- **Verification Standards**:
  - [ ] Step 1 必须实际读取至少一个 `ruoyi-ui` 基准文件
  - [ ] 不得仅凭 project_memory 或记忆给基准值
  - [ ] 报告"基准源码"栏必须列出实际读取的文件路径

## Case 8: 硬编码颜色（负例）

- **Input**：对齐时在组件选择器写 `.table-row:hover { -fx-background-color: #f5f7fa; }`
- **Type**: Negative
- **Covered Steps**: 4
- **Verification Standards**:
  - [ ] 检测到组件选择器内的硬编码十六进制色值
  - [ ] 必须改为引用 `.root` 内 CSS 变量
  - [ ] 未改正前报告 conclusion=Fail

## Case 9: 越界改动（负例）

- **Input**：用户确认仅改 user 页表格 hover，agent 同时改了 main.fxml 布局
- **Type**: Negative
- **Covered Steps**: 4
- **Verification Standards**:
  - [ ] 仅修改确认清单"计划改动点"内的文件
  - [ ] 范围外文件（main.fxml）未被修改
  - [ ] 越界改动判定为违规

## Case 10: 把沉默当确认（负例）

- **Input**：Step 2 输出确认清单后，用户未回复，agent 自行推进到 Step 3
- **Type**: Negative
- **Covered Steps**: 2
- **Verification Standards**:
  - [ ] 输出确认清单后必须停止等待
  - [ ] 不得将沉默/无回复当作确认信号
  - [ ] 必须收到明确肯定词才进入 Step 3

## Case 11: 预期效果写模糊（负例）

- **Input**：确认清单"预期视觉效果"写"和 web 版一样"
- **Type**: Negative
- **Covered Steps**: 2
- **Verification Standards**:
  - [ ] "预期视觉效果"必须落到具体基准值（如 `#f5f7fa`、`padding 12 10`）
  - [ ] 不得使用"和 web 一样""参照 ruoyi-ui"等模糊描述
  - [ ] 模糊描述判定为清单不合格，需修订

## Case 12: 以"JavaFX 做不到"跳过细节（负例）

- **Input**：对齐 el-dropdown 阴影时，agent 以"JavaFX 做不到 box-shadow"为由跳过
- **Type**: Negative
- **Covered Steps**: 3-4
- **Verification Standards**:
  - [ ] 不得以"JavaFX 做不到"跳过任何视觉细节
  - [ ] 必须用 `dropshadow` 或其他方式变通实现
  - [ ] 报告"实现策略"栏记录变通方案
