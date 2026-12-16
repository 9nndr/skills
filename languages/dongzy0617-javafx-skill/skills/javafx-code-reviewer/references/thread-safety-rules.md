# UI 线程安全规则（UI Thread Safety Rules）

本文档是"UI 线程安全"维度的判定标准，涵盖 6 个检查项（对应设计规格 3.2 节）。它审查所有 UI 操作是否在 JavaFX Application Thread 上执行，后台任务是否正确处理。本维度的违规默认严重度为严重。与 `javafx-developer` 的架构规则 · 线程安全项同源。

> **核心原则**：在 JavaFX 中，UI 组件的所有创建与修改都必须在上 JavaFX Application Thread（FX 线程）执行。后台线程不得直接操作 UI；必须通过 `Platform.runLater()` 或 `Task` 回调切换到 FX 线程。

---

## 检查项 1：FX 线程更新（FX Thread Updates）

**聚焦**：所有 UI 组件更新是否在 JavaFX Application Thread 上执行。

**通过标准**：
- `setText`、`setItems`、`setVisible`、`setDisable`、`setStyle` 等所有 UI 组件操作在 FX 线程执行
- 事件处理器（`onAction`、`setOnMouseClicked` 等）中的代码默认在 FX 线程执行，无需额外处理
- `initialize()` 中的 UI 初始化代码在 FX 线程执行

**失败标准**（任一即失败）：
- 在 `Thread`、`Runnable`、`Task.call()` 或 `ExecutorService` 提交的线程中直接调用 UI 组件方法
- 在 `ScheduledService.call()` 中直接更新 UI
- 在监听非 FX 线程属性的 `ChangeListener` 中直接更新 UI

**严重度基线**：严重（不可降级；运行时总会抛出 `IllegalStateException: Not on FX application thread`）

**错误示例**：
```java
// Background thread directly updating UI, will throw IllegalStateException
new Thread(() -> {
    Thread.sleep(2000);
    statusLabel.setText("Done");  // Non-FX thread updating UI
}).start();
```

**正确示例**：
```java
// Option 1: Platform.runLater to switch back to FX thread
new Thread(() -> {
    Thread.sleep(2000);
    Platform.runLater(() -> statusLabel.setText("Done"));
}).start();

// Option 2: Use Task, update in succeeded callback (automatically on FX thread)
Task<Void> task = new Task<>() {
    @Override
    protected Void call() throws Exception {
        Thread.sleep(2000);
        return null;
    }
};
task.setOnSucceeded(e -> statusLabel.setText("Done"));
new Thread(task).start();
```

---

## 检查项 2：后台任务封装（Background Task Encapsulation）

**聚焦**：耗时操作是否使用 `Task<T>` 或 `Service` 封装，而非在事件处理器中直接阻塞。

**通过标准**：
- 耗时操作（数据库查询、文件 I/O、网络请求、繁重计算）使用 `Task<T>` 或 `Service` 封装到后台线程
- 事件处理器不含阻塞操作，仅触发后台任务并更新 UI 状态
- `Task` 的 `call()` 方法在后台线程执行，`setOnSucceeded` / `setOnFailed` 回调在 FX 线程执行

**失败标准**（任一即失败）：
- 直接在事件处理器中执行耗时操作（同步阻塞 FX 线程）
- 使用 `new Thread(() -> { ... }).start()` 而非 `Task` / `Service`，无法获取结果与异常
- 从后台线程直接更新 UI（参见检查项 1）

**严重度基线**：严重（阻塞 FX 线程导致 UI 卡死）

**错误示例**：
```java
// Executing time-consuming database query directly in event handler, blocking FX thread
@FXML
private void handleLoad() {
    List<User> users = userService.loadAll();  // Blocks FX thread
    userTable.setItems(FXCollections.observableArrayList(users));
}
```

**正确示例**：
```java
// Use Task encapsulation, background execution + FX thread update
@FXML
private void handleLoad() {
    Task<List<User>> loadTask = new Task<>() {
        @Override
        protected List<User> call() {
            return userService.loadAll();  // Background thread
        }
    };
    loadTask.setOnSucceeded(e ->
        userTable.setItems(FXCollections.observableArrayList(loadTask.getValue())));
    loadTask.setOnFailed(e ->
        showError("Load failed: " + loadTask.getException().getMessage()));
    new Thread(loadTask).start();
}
```

---

## 检查项 3：Platform.runLater 正确性（Platform.runLater Correctness）

**聚焦**：后台线程返回 UI 线程是否使用 `Platform.runLater()`，过度调用是否导致性能问题。

**通过标准**：
- 后台线程更新 UI 时使用 `Platform.runLater()` 切换到 FX 线程
- 高频更新场景使用节流（如将多次 `runLater` 调用合并为一次，或使用 `AnimationTimer`）
- `Task` 的 `updateMessage` / `updateProgress` / `updateValue` 方法内部处理线程切换，无需额外 `runLater`

**失败标准**（任一即失败）：
- 后台线程直接更新 UI 而未使用 `Platform.runLater()`（构成检查项 1 违规）
- 在紧密循环中频繁调用 `Platform.runLater()`，导致 FX 线程事件队列积压、UI 卡顿
- 在 `Task.call()` 中使用 `Platform.runLater()` 更新进度而非使用 `updateProgress()`（效率较低）

**严重度基线**：重要（过度调用导致性能问题）

**错误示例**：
```java
// Frequent runLater in tight loop, FX thread event queue backs up
Task<Void> task = new Task<>() {
    @Override
    protected Void call() {
        for (int i = 0; i < 100000; i++) {
            int finalI = i;
            Platform.runLater(() -> progressLabel.setText(String.valueOf(finalI)));
        }
        return null;
    }
};
```

**正确示例**：
```java
// Use Task's built-in updateMessage/updateProgress, automatic throttling
Task<Void> task = new Task<>() {
    @Override
    protected Void call() {
        for (int i = 0; i < 100000; i++) {
            updateProgress(i, 100000);  // Internally merged to FX thread
            updateMessage(String.valueOf(i));
        }
        return null;
    }
};
progressBar.progressProperty().bind(task.progressProperty());
progressLabel.textProperty().bind(task.messageProperty());
```

---

## 检查项 4：阻塞调用检测（Blocking Call Detection）

**聚焦**：FX 线程上是否存在 `Thread.sleep`、同步 I/O、网络请求或其他阻塞操作。

**通过标准**：
- FX 线程上无 `Thread.sleep()` 调用
- FX 线程上无同步文件 I/O（`Files.readAllBytes`、`InputStream.read` 阻塞等）
- FX 线程上无网络请求（`HttpURLConnection`、`Socket` 等）
- FX 线程上无锁等待（`Object.wait()`、无超时的 `Future.get()` 等）

**失败标准**（任一即失败）：
- 在事件处理器或 `initialize()` 中调用 `Thread.sleep()`
- 在 FX 线程上执行同步文件读/写
- 在 FX 线程上发起网络请求
- 在 FX 线程上调用无超时参数的 `Future.get()`（可能无限阻塞）

**严重度基线**：严重
- 降级条件：阻塞时间很短（< 16ms，如小型本地文件读取）→ 重要
- 升级条件：阻塞时间 > 1s 或涉及网络 I/O → 保持严重

**错误示例**：
```java
// Thread.sleep + synchronous network request on FX thread
@FXML
private void handleRefresh() {
    Thread.sleep(3000);  // Blocks FX thread for 3 seconds, UI freezes
    String data = fetchDataFromNetwork();  // Synchronous network request
    label.setText(data);
}
```

**正确示例**：
```java
// Move blocking operations to background Task
@FXML
private void handleRefresh() {
    Task<String> refreshTask = new Task<>() {
        @Override
        protected String call() throws Exception {
            Thread.sleep(3000);  // Background thread sleep
            return fetchDataFromNetwork();
        }
    };
    refreshTask.setOnSucceeded(e -> label.setText(refreshTask.getValue()));
    new Thread(refreshTask).start();
}
```

> **需要进行运行时验证**
> - 静态分析对阻塞时长只能提供启发式判断
> - 动态检查：开发者的 TestFX 脚手架（`mvn test`，见 `javafx-developer/templates/test/`）可执行测试断言，捕获 `IllegalStateException: Not on FX application thread` 等运行时异常
> - 若静态结果不确定（阻塞时间不明），触发 `mvn test` 动态验证加以确认
> - 动态结论与静态启发式判断冲突时，以动态结论为准

---

## 检查项 5：并发数据访问（Concurrent Data Access）

**聚焦**：跨线程共享数据是否使用 `synchronized` 或并发集合；`ObservableList` 修改是否总是在 FX 线程执行。

**通过标准**：
- 跨线程共享的可变数据使用 `synchronized` 块、`ConcurrentHashMap` 等并发集合，或 `AtomicXxx` 类
- `ObservableList` 的修改（`add`、`remove`、`setAll` 等）总是在 FX 线程执行
- 后台线程通过 `Platform.runLater()` 或 `Task` 回调修改 `ObservableList`
- 共享状态访问使用适当的同步机制

**失败标准**（任一即失败）：
- 后台线程直接修改 `ObservableList`（非线程安全；跨线程修改可能抛异常或导致数据不一致）
- 跨线程共享的可变数据无同步机制，存在竞态条件
- 在多线程间共享非线程安全的集合（`ArrayList`、`HashMap`）且无外部同步

**严重度基线**：严重（ObservableList 非线程安全；跨线程修改可能导致 UI 状态不一致或异常）

> **关键事实**：`ObservableList` 实现非线程安全。即使后台线程只 `add` 一个元素，也可能在 FX 线程渲染时触发 `ListChangeListener`，导致并发修改异常。

**错误示例**：
```java
// Background thread directly modifying ObservableList
ObservableList<User> users = FXCollections.observableArrayList();
new Thread(() -> {
    List<User> loaded = service.loadAll();
    users.addAll(loaded);  // Non-FX thread modifying ObservableList
}).start();
```

**正确示例**：
```java
// Background thread modifies via Platform.runLater or Task callback
ObservableList<User> users = FXCollections.observableArrayList();
Task<List<User>> task = new Task<>() {
    @Override
    protected List<User> call() {
        return service.loadAll();  // Background thread only reads
    }
};
task.setOnSucceeded(e -> users.addAll(task.getValue()));  // FX thread modifies
new Thread(task).start();
```

---

## 检查项 6：ScheduledService 使用（ScheduledService Usage）

**聚焦**：定时任务是否使用 `ScheduledService` 而非 `java.util.Timer`。

**通过标准**：
- 定时 / 周期任务使用 `javafx.concurrent.ScheduledService` 封装
- `ScheduledService` 的 `call()` 在后台线程执行，回调自动在 FX 线程上
- 若使用 `java.util.Timer`，其任务在更新 UI 时通过 `Platform.runLater()` 切换到 FX 线程

**失败标准**（任一即失败）：
- 使用 `java.util.Timer` / `TimerTask` 并在 `run()` 中直接更新 UI（非 FX 线程）
- 使用 `ScheduledExecutorService` 并直接更新 UI
- 定时任务未切换到 FX 线程即直接操作 UI 组件

**严重度基线**：重要

**错误示例**：
```java
// Using java.util.Timer and directly updating UI
Timer timer = new Timer();
timer.scheduleAtFixedRate(new TimerTask() {
    @Override
    public void run() {
        clockLabel.setText(LocalTime.now().toString());  // Non-FX thread
    }
}, 0, 1000);
```

**正确示例**：
```java
// Option 1: Use ScheduledService (recommended)
ScheduledService<Void> clockService = new ScheduledService<>() {
    @Override
    protected Task<Void> createTask() {
        return new Task<>() {
            @Override
            protected Void call() {
                updateMessage(LocalTime.now().toString());
                return null;
            }
        };
    }
};
clockService.setPeriod(Duration.seconds(1));
clockService.setOnSucceeded(e -> clockLabel.setText(clockService.getLastValue().toString()));
clockService.start();

// Option 2: Timer + Platform.runLater
timer.scheduleAtFixedRate(new TimerTask() {
    @Override
    public void run() {
        Platform.runLater(() -> clockLabel.setText(LocalTime.now().toString()));
    }
}, 0, 1000);
```
