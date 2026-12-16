# 数据绑定合规（Data Binding Compliance）

本文档为**跨维度文档**；它不对应单一维度，而是同时服务于三个维度：内存泄漏（绑定释放）、性能（绑定效率）与深度合规（Properties 空值安全）。与 `javafx-developer` 的 `data-binding-patterns.md` 同源。

| 检查项 | 服务维度 | 严重度基线 |
|--------|----------|------------|
| 绑定释放规则 | 内存泄漏风险 | 严重 |
| 绑定效率规则 | 性能 | 重要 |
| Properties 空值安全 | 深度合规审计 | 重要 |

---

## 检查项 1：绑定释放规则（Binding Disposal Rules）（服务维度：内存泄漏风险）

**聚焦**：`Bindings.createXxxBinding()` 返回的 Binding 对象在不再需要时是否调用 `dispose()`；单向/双向绑定在视图销毁时是否解除绑定。

**通过标准**：
- 通过 `Bindings.createXxxBinding()` 创建的 Binding 保存为字段，并在视图销毁时调用 `dispose()`
- 通过 `bind()` 建立的单向绑定在视图销毁时调用 `unbind()`
- 通过 `bindBidirectional()` 建立的双向绑定在视图销毁时调用 `unbindBidirectional()`
- 不在循环或高频事件中反复创建 Binding 而未释放旧对象

**失败标准**（任一即失败）：
- 通过 `Bindings.createXxxBinding()` 创建的 Binding 未保存引用，导致无法调用 `dispose()`
- 视图销毁时未调用 `unbind()` / `unbindBidirectional()` / `dispose()`
- 反复创建新 Binding 替换旧对象而未释放旧对象（绑定链累积 = 内存泄漏）

**严重度基线**：严重
- 降级条件：短生命周期视图（如对话框）→ 重要
- 升级条件：长生命周期视图（主窗口）且绑定较多 → 保持严重

**错误示例**：
```java
// Repeatedly creating Bindings without releasing, binding chain accumulates causing memory leak
@FXML
private void handleRefresh() {
    // Creates a new Binding on every refresh, old ones not disposed
    statusLabel.textProperty().bind(Bindings.createStringBinding(
        () -> "Total " + users.size() + " items",
        Bindings.size(users)));
}

// Cannot release after creation (reference not saved)
public void init() {
    label.textProperty().bind(Bindings.createStringBinding(
        () -> compute(), model.prop1(), model.prop2()));
    // Binding object created anonymously, cannot find reference for dispose
}
```

**正确示例**：
```java
// Save Binding reference, release on dispose
private StringBinding statusBinding;

@Override
public void initialize(URL location, ResourceBundle resources) {
    statusBinding = Bindings.createStringBinding(
        () -> "Total " + users.size() + " items",
        Bindings.size(users));
    statusLabel.textProperty().bind(statusBinding);
}

public void dispose() {
    statusLabel.textProperty().unbind();  // Unbind first
    if (statusBinding != null) {
        statusBinding.dispose();           // Then release Binding
    }
}
```

> **关键区别**：`unbind()` 移除属性与 Binding 之间的关联（属性可被再次赋值），而 `dispose()` 释放 Binding 的内部资源（移除其所有依赖项上的监听器）。两者都必须调用，顺序为先 `unbind()`，后 `dispose()`。

---

## 检查项 2：绑定效率规则（Binding Efficiency Rules）（服务维度：性能）

**聚焦**：是否避免在循环中创建 `Bindings.createXxxBinding()`，计算型绑定是否可采用更高效的替代方案。

**通过标准**：
- 不在循环或高频事件中创建 `Bindings.createXxxBinding()`
- 简单算术绑定使用 Fluent API（如 `add` / `subtract` / `multiply` / `divide`），而非用 `createXxxBinding` 包装
- 字符串拼接使用 `Bindings.concat()` 或 `concat()`，而非用 `createStringBinding` 手动拼接
- 绑定的创建在初始化时一次性完成，运行时仅更新数据源
- 绑定依赖项保持在合理范围内（建议 < 5），避免级联重算

**失败标准**（任一即失败）：
- 在循环中创建 `Bindings.createXxxBinding()`（绑定链累积，内存与 CPU 开销高）
- 简单的双属性映射使用 `createXxxBinding` 而非 Fluent API（不必要的开销）
- 绑定依赖项过多（> 10），任一变化触发全量重算
- 在 `ChangeListener` 中手动同步 UI（应使用声明式绑定同步）

**严重度基线**：重要

**错误示例**：
```java
// Simple arithmetic wrapped with createXxxBinding, inefficient
NumberBinding total = Bindings.createDoubleBinding(
    () -> price.get() * quantity.get(),
    price, quantity);

// Creating bindings in a loop
for (Item item : items) {
    Label label = new Label();
    label.textProperty().bind(Bindings.createStringBinding(
        () -> item.getName() + ": " + item.getCount(),
        item.nameProperty(), item.countProperty()));
    container.getChildren().add(label);
}

// Manual sync with ChangeListener (should use binding)
price.addListener((obs, old, val) -> totalLabel.setText(
    String.valueOf(val.doubleValue() * quantity.get())));
```

**正确示例**：
```java
// Simple arithmetic with Fluent API
NumberBinding total = price.multiply(quantity);

// String concatenation with concat
label.textProperty().bind(
    item.nameProperty().concat(": ").concat(item.countProperty().asString()));

// Declarative binding, no manual listening needed
totalLabel.textProperty().bind(total.asString());
```

---

## 检查项 3：Properties 空值安全（Properties Null Safety）（服务维度：深度合规审计）

**聚焦**：`SimpleLongProperty.set(null)` 及同类基本类型 Property 的空值处理是否可防止 NPE。

**通过标准**：
- 基本类型 Properties（`IntegerProperty`、`LongProperty`、`DoubleProperty`、`FloatProperty`、`BooleanProperty`）的 `set()` 不接受 null
- 从数据库或外部数据源读取可能为 null 的值时，在 `set()` 之前进行空值检查
- `ObjectProperty<T>` 的 `set(null)` 合法，但在使用 `get()` 返回值前需检查 null
- 双向绑定中的 `StringConverter.fromString()` 对空字符串返回默认值而非 null

**失败标准**（任一即失败）：
- `SimpleIntegerProperty.set(null)` / `SimpleLongProperty.set(null)` 等（抛出 `NullPointerException`）
- 从数据库读取 `null` 后直接 `set()` 到基本类型 Property
- `NumberStringConverter` 在双向绑定中转换空字符串导致 NPE
- `ObjectProperty` 的 `get()` 返回值未做空值检查直接调用其方法

**严重度基线**：重要

> **关键事实**：`SimpleIntegerProperty`、`SimpleLongProperty`、`SimpleDoubleProperty`、`SimpleFloatProperty`、`SimpleBooleanProperty` 的 `set()` 方法接受基本类型参数；若传入 `null`（例如从 `Number` 自动拆箱），将抛出 `NullPointerException`。这是 Spring Boot + MyBatis 场景中的常见陷阱。

**错误示例**：
```java
// Database returns null, directly set to LongProperty, NPE
public void loadFromDb(UserEntity entity) {
    id.set(entity.getId());      // If getId() returns null -> NPE
    age.set(entity.getAge());    // If getAge() returns null -> NPE
}

// NumberStringConverter converting empty string in bidirectional binding, NPE
ageField.textProperty().bindBidirectional(viewModel.ageProperty(),
    new NumberStringConverter());
// User clears input box -> fromString("") -> may return null -> ageProperty.set(null) -> NPE
```

**正确示例**：
```java
// Null check before set
public void loadFromDb(UserEntity entity) {
    id.set(entity.getId() != null ? entity.getId() : 0);
    age.set(entity.getAge() != null ? entity.getAge() : 0);
}

// Custom Converter to handle empty strings
public class SafeNumberConverter extends NumberStringConverter {
    @Override
    public Number fromString(String value) {
        if (value == null || value.trim().isEmpty()) {
            return 0;  // Empty string returns default value, not null
        }
        return super.fromString(value);
    }
}
ageField.textProperty().bindBidirectional(viewModel.ageProperty(),
    new SafeNumberConverter());
```
