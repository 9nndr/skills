# 内存管理规则（Memory Management Rules）

本文档是"内存泄漏风险"维度的判定标准，涵盖 7 个检查项（对应设计规格 3.4 节）。它审查监听器、绑定、静态引用等结构是否存在泄漏风险。本维度的违规默认严重度为严重。与 `javafx-developer` 的 `data-binding-patterns.md` 同源；详细的绑定释放规则参见跨维度文档 `binding-compliance.md`。

> **核心风险**：JavaFX 的事件监听器与绑定机制是内存泄漏的高发区。监听器注册后会持有目标对象的引用；若在视图销毁时未移除，旧的 Controller 无法被 GC 回收，会持续接收事件并占用内存。

---

## 检查项 1：监听器移除（Listener Removal）

**聚焦**：通过 `addListener()` 注册的 `ChangeListener` / `ListChangeListener` 是否在视图销毁时通过 `removeListener()` 移除。

**通过标准**：
- 所有通过 `addListener()` 注册的监听器在视图销毁时通过 `removeListener()` 移除
- 监听器引用保存为字段，确保移除的是同一实例
- 移除操作在 `setOnCloseRequest`、视图切换回调或自定义 `dispose()` 方法中执行

**失败标准**（任一即失败）：
- 已注册的 `ChangeListener` / `ListChangeListener` 没有对应的 `removeListener()` 调用
- 使用匿名 lambda 注册监听器而未保存引用，导致无法移除
- 视图切换 / Stage 关闭时未执行任何监听器清理

**严重度基线**：严重
- 降级条件：监听器对象生命周期与 Controller 相同（同生共死）→ 重要
- 升级条件：已引发 OOM 或可复现的内存增长 → 保持严重

**错误示例**：
```java
// Registered listener but no cleanup method, old Controller cannot be GC'd after view switching
public class DetailController implements Initializable {
    @Override
    public void initialize(URL location, ResourceBundle resources) {
        model.addItemListener((ListChangeListener<Item>) c -> updateView());
        // No removeListener, no dispose, no setOnCloseRequest
    }
}
```

**正确示例**：
```java
// Save listener reference, remove in dispose()
public class DetailController implements Initializable {
    private ListChangeListener<Item> itemListener;

    @Override
    public void initialize(URL location, ResourceBundle resources) {
        itemListener = (ListChangeListener<Item>) c -> updateView();
        model.getItems().addListener(itemListener);
    }

    /** Called when the view is destroyed, removes the listener */
    public void dispose() {
        model.getItems().removeListener(itemListener);
    }
}
// In view-switching callback: oldController.dispose();
```

> **需要进行运行时验证**
> - 静态分析无法确定是否已发生 OOM 或内存正在增长
> - 动态检查：开发者的 TestFX 脚手架（`mvn test`）可通过长周期测试/重复操作检测内存增长模式（配合 JVM 内存监控）
> - 若静态结果不确定（OOM 风险不明），触发 `mvn test` 动态验证加以确认
> - 动态结论与静态启发式判断冲突时，以动态结论为准

---

## 检查项 2：绑定释放（Binding Disposal）

**聚焦**：`Bindings.createXxxBinding()` 返回的 Binding 对象在不再需要时是否调用 `dispose()`。

**通过标准**：
- 通过 `Bindings.createXxxBinding()` 创建的 Binding 对象保存为字段，并在视图销毁时调用 `dispose()`
- 短生命周期视图（对话框、弹窗）中的绑定在关闭时释放
- 通过 `bind()` 建立的单向绑定在视图销毁时调用 `unbind()`

**失败标准**（任一即失败）：
- 通过 `Bindings.createXxxBinding()` 创建的绑定未保存引用，导致无法调用 `dispose()`
- 在长生命周期视图中反复创建绑定而不释放，导致绑定链累积
- 创建的绑定在视图销毁时未释放

**严重度基线**：严重
- 降级条件：短生命周期视图（如对话框）→ 重要
- 升级条件：长生命周期视图（主窗口）且绑定较多 → 保持严重

> **补充规则**：详细的绑定释放判定标准与好/坏示例参见 `binding-compliance.md - 绑定释放规则`。

**错误示例**：
```java
// Creates a new Binding on every refresh without releasing, binding chain accumulates
@FXML
private void handleRefresh() {
    // Creates a new Binding each time, old ones not released
    label.textProperty().bind(Bindings.createStringBinding(
        () -> computeLabel(), model.nameProperty(), model.ageProperty()));
}
```

**正确示例**：
```java
// Save Binding reference, release on dispose
private StringBinding labelBinding;

@Override
public void initialize(URL location, ResourceBundle resources) {
    labelBinding = Bindings.createStringBinding(
        () -> computeLabel(), model.nameProperty(), model.ageProperty());
    label.textProperty().bind(labelBinding);
}

public void dispose() {
    label.textProperty().unbind();
    labelBinding.dispose();
}
```

---

## 检查项 3：弱引用使用（Weak Reference Usage）

**聚焦**：长生命周期对象上的监听器是否考虑使用 `WeakChangeListener` / `WeakListChangeListener`。

**通过标准**：
- 注册在长生命周期对象（全局 Model、单例 Service）上的监听器使用 `WeakChangeListener` / `WeakListChangeListener`
- 或在短生命周期 Controller 销毁时确保显式 `removeListener`
- 使用弱引用监听器时，持有原始监听器的强引用（防止被过早 GC）

**失败标准**（任一即失败）：
- 在长生命周期对象上注册普通（非弱）监听器且无移除机制
- 使用 `WeakChangeListener` 但未持有原始监听器的强引用，导致监听器被过早回收而失效

**严重度基线**：重要

**错误示例**：
```java
// Registering a regular listener on a global Model (long-lived) with no removal mechanism
public class GlobalModel {
    private static final GlobalModel INSTANCE = new GlobalModel();
    // ...
}
// In Controller
GlobalModel.getInstance().addListener((ChangeListener<String>) (obs, old, val) -> {
    updateView();  // Regular listener, still held by Model after Controller is destroyed
});
```

**正确示例**：
```java
// Wrap with WeakChangeListener
private ChangeListener<String> strongRef;  // Maintain strong reference to prevent premature GC

@Override
public void initialize(URL location, ResourceBundle resources) {
    strongRef = (obs, old, val) -> updateView();
    GlobalModel.getInstance().nameProperty().addListener(
        new WeakChangeListener<>(strongRef));
}
```

---

## 检查项 4：静态引用检测（Static Reference Detection）

**聚焦**：静态字段是否持有 UI 组件（`Stage`、`Node`）的引用，阻止 GC 回收。

**通过标准**：
- 静态字段不持有 UI 组件（`Stage`、`Node`、`Scene`、`Control`）的强引用
- 若需要全局访问 UI 组件，使用 `WeakReference` 或 `ObjectProperty<T>` 并在适当时机清除
- 静态字段只持有无状态工具对象、配置常量等

**失败标准**（任一即失败）：
- `static` 字段持有 `Stage`、`Node`、`Control` 等 UI 组件的引用
- 静态集合缓存 UI 组件且无清除机制
- 单例类持有 UI 组件引用，且单例生命周期长于 UI 组件

**严重度基线**：严重（不可降级）

**错误示例**：
```java
// Static field holding Stage reference, after Stage is closed it is still retained by the static reference, cannot be GC'd
public class StageManager {
    private static Stage mainStage;

    public static void setMainStage(Stage stage) {
        mainStage = stage;  // Static reference leak
    }
}
```

**正确示例**：
```java
// Option 1: Change to instance field
public class StageManager {
    private Stage mainStage;  // Instance field, reclaimed together with Manager
    public void setMainStage(Stage stage) { this.mainStage = stage; }
}

// Option 2: Use WeakReference
public class StageManager {
    private static WeakReference<Stage> mainStageRef;
    public static void setMainStage(Stage stage) {
        mainStageRef = new WeakReference<>(stage);
    }
}

// Option 3: Use ObjectProperty and clear on close
public class StageManager {
    private static final ObjectProperty<Stage> mainStage = new SimpleObjectProperty<>();
    public static ObjectProperty<Stage> mainStageProperty() { return mainStage; }
    public static void clear() { mainStage.set(null); }
}
```

---

## 检查项 5：匿名内部类（Anonymous Inner Classes）

**聚焦**：事件处理器匿名内部类是否隐式持有外部 Controller 引用，导致泄漏。

**通过标准**：
- 匿名内部类 / lambda 捕获的外部引用可在 Controller 销毁时释放
- 事件处理器在 `dispose()` 中通过 `setOnXxx(null)` 清除或解除绑定
- 长生命周期对象上的匿名监听器使用弱引用或显式移除

**失败标准**（任一即失败）：
- 在长生命周期对象上注册匿名内部类监听器且无移除机制（匿名内部类隐式持有外部类 `this` 引用）
- 注册到外部长生命周期对象的事件处理器在视图销毁时未清除

**严重度基线**：重要

**错误示例**：
```java
// Registering an anonymous listener on a long-lived EventBus, implicitly holding Controller
public class MyController implements Initializable {
    @Override
    public void initialize(URL location, ResourceBundle resources) {
        // Anonymous lambda implicitly holds this (MyController), EventBus holds lambda -> Controller cannot be GC'd
        GlobalEventBus.subscribe(UserUpdatedEvent.class, e -> refreshView());
    }
    // No unsubscribe
}
```

**正确示例**：
```java
// Save listener reference, unsubscribe on dispose
public class MyController implements Initializable {
    private Consumer<UserUpdatedEvent> handler;

    @Override
    public void initialize(URL location, ResourceBundle resources) {
        handler = e -> refreshView();
        GlobalEventBus.subscribe(UserUpdatedEvent.class, handler);
    }

    public void dispose() {
        GlobalEventBus.unsubscribe(UserUpdatedEvent.class, handler);
    }
}
```

---

## 检查项 6：Stage 关闭清理（Stage Close Cleanup）

**聚焦**：`setOnCloseRequest` 或视图切换回调是否执行资源清理。

**通过标准**：
- `Stage.setOnCloseRequest()` 或 `setOnHiding()` 执行资源清理
- 视图切换通过回调调用旧 Controller 的 `dispose()` 方法
- 清理内容包括：停止 `Timeline` / `Animation`、关闭流、释放绑定、移除监听器
- 视图销毁时 `ScheduledService` 被 `cancel()`

**失败标准**（任一即失败）：
- Stage 关闭或视图切换时未执行任何资源清理
- 运行中的 `Timeline` / `Animation` / `ScheduledService` 未停止
- 打开的文件流 / 数据库连接未关闭

**严重度基线**：严重

**错误示例**：
```java
// No cleanup logic on Stage close, Timeline keeps running
public class DashboardController implements Initializable {
    private Timeline timeline;
    @Override
    public void initialize(URL location, ResourceBundle resources) {
        timeline = new Timeline(new KeyFrame(Duration.seconds(1), e -> refresh()));
        timeline.setCycleCount(Animation.INDEFINITE);
        timeline.play();
    }
    // No setOnCloseRequest cleanup, timeline still running after Stage is closed
}
```

**正确示例**：
```java
// Stop Timeline and release resources on Stage close
public class DashboardController implements Initializable {
    private Timeline timeline;

    @Override
    public void initialize(URL location, ResourceBundle resources) {
        timeline = new Timeline(new KeyFrame(Duration.seconds(1), e -> refresh()));
        timeline.setCycleCount(Animation.INDEFINITE);
        timeline.play();
    }

    public void dispose() {
        if (timeline != null) timeline.stop();
        // Other cleanup: remove listeners, release bindings, etc.
    }
}
// In Application or parent controller
stage.setOnCloseRequest(e -> dashboardController.dispose());
// Or on view switching
oldController.dispose();
```

---

## 检查项 7：双向绑定解除（Bidirectional Binding Unbinding）

**聚焦**：通过 `bindBidirectional()` 建立的绑定在视图销毁时是否调用 `unbindBidirectional()`。

**通过标准**：
- 通过 `bindBidirectional()` 建立的双向绑定在视图销毁时调用 `unbindBidirectional()`
- 双向绑定涉及的两个属性在视图销毁后不再相互影响
- 自定义 `StringConverter`（双向绑定中常用）无状态泄漏

**失败标准**（任一即失败）：
- 使用 `bindBidirectional()` 但在视图销毁时未调用 `unbindBidirectional()`
- 视图销毁后双向绑定仍生效，导致已关闭视图的属性被意外修改

**严重度基线**：严重
- 降级条件：短生命周期视图（如对话框）→ 重要

**错误示例**：
```java
// Bidirectional binding established but no unbinding
@Override
public void initialize(URL location, ResourceBundle resources) {
    nameField.textProperty().bindBidirectional(viewModel.nameProperty());
    ageField.textProperty().bindBidirectional(viewModel.ageProperty(),
        new NumberStringConverter());
    // No unbindBidirectional, binding still in effect after view is destroyed
}
```

**正确示例**：
```java
@Override
public void initialize(URL location, ResourceBundle resources) {
    nameField.textProperty().bindBidirectional(viewModel.nameProperty());
    ageField.textProperty().bindBidirectional(viewModel.ageProperty(),
        new NumberStringConverter());
}

public void dispose() {
    // Unbind bidirectional bindings when the view is destroyed
    nameField.textProperty().unbindBidirectional(viewModel.nameProperty());
    ageField.textProperty().unbindBidirectional(viewModel.ageProperty());
}
```
