# 用户故事与验收标准参考（User Stories & Acceptance Criteria Reference）

> 为 JavaFX 桌面应用编写有效用户故事（user story）、应用 INVEST 校验、以及使用 Given-When-Then 定义验收标准（acceptance criteria）的模式。

## 用户故事格式

### 标准模板

```
As a <role>
I want to <action>
So that <benefit>
```

三个部分各自承担不同用途：
- **角色（Role）**：标识 WHO 需要该功能——回溯到某个干系人（SH-xxx）
- **动作（Action）**：描述该功能 DO WHAT——可观察的行为
- **收益（Benefit）**：解释 WHY 它很重要——所交付的价值

### JavaFX 特定考量

桌面应用具有与 Web 或移动端不同的交互模式：

| 模式 | 故事考量 |
|---------|---------------------|
| 键盘导航 | 故事应为高效用户工作流指定键盘快捷键 |
| 拖放 | 为拖放（DnD）操作指定源、目标和反馈 |
| 上下文菜单 | 右键操作应为明确的用户故事 |
| 多窗口 | 故事应指定父子窗口关系 |
| 离线操作 | 桌面应用可能需要离线能力——在 NFR 中指定 |
| 文件系统访问 | 涉及文件 I/O 的故事应指定权限和错误处理 |

## INVEST 校验

每个用户故事必须通过 INVEST 检查。未通过一项或多项标准的应拆分、重写或重构。

### I — 独立（Independent）

该故事可以相对其他故事按任意顺序实现。依赖会造成排期约束和集成风险。

**不佳（依赖）**：
```
US-003: Edit user details (depends on US-001: Create user)
```

**良好（独立）**：
```
US-001: Create user account
US-002: View user list
US-003: Edit user details (can be implemented independently if a seed user exists)
```

如果依赖不可避免，应明确记录并按顺序排列这些故事。

### N — 可协商（Negotiable）

该故事描述"做什么（what）"而非"怎么做（how）"。实现细节应在团队与干系人之间可协商。

**不佳（不可协商）**：
```
US-004: Store users in SQLite database with a users table containing id, name, email columns
```

**良好（可协商）**：
```
US-004: Persist user accounts so they survive application restarts
```

### V — 有价值（Valuable）

该故事为干系人交付清晰的价值。如果无法识别价值，则故事很可能过于技术化或没有必要。

**不佳（无清晰价值）**：
```
US-005: Implement a generic DAO layer
```

**良好（有价值）**：
```
US-005: Save and load user data so administrators don't re-enter data after restart
```

### E — 可估算（Estimable）

团队可以对所需工作量进行估算。如果故事过于含糊或在技术上不确定而无法估算，则需要更多细节或一次技术探索（spike）。

**不佳（不可估算）**：
```
US-006: Make the app feel modern
```

**良好（可估算）**：
```
US-006: Apply a dark theme with consistent typography and spacing to all screens
```

### S — 小巧（Small）

该故事可以在单个迭代内完成。大型故事（"史诗 epic"）应分解为更小、可实现的用户故事。

**不佳（过大）**：
```
US-007: Complete user management system
```

**良好（已分解）**：
```
US-007a: Create user account
US-007b: List users in a table
US-007c: Edit user details
US-007d: Delete user with confirmation
US-007e: Search users by name
```

### T — 可测试（Testable）

该故事有清晰、可验证的验收标准。如果无法定义可测试的标准，则该故事过于含糊。

**不佳（不可测试）**：
```
US-008: The app should be responsive
```

**良好（可测试）**：
```
US-008: The main window resizes gracefully from 800x600 to 1920x1080 without clipping
```

## 验收标准

### Given-When-Then 格式

验收标准使用 BDD（行为驱动开发，Behavior-Driven Development）格式：

```
Given <precondition>
When <action>
Then <expected outcome>
And <additional outcome>
```

每个用户故事应至少有一个验收标准。复杂故事可有多个。

### JavaFX 特定验收标准模式

#### UI 交互模式

```markdown
#### AC-001.1: Button click triggers action
- **Given** the user is on the main screen
- **When** they click the "Save" button
- **Then** the form data is validated
- **And** if valid, the data is saved to the database
- **And** a success notification appears in the status bar
```

#### 校验模式

```markdown
#### AC-002.1: Invalid input shows error
- **Given** the user is filling in the email field
- **When** they enter "not-an-email" and tab out
- **Then** the field border turns red
- **And** an error tooltip displays: "Please enter a valid email address"
- **And** the Save button is disabled
```

#### 导航模式

```markdown
#### AC-003.1: Navigation between screens
- **Given** the user is on the User List screen
- **When** they double-click a user row
- **Then** the User Detail screen opens
- **And** the selected user's data is populated in the form
- **And** the back button is enabled
```

#### 表格交互模式

```markdown
#### AC-004.1: Table sorting
- **Given** the user is viewing a table with 50 rows
- **When** they click the "Name" column header
- **Then** the table is sorted alphabetically by name (ascending)
- **And** a sort indicator arrow appears on the column header
- **When** they click the header again
- **Then** the sort order reverses to descending
```

### 验收标准反模式

1. **实现细节**："保存按钮调用 `userRepository.save()`"——这是怎么做，而非做什么
2. **含糊的结果**："应用正常工作"——无法验证
3. **缺少前置条件**："然后用户被保存"——应用当时处于什么状态？
4. **每条标准包含多个行为**：如果要测试多个事项，请拆分为独立标准

## 史诗分解

史诗（Epic）是横跨多个迭代的大型用户故事。使用以下策略进行分解：

### 按工作流步骤

```
Epic: User Management
├── US-001: Create user
├── US-002: List users
├── US-003: Edit user
├── US-004: Delete user
└── US-005: Search users
```

### 按用户角色

```
Epic: Reporting
├── US-006: Generate summary report (analyst)
├── US-007: Export report to PDF (analyst)
├── US-008: Schedule recurring report (admin)
└── US-009: View report audit log (auditor)
```

### 按复杂度层级

```
Epic: Data Import
├── US-010: Import CSV file (basic — parse and validate)
├── US-011: Preview import data before committing (intermediate)
└── US-012: Rollback failed import (advanced — transaction)
```

## 需求 ID 分配

每个用户故事接收两个 ID：
- **US-xxx**：故事标识符（稳定，绝不复用）
- **FR-xxx**：功能需求标识符（与 US-xxx 一对一映射，用于 `@req` 注解）

该映射记录在追溯矩阵中。当一个故事被拆分时，会分配新的 US/FR ID；旧 ID 被标记为 `Superseded` 但绝不被删除——这保留了追溯历史。
