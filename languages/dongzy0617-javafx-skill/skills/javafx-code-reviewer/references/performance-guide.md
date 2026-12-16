# 性能优化指南（Performance Optimization Guide）

本文档是"性能"维度的判定标准，涵盖 9 个检查项（对应设计规格 3.5 节）。它审查代码是否存在性能瓶颈，是否遵循 JavaFX 性能优化最佳实践。默认严重度基线：重要。详细的绑定效率规则参见跨维度文档 `binding-compliance.md`。

---

## 检查项 1：TableView 虚拟化（TableView Virtualization）

**聚焦**：大数据集是否依赖 `TableView` 虚拟化，是否误用 `ListView` + 手动渲染导致性能下降。

**通过标准**：
- 大数据集列表展示使用 `TableView` 或 `ListView`，依赖其内置虚拟化（仅渲染可见行）
- 不在 CellFactory 中创建重量级节点（如嵌套 FXML、大量子节点）
- `CellFactory` 正确实现 `updateItem`，复用单元格而非每次都创建新节点

**失败标准**（任一即失败）：
- 使用 `VBox` / `FlowPane` 等非虚拟化容器手动渲染大量数据行（所有节点同时存在于场景图中）
- `CellFactory` 每次 `updateItem` 都创建新控件而不复用单元格
- 在 `CellFactory` 中加载 FXML 或执行耗时操作

**严重度基线**：重要

**错误示例**：
```java
// Using VBox to manually render 1000 rows, all nodes in the scene graph simultaneously
for (User user : users) {
    HBox row = new HBox(new Label(user.getName()), new Label(user.getEmail()));
    dataContainer.getChildren().add(row);  // No virtualization, huge memory and rendering overhead
}
```

**正确示例**：
```java
// Use TableView virtualization, only visible rows are rendered
TableView<User> table = new TableView<>();
TableColumn<User, String> nameCol = new TableColumn<>("Name");
nameCol.setCellValueFactory(c -> c.getValue().nameProperty());
table.setItems(users);  // Virtualization, automatically only renders visible rows
```

---

## 检查项 2：批量更新（Batch Updates）

**聚焦**：对 `ObservableList` 的批量修改是否使用 `setAll()` 一次性替换，而非循环逐个 `add()`。

**通过标准**：
- 批量数据替换使用 `setAll(collection)`（触发 1 次变更事件）
- 批量添加使用 `addAll(collection)`（触发 1 次变更事件），而非循环 `add()`
- 需要静默批量更新时，使用 `FXCollections.observableArrayList` + `beginChange()` / `endChange()`

**失败标准**（任一即失败）：
- 循环 `add()` 逐个添加（触发 N 次变更事件，TableView 频繁重绘）
- 循环 `remove()` 逐个删除（触发 N 次变更事件）
- 在 FX 线程上对大数据集（>10000）执行未经优化的批量操作

**严重度基线**：重要
- 降级条件：数据量 < 100 条 → 次要
- 升级条件：数据量 > 10000 条且在 FX 线程执行 → 严重

**错误示例**：
```java
// Loop add, triggers 5000 change events
List<User> loaded = userService.loadAll();
for (User user : loaded) {
    users.add(user);  // Each add triggers a ListChangeListener
}
```

**正确示例**：
```java
// Use setAll for one-time replacement, only triggers 1 change event
List<User> loaded = userService.loadAll();
users.setAll(loaded);  // 1 event, TableView repaints only once
```

> **需要进行运行时验证**
> - 静态分析无法确定实际运行时数据量
> - 动态检查：开发者的 TestFX 脚手架（`mvn test`，见 `javafx-developer/templates/test/`）可断言数据加载后 TableView 的行数
> - 若静态结果不确定（数据量未知），触发 `mvn test` 动态验证加以确认
> - 动态结论与静态启发式判断冲突时，以动态结论为准

---

## 检查项 3：节流/防抖（Throttle/Debounce）

**聚焦**：高频输入（搜索框、滑块）是否使用防抖计时器，避免每次输入都触发全量刷新。

**通过标准**：
- 搜索框输入使用防抖（如延迟 300ms 后触发搜索，期间输入重置计时器）
- 滑块（`Slider`）拖动使用防抖或 `AnimationTimer` 节流
- 高频事件（`textProperty` 变化、`valueProperty` 变化）不直接触发重量级操作

**失败标准**（任一即失败）：
- 搜索框每次按键都触发数据库查询或网络请求（无防抖）
- `Slider.valueProperty` 每次变化都触发重算（无节流）
- 高频事件处理器中包含重量级操作（文件 I/O、数据库查询）

**严重度基线**：重要

**错误示例**：
```java
// Triggers search on every keystroke, typing "hello" triggers 5 queries
searchField.textProperty().addListener((obs, old, text) -> {
    List<Result> results = searchService.search(text);  // Query on every keystroke
    resultsList.setAll(results);
});
```

**正确示例**：
```java
// Use debounce, search is triggered 300ms after input stops
Timeline debounceTimer = new Timeline();
searchField.textProperty().addListener((obs, old, text) -> {
    debounceTimer.stop();
    KeyFrame frame = new KeyFrame(Duration.millis(300), e -> {
        List<Result> results = searchService.search(text);
        resultsList.setAll(results);
    });
    debounceTimer.getKeyFrames().setAll(frame);
    debounceTimer.play();
});
```

---

## 检查项 4：CSS 选择器效率（CSS Selector Efficiency）

**聚焦**：CSS 是否避免深度嵌套选择器，是否避免在循环中切换样式类。

**通过标准**：
- CSS 选择器简洁，避免深度嵌套（如 `.root .vbox .hbox .button`）
- 样式切换使用样式类（`getStyleClass().add()`）而非 `setStyle()` 行内
- 循环中无频繁的 `getStyleClass().add()` / `remove()` 样式类切换

**失败标准**（任一即失败）：
- CSS 选择器深度嵌套（> 3 层），匹配开销高
- 在循环中使用 `setStyle()` 设置行内样式（每次触发 CSS 重算）
- 在循环中频繁切换 `styleClass`（每次切换触发 CSS 重新匹配）

**严重度基线**：重要
- 降级条件：仅个别选择器略微过深，不影响整体性能 → 次要

**错误示例**：
```java
// setStyle in loop, triggers CSS recalculation each time
for (Node node : nodes) {
    node.setStyle("-fx-background-color: #ff0000;");  // Inline style, poor performance
}
```
```css
/* Deeply nested selector */
.root .content .panel .form .button { -fx-background-color: blue; }
```

**正确示例**：
```java
// Use style classes, defined in CSS
for (Node node : nodes) {
    node.getStyleClass().add("highlight");  // Batch add style class
}
```
```css
/* Concise selector */
.highlight { -fx-background-color: #ff0000; }
```

---

## 检查项 5：懒加载（Lazy Loading）

**聚焦**：重量级视图 / 标签页是否使用懒加载，而非启动时全量初始化。

**通过标准**：
- `Tab` / `TabPane` 内容仅在首次切换到该 Tab 时加载（懒加载）
- 重量级视图（图表、大表格）仅在需要显示时创建
- 启动时仅初始化主视图，子视图按需加载

**失败标准**（任一即失败）：
- 启动时全量初始化所有 Tab 内容（包括未访问的 Tab）
- `start()` 中一次性将所有视图加载进内存
- 重量级组件（如 `WebView`、大型图表）在启动时创建但未立即显示

**严重度基线**：重要

**错误示例**：
```java
// Full initialization of all Tab content at startup
TabPane tabPane = new TabPane();
tabPane.getTabs().addAll(
    createUsersTab(),      // Immediately load user management
    createOrdersTab(),     // Immediately load order management
    createReportsTab(),    // Immediately load reports (heavy)
    createSettingsTab()    // Immediately load settings
);
```

**正确示例**：
```java
// Tab content lazy loading, created on first switch
TabPane tabPane = new TabPane();
Tab usersTab = new Tab("User Management");
usersTab.selectedProperty().addListener((obs, wasSel, isSel) -> {
    if (isSel && usersTab.getContent() == null) {
        usersTab.setContent(createUsersTab());  // Load on first switch
    }
});
```

---

## 检查项 6：布局计算（Layout Computation）

**聚焦**：是否在循环中调用 `layout()` / `requestLayout()`，是否避免不必要的 `autosize()`。

**通过标准**：
- 循环中无手动 `layout()` 或 `requestLayout()` 调用
- 依赖 JavaFX 自动布局机制，仅在必要时手动触发
- 批量修改节点属性后一次性触发布局，而非每次修改后都触发

**失败标准**（任一即失败）：
- 在循环中调用 `layout()` 或 `requestLayout()`（每次迭代触发一次完整布局）
- 不必要地调用 `autosize()`（JavaFX 会自动处理）
- 在 `layoutChildren()` 中执行重量级操作

**严重度基线**：重要

**错误示例**：
```java
// Calling requestLayout in loop, triggers layout pass on each iteration
for (Node node : nodes) {
    node.setPrefSize(100, 50);
    node.requestLayout();  // Triggers layout on each iteration, extremely poor performance
}
```

**正确示例**：
```java
// After batch modifications, JavaFX automatically merges layout passes
for (Node node : nodes) {
    node.setPrefSize(100, 50);
    // Do not manually call requestLayout, JavaFX automatically handles it in the next pulse
}
```

---

## 检查项 7：图片加载（Image Loading）

**聚焦**：大图片是否在后台线程加载并缩放，是否避免在 FX 线程解码大图片。

**通过标准**：
- 大图片在后台线程解码并缩放，完成后通过 `Platform.runLater()` 设置到 `ImageView`
- 使用 `Image` 后台加载构造器：`new Image(url, true)`（后台加载）
- 大图片在设置前缩放到显示尺寸，避免在内存中保留全分辨率图片

**失败标准**（任一即失败）：
- 在 FX 线程加载大图片（如 `new Image("file:big-photo.jpg")` 同步加载），阻塞 UI
- 加载大图片而不缩放，在内存中保留全分辨率图片（内存浪费）
- 在 `ImageView.setImage()` 之前在 FX 线程解码

**严重度基线**：重要

**错误示例**：
```java
// Synchronously loading a large image on the FX thread, blocking UI
@FXML
private void loadImage() {
    Image image = new Image("file:/photos/large.jpg");  // Synchronous load, blocks
    imageView.setImage(image);
}
```

**正确示例**：
```java
// Option 1: Background loading
Image image = new Image("file:/photos/large.jpg", true);  // true = background loading
imageView.setImage(image);

// Option 2: Task background decoding + scaling
Task<Image> loadTask = new Task<>() {
    @Override
    protected Image call() {
        Image full = new Image("file:/photos/large.jpg");
        // Scale to display size
        return scaleImage(full, 400, 300);
    }
};
loadTask.setOnSucceeded(e -> imageView.setImage(loadTask.getValue()));
new Thread(loadTask).start();
```

---

## 检查项 8：FilteredList 效率（FilteredList Efficiency）

**聚焦**：`FilteredList` 的 predicate 是否过于复杂，大数据集是否考虑索引优化。

**通过标准**：
- `FilteredList` 的 predicate 逻辑简洁，无重量级操作（无 I/O、无复杂计算）
- 大数据集（> 10000）考虑使用索引或预过滤优化
- predicate 不在每次求值时创建新对象

**失败标准**（任一即失败）：
- `FilteredList` 的 predicate 执行数据库查询或文件 I/O
- predicate 过于复杂（多层嵌套条件、对大数据集做正则匹配），导致过滤延迟
- 大数据集未优化，每次输入变化都全量重新过滤

**严重度基线**：重要
- 降级条件：数据量 < 1000 条 → 次要

**错误示例**：
```java
// Predicate executes heavy regex matching + database query
FilteredList<User> filtered = new FilteredList<>(users);
filtered.predicateProperty().bind(Bindings.createObjectBinding(() -> {
    Pattern pattern = Pattern.compile(searchField.getText());  // Compiles regex each time
    return user -> {
        // Database query in predicate, extremely slow
        return pattern.matcher(user.getName()).matches()
            && dbService.isActive(user.getId());
    };
}, searchField.textProperty()));
```

**正确示例**：
```java
// Predicate logic is concise, pre-compiled regex, no I/O
FilteredList<User> filtered = new FilteredList<>(users);
filtered.predicateProperty().bind(Bindings.createObjectBinding(() -> {
    String query = searchField.getText().toLowerCase();
    if (query.isEmpty()) return null;  // No filtering
    return user -> user.getName().toLowerCase().contains(query);  // Pure memory operation
}, searchField.textProperty()));
```

---

## 检查项 9：绑定效率（Binding Efficiency）

**聚焦**：是否避免在循环中创建 `Bindings.createXxxBinding()`，计算型绑定是否可采用更高效的替代方案。

**通过标准**：
- 不在循环中创建 `Bindings.createXxxBinding()`（每次创建都会构建新的绑定链，内存与 CPU 开销高）
- 简单属性映射使用 `bind()` 直接绑定，而非用 `createXxxBinding` 包装
- 复杂计算型绑定评估是否可使用 `SelectBinding` / `ObjectBinding` 等更高效的 API
- 绑定的创建在初始化时一次性完成，而非每次事件触发时重建

**失败标准**（任一即失败）：
- 在循环或高频事件中创建 `Bindings.createXxxBinding()`（绑定链累积）
- 简单的双属性映射使用 `createXxxBinding` 而非直接 `bind` / `add` / `subtract`
- 绑定依赖项过多（> 5），任一依赖变化时触发全量重算

**严重度基线**：重要

> **补充规则**：详细的绑定效率判定标准与好/坏示例参见 `binding-compliance.md - 绑定效率规则`。

**错误示例**：
```java
// Creating bindings in a loop, each iteration builds a new binding chain
for (Item item : items) {
    Label label = new Label();
    label.textProperty().bind(Bindings.createStringBinding(
        () -> item.getName() + " (" + item.getCount() + ")",
        item.nameProperty(), item.countProperty()));
    container.getChildren().add(label);
}
// If items change frequently, binding chains accumulate, memory leak + performance degradation
```

**正确示例**：
```java
// Simple mapping uses Bindings.concat or direct arithmetic binding
label.textProperty().bind(
    item.nameProperty().concat(" (").concat(item.countProperty().asString()).concat(")")
);
// Or reuse cells in CellFactory, only updating text on updateItem
```
