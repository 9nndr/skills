# CSS 合规规则（CSS Compliance Rules）

本文档是"深度合规审计"维度中 CSS 合规的判定标准，涵盖 3 个检查项：`var()` 禁用、字面数值规则与查找颜色（looked-up color）使用规则。默认严重度基线：重要。与 `javafx-developer` 的 `css-best-practices.md` 同源。

> **核心区别**：JavaFX CSS 不是 Web CSS。JavaFX CSS 基于 CSS 语法但存在诸多限制；最关键的一点是它不支持 `var()` 函数。JavaFX 通过"查找颜色"机制实现变量功能，即在 `.root` 上定义的颜色被子节点直接按名称引用，无需 `var()` 包裹。

---

## 检查项 1：var() 禁用规则（var() Prohibition Rule）

**聚焦**：是否未使用 `var()`（JavaFX CSS 不支持）。

**通过标准**：
- CSS 文件中不出现 `var()` 函数调用
- 颜色变量使用查找颜色机制：在 `.root` 中定义 `-fx-xxx-color`，子节点直接按名称引用（如 `-fx-background-color: -fx-primary-color;`）
- 尺寸值使用字面数值（如 `-fx-background-radius: 8;`），不通过 `var()` 引用

**失败标准**（任一即失败）：
- CSS 使用 `var(-fx-primary-color)` 语法（JavaFX CSS 不支持，样式不生效）
- CSS 使用 `var(-fx-radius)` 引用尺寸变量
- 将 Web CSS 的 `var()` 习惯带入 JavaFX CSS

**严重度基线**：重要（不支持的语法，样式不生效，不可降级）

> **关键事实**：JavaFX CSS 解析器无法识别 `var()` 函数。使用 `var()` 的属性声明会被静默忽略，对应样式不生效。这是从 Web CSS 迁移到 JavaFX CSS 时最常见的错误。

**错误示例**：
```css
/* Using var(), JavaFX CSS does not support, style does not take effect */
.root {
    -fx-primary-color: #2196f3;
    -fx-radius: 8;
}
.button-primary {
    -fx-background-color: var(-fx-primary-color);      /* Does not take effect */
    -fx-background-radius: var(-fx-radius);             /* Does not take effect */
    -fx-text-fill: var(-fx-text-color, #333333);        /* Fallback syntax not supported */
}
```

**正确示例**：
```css
/* Directly reference looked-up color, no var() wrapping needed */
.root {
    -fx-primary-color: #2196f3;
    -fx-text-color: #333333;
}
.button-primary {
    -fx-background-color: -fx-primary-color;   /* Direct reference by name */
    -fx-background-radius: 8;                   /* Literal numeric value */
    -fx-text-fill: -fx-text-color;              /* Direct reference by name */
}
```

---

## 检查项 2：字面数值规则（Literal Numeric Value Rule）

**聚焦**：边框圆角等尺寸属性是否使用字面数值，而非通过查找颜色引用尺寸变量。

**通过标准**：
- `-fx-background-radius`、`-fx-border-radius`、`-fx-padding` 等尺寸属性使用字面数值（如 `8`、`4px`、`10 5 10 5`）
- 尺寸值不通过查找颜色变量引用（查找颜色主要用于颜色值）
- 字面数值在多次使用中保持一致，或通过 CSS 注释说明

**失败标准**（任一即失败）：
- `-fx-background-radius: -fx-radius;`（通过查找颜色引用尺寸变量，在 JavaFX 中不可靠）
- `-fx-padding: -fx-spacing;`（尺寸属性引用查找颜色变量）
- 尺寸属性值使用 `var()` 引用（同时违反检查项 1）

**严重度基线**：重要
- 降级条件：仅个别尺寸属性误用查找颜色引用，不影响整体布局 → 次要

> **关键事实**：JavaFX 的查找颜色机制主要用于**颜色**值。将查找颜色直接用于 `-fx-background-radius`、`-fx-border-radius` 等尺寸属性在 JavaFX 中不可靠，可能无法解析或被解析为错误值。尺寸属性应使用字面数值。

**错误示例**：
```css
/* Size properties referenced via looked-up color, unreliable */
.root {
    -fx-radius: 8;
    -fx-spacing: 10;
}
.card {
    -fx-background-radius: -fx-radius;    /* Unreliable, may not take effect */
    -fx-border-radius: -fx-radius;        /* Unreliable */
    -fx-padding: -fx-spacing;             /* Unreliable */
}
```

**正确示例**：
```css
/* Size properties use literal numeric values */
.root {
    -fx-primary-color: #2196f3;  /* Looked-up color only for colors */
}
.card {
    -fx-background-color: -fx-primary-color;  /* Color uses looked-up color */
    -fx-background-radius: 8;                  /* Size uses literal */
    -fx-border-radius: 8;                      /* Size uses literal */
    -fx-padding: 10;                           /* Size uses literal */
}
```

---

## 检查项 3：查找颜色使用规则（Looked-up Color Usage Rule）

**聚焦**：查找颜色是否在 `.root` 中定义并被子节点直接按名称引用，作用域是否正确。

**通过标准**：
- 查找颜色在 `.root` 中定义，带 `-fx-` 前缀（如 `-fx-primary-color: #2196f3;`）
- 子节点直接按名称引用查找颜色（如 `-fx-background-color: -fx-primary-color;`），不用 `var()` 包裹
- 主题切换通过替换 `.root` 上的查找颜色定义实现（或切换不同 CSS 文件）
- 局部覆盖查找颜色时，在特定节点上重新定义，仅影响该节点及其子节点

**失败标准**（任一即失败）：
- 子节点引用的查找颜色未在 `.root` 中定义（未定义的查找颜色回退到默认值）
- 查找颜色定义不以 `-fx-` 前缀开头（如用 `primary-color` 而非 `-fx-primary-color`，可能无法被识别）
- 颜色值使用 Web CSS 语法而非 JavaFX 支持的格式（如使用不带空格的 `rgb()`）
- 主题切换通过逐个修改节点样式实现，而非替换 `.root` 查找颜色定义

**严重度基线**：重要
- 降级条件：仅个别查找颜色定义不规范但功能正常 → 次要

**错误示例**：
```css
/* Looked-up color referenced without being defined in .root */
.button {
    -fx-background-color: -fx-primary-color;  /* -fx-primary-color is undefined, falls back to default */
}

/* Looked-up color definition without -fx- prefix */
.root {
    primary-color: #2196f3;  /* No -fx- prefix, may not be recognized as a looked-up color */
}

/* Theme switching modifies nodes one by one, rather than replacing .root definition */
/* In JS/Java: button1.setStyle("-fx-background-color: #ff0000;"); */
/* button2.setStyle("-fx-background-color: #ff0000;"); */
/* Should instead switch looked-up color definitions on .root */
```

**正确示例**：
```css
/* Looked-up colors defined in .root, child nodes reference directly */
.root {
    -fx-primary-color: #2196f3;
    -fx-accent-color: #ff9800;
    -fx-bg-color: #ffffff;
    -fx-text-color: #333333;
}

.button-primary {
    -fx-background-color: -fx-primary-color;  /* Direct reference */
    -fx-text-fill: white;
}

.label-title {
    -fx-text-fill: -fx-text-color;  /* Direct reference */
}

/* Theme switching: switch looked-up color definitions on .root */
/* dark-theme.css */
.root {
    -fx-primary-color: #1565c0;
    -fx-bg-color: #1e1e1e;
    -fx-text-color: #e0e0e0;
}
/* In Java: scene.getStylesheets().setAll("/css/dark-theme.css"); */
```

---

## 检查项 4：查找颜色与变量解析（Looked-up Colors and Variable Resolution）

**聚焦**：查找颜色变量是否在正确的作用域与顺序中声明，引用是否可确定性地解析，是否存在循环颜色引用。

### 变量解析顺序

JavaFX 通过沿明确定义的查找链来解析查找颜色引用。节点上对 `-fx-my-color` 的引用按以下顺序解析：

1. **节点自身的行内样式**（`node.setStyle("-fx-my-color: #abc;")`）——优先级最高。
2. **匹配节点的样式表规则**（如 `.button { -fx-my-color: #abc; }`）——最近添加的样式表优先；同一样式表内，同等特异性的后续规则优先。
3. **从节点父级继承的查找颜色**——查找颜色沿场景图级联，因此 `.root` 上设置的值对每个后代节点可见。
4. **Modena（JavaFX 8+）默认值**——内置用户代理样式表定义基础调色板（如 `-fx-base`、`-fx-accent`、`-fx-background`）。Caspian 是 JavaFX 2.x 的旧默认主题。

此链中首先找到的定义生效；对该节点不再查询后续层级。这就是为什么 `.root` 中声明的颜色会被行内样式或更具特异性的样式表规则覆盖。

### 常见陷阱：跨样式表的引用先于声明

当加载多个样式表时，在先加载的样式表中引用、但在后加载的样式表中声明的查找颜色将无法解析：

```css
/* app.css — loaded FIRST */
.button {
    -fx-background-color: -fx-primary-color;  /* -fx-primary-color not yet defined here */
}

/* theme.css — loaded SECOND */
.root {
    -fx-primary-color: #2196f3;  /* declared too late for app.css's reference */
}
```

解析对顺序敏感，因为每个样式表在添加到场景的样式表列表时被解析并应用。`app.css` 中的引用在 `app.css` 被应用时依据查找链求值；此时 `theme.css` 尚未贡献其 `.root` 定义，因此 `-fx-primary-color` 回退到其 Modena 默认值（或 `null`）。

**检测**：审查者应标记任何这样的查找颜色——它在某个样式表中被引用，但仅在 `scene.getStylesheets()` 中加载更晚的样式表中定义。运行时验证可在运行时打印 `node.getScene().getStylesheets()` 的顺序并检查每个引用的声明位置来确认。

**修复**：要么 (a) 先加载声明样式表，要么 (b) 将全部 `.root` 查找颜色声明移入单个基础样式表，并在任何组件样式表之前加载。

### 检测循环颜色引用

当查找颜色形成环时即发生循环引用：`-fx-a` 引用 `-fx-b`，而 `-fx-b` 又引用 `-fx-a`（直接或传递）。JavaFX 不会在解析时检测到它；在运行时，该环要么导致颜色解析器栈溢出，要么更常见的是静默回退为透明/黑色且无任何错误。

```css
/* Circular: -fx-a -> -fx-b -> -fx-a */
.root {
    -fx-a: -fx-b;
    -fx-b: -fx-a;
}
.button {
    -fx-background-color: -fx-a;  /* resolves to nothing — circular */
}
```

**检测算法**（审查者静态检查）：
1. 将每个样式表的 `.root` 块解析为 `{颜色名 -> 值token}` 映射。
2. 构建有向图：对每个值本身是查找颜色引用的声明（token 匹配 `-fx-*` 且不是字面颜色/派生），添加边 `名称 -> 被引用名`。
3. 在此图上运行环检测（DFS）。任何回边都表明存在循环引用。

自引用（`-fx-a: -fx-a;`）是平凡的单节点环，应同样标记。

> **注意**：JavaFX 颜色派生函数（`derive(-fx-base, 50%)`、`ladder(-fx-base, ...)`）即使引用另一个颜色也不是循环——它们会终止，因为它们将被引用颜色作为纯函数的输入来消费。只有直接的名字到名字的环才是缺陷。

### 最佳实践：在 .root 顶部声明所有自定义颜色

为完全避免解析顺序与作用域问题：

```css
/* GOOD: all custom looked-up colors declared once, at the top, in .root */
.root {
    -fx-primary-color: #2196f3;
    -fx-accent-color: #ff9800;
    -fx-bg-color: #ffffff;
    -fx-text-color: #333333;
    -fx-error-color: #f44336;
    -fx-success-color: #4caf50;
}

/* Component rules only reference, never declare, looked-up colors */
.button-primary {
    -fx-background-color: -fx-primary-color;
    -fx-text-fill: -fx-text-color;
}
```

**规则**：
- 每个自定义查找颜色恰好声明一次，位于首先加载的单个基础样式表的 `.root` 块中。
- 组件样式表应只引用查找颜色，绝不在 `.root` 作用域声明新颜色（它们可以在特定节点上覆盖，但绝不可重新定义全局值）。
- 保持声明顺序确定性：基础/主题样式表在前，组件样式表在后。

**严重度基线**：重要
- 降级条件：存在循环引用但不可达（引用规则未匹配运行场景中的任何节点）→ 次要。
- 升级条件：循环或未解析引用影响可见的、使用默认样式的控件 → 严重（该控件以损坏/透明的颜色渲染）。

---

## 检查项 5：SelectBinding 与 ObjectBinding 性能（SelectBinding vs ObjectBinding Performance）

**聚焦**：所选绑定类型（SelectBinding vs ObjectBinding vs `Bindings.createObjectBinding`）是否适合属性链深度与生命周期，SelectBinding 监听器链是否泄漏。

> **背景**：尽管本检查涉及 Java 代码（而非 CSS），但它归入 CSS 合规，因为最常见的触发场景是 CSS 驱动的主题，属性值被绑定到查找颜色或主题属性。此处的绑定泄漏常表现为与 CSS 泄漏相同的内存增长症状。

### 何时使用 SelectBinding vs ObjectBinding

JavaFX 提供多种绑定策略用于从一个或多个属性派生值：

- **`SelectBinding`**（`Bindings.selectXXX(root, "child", "grandchild", ...)`）：用于**深层属性链**，其中间节点可能发生变化。SelectBinding 会响应式地重新求值整条链：若 `root.getChild()` 被替换，它会将监听器重新挂到新子节点上并继续追踪 `grandchild`。这是唯一能在中间节点被替换时存活的內建绑定。
- **`ObjectBinding` / `Bindings.createObjectBinding(supplier, dependencies...)`**：用于依赖已知且固定属性集的**计算值**。依赖项被显式列出；任一变化时，supplier 被重新调用。中间节点假定稳定——若某个依赖被替换而非被修改，绑定将不会追踪新节点。
- **`Bindings.createObjectBinding`（一次性）**：当计算是当前值的纯函数，且你不需要在变化的结构上持续响应时使用。计算一次（或在显式失效时），然后丢弃该绑定。

**决策规则**：
- 深层链（≥ 2 层）且中间节点可被替换 → `SelectBinding`。
- 对稳定属性的平面计算 → `ObjectBinding` / `createObjectBinding`。
- 一次性派生值 → `createObjectBinding`，无长生命周期引用。

### 性能对比

SelectBinding 更强大但也更昂贵：

- 在 N 层链上的 `SelectBinding` 会安装最多 N 个监听器（每层一个）。每次中间节点变化，它必须从旧子链分离并挂到新子链——每次结构变化为 O(depth) 操作。
- 一个 `ObjectBinding` 每个声明依赖恰好安装一个监听器（常量），且从不重新挂接。其创建与维护成本都更低。
- 对于结构稳定（中间节点从不被替换）的深层链，`ObjectBinding` 严格更快；`SelectBinding` 的重新挂接机制是纯开销。

**建议**：不要对所有情况默认使用 `SelectBinding`。若中间节点在绑定生命周期内保持稳定，优先使用 `ObjectBinding`，并将叶子属性列为依赖。

### 常见内存泄漏：未调用 dispose() 的 SelectBinding

这是 JavaFX 应用中最常见的绑定相关泄漏：

```java
// LEAK: SelectBinding on a root that is later replaced/removed,
//       but the binding is never disposed.
StringBinding name = Bindings.selectString(
    viewModel.currentCustomerProperty(), "contact", "name");
nameLabel.textProperty().bind(name);
// ... later: viewModel.setCurrentCustomer(otherCustomer);
// The old SelectBinding's listener chain is still attached to the
// OLD customer's contact.name until GC — and if the old customer
// is retained elsewhere, the listeners keep it alive.
```

`SelectBinding` 创建的监听器链挂接到活动节点上。当根属性变化时（`currentCustomer` 被替换），SelectBinding 会从旧链分离并重新挂接到新链——但这仅在 SelectBinding 本身仍然存活且被读取时发生。若该绑定已被放弃（无强引用持有，但未显式 `unbind()`/`dispose()`），而其监听器仍挂接到可从其他位置到达的节点上，那么这些节点会通过监听器链被保持存活——这是经典的泄漏。

**检测**：
- 静态（审查者）：标记任何 `Bindings.selectXXX(...)` 的结果，若它 (a) 未被保存在一个在 `@Cleanup`/`stop()`/`close()` 方法中执行 `unbind()`/`dispose()` 的字段中，或 (b) 未绑定到一个其生命周期与该绑定预期寿命完全匹配的 `Control` 属性。
- 运行时（测试）：通过堆转储确认——泄漏的旧 customer 会出现在支配树中，通过 `SelectBinding` 监听器被保持。

### 建议汇总

| 场景 | 推荐绑定 | 是否需要清理 |
|------|----------|--------------|
| 深层响应式链，中间节点可变化 | `SelectBinding` | 是——持有视图关闭时执行 `unbind()` 并将字段置空；或包装进 `Disposable` |
| 对稳定属性的计算值 | `Bindings.createObjectBinding(supplier, dep1, dep2)` | 可选——依赖不可达后即可被 GC |
| 一次性派生值（计算一次，显示） | `Bindings.createObjectBinding(supplier)`（无依赖，立即求值） | 否——读取 `.get()` 后丢弃引用 |
| 单一属性的字符串/数字格式化 | `Bindings.format` / `Bindings.convert` | 可选——绑定到标签生命周期 |

**最佳实践**：对于响应式链，使用 `SelectBinding` 但始终配合显式释放。对于一次性计算，使用 `Bindings.createObjectBinding` 并让其被 GC。绝不让 `SelectBinding` 仅被弱引用/软引用路径引用，同时其监听器链仍挂接到活动节点上。

**严重度基线**：重要
- 降级条件：SelectBinding 链较浅（1 层，等价于直接绑定）→ 次要。
- 升级条件：SelectBinding 挂接在频繁被替换的根属性上（如每次导航）且从不释放 → 严重（累积泄漏）。

### 交叉引用

当怀疑或确认绑定泄漏时，交叉引用：
- `memory-management.md` —— 绑定释放（支撑本检查项的静态规则）。
- `binding-compliance.md` —— 绑定释放规则。
