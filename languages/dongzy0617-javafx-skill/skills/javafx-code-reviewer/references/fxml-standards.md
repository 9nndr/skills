# FXML 标准（FXML Standards）

本文档是"FXML 标准"维度的判定标准，涵盖 8 个检查项（对应设计规格 3.3 节）。它审查 FXML 文件与 Controller 之间的映射、资源加载方式与标记用法。默认严重度基线：重要。与 `javafx-developer` 的质量检查清单 · fx:id 项同源。

---

## 检查项 1：fx:id 匹配（fx:id Matching）

**聚焦**：FXML 中的每个 `fx:id` 是否在 Controller 中有对应的 `@FXML` 字段，反之亦然。

**通过标准**：
- FXML 中每个 `fx:id="xxx"` 在 Controller 中有对应的 `@FXML private Type xxx;` 字段
- Controller 中每个 `@FXML` 字段在 FXML 中有对应的 `fx:id`
- 字段类型与 FXML 中对应的控件类型匹配（如 `fx:id="nameField"` 对应 `@FXML private TextField nameField;`）

**失败标准**（任一即失败）：
- FXML 中存在 `fx:id` 但 Controller 中没有对应的 `@FXML` 字段（运行时抛出 `LoadException`）
- Controller 中存在 `@FXML` 字段但 FXML 中没有对应的 `fx:id`（字段为 null）
- 字段类型与控件类型不匹配

**严重度基线**：重要（不可降级；运行时总会抛出 `LoadException`）

**错误示例**：
```xml
<!-- FXML: fx:id="saveBtn" -->
<Button fx:id="saveBtn" text="Save"/>
```
```java
// Field name in Controller does not match
@FXML private Button saveButton;  // Should be saveBtn
```

**正确示例**：
```xml
<Button fx:id="saveBtn" text="Save"/>
```
```java
// fx:id and @FXML field correspond one-to-one
@FXML private Button saveBtn;
```

---

## 检查项 2：Controller 映射（Controller Mapping）

**聚焦**：`fx:controller` 路径是否正确指向 Controller 的全限定类名。

**通过标准**：
- `fx:controller` 使用 Controller 的全限定类名（如 `com.example.app.controller.UserController`）
- 类名与实际 Controller 类完全一致（含大小写）
- Controller 类存在且可被 FXMLLoader 通过反射实例化（或通过 controllerFactory 创建）

**失败标准**（任一即失败）：
- `fx:controller` 路径错误（包名或类名拼写错误）
- 使用简单类名而非全限定类名（除非已配置 controllerFactory）
- Controller 类不存在

**严重度基线**：重要

**错误示例**：
```xml
<!-- Using simple class name, FXMLLoader cannot locate it -->
<VBox fx:controller="UserController">
```

**正确示例**：
```xml
<!-- Using fully qualified class name -->
<VBox fx:controller="com.example.app.controller.UserController">
```

---

## 检查项 3：脚本禁用（Script Prohibition）

**聚焦**：FXML 中是否使用 `<fx:script>`（应禁止；逻辑必须放在 Controller 中）。

**通过标准**：
- FXML 文件不含 `<fx:script>` 标签
- 所有业务逻辑与事件处理在 Controller 或 ViewModel 中实现
- FXML 保持纯声明式，仅描述 UI 结构与绑定

**失败标准**（任一即失败）：
- FXML 使用 `<fx:script>` 嵌入 JavaScript 或其他脚本逻辑
- FXML 使用内联表达式处理业务逻辑

**严重度基线**：重要

**错误示例**：
```xml
<!-- Embedding script logic in FXML -->
<Button text="Calculate" onAction="#calculate">
    <fx:script>
        var result = parseInt(a) + parseInt(b);
        label.setText(result);
    </fx:script>
</Button>
```

**正确示例**：
```xml
<!-- FXML purely declarative, logic in Controller -->
<Button text="Calculate" onAction="#handleCalculate"/>
```
```java
@FXML
private void handleCalculate() {
    int result = parseInt(aField.getText()) + parseInt(bField.getText());
    resultLabel.setText(String.valueOf(result));
}
```

---

## 检查项 4：事件处理器（Event Handlers）

**聚焦**：`onAction="#method"` 引用的方法是否在 Controller 中存在且签名正确。

**通过标准**：
- `onAction="#method"` / `onMouseClicked="#method"` 等引用的方法在 Controller 中存在
- 方法签名为 `void method(ActionEvent event)` 或 `void method()`（无参）
- 方法注解 `@FXML`（或为 public）
- 方法名与 FXML 中引用的名称一致（含大小写）

**失败标准**（任一即失败）：
- FXML 引用的事件处理方法在 Controller 中不存在（运行时抛出 `LoadException`）
- 方法签名不匹配（如应为 `void(ActionEvent)` 实际却是 `String method(ActionEvent)`）
- 方法为 private 且未注解 `@FXML`（FXMLLoader 无法访问）

**严重度基线**：重要

**错误示例**：
```xml
<!-- FXML references handleSave -->
<Button text="Save" onAction="#handleSave"/>
```
```java
// Method name in Controller does not match (should be handleSave)
@FXML
private void saveData(ActionEvent event) { /* ... */ }
```

**正确示例**：
```xml
<Button text="Save" onAction="#handleSave"/>
```
```java
// Method name matches, signature correct
@FXML
private void handleSave(ActionEvent event) { /* ... */ }

// Or no-arg version
@FXML
private void handleSave() { /* ... */ }
```

---

## 检查项 5：资源路径（Resource Paths）

**聚焦**：`FXMLLoader` 加载是否使用 `getClass().getResource()`，而非文件系统绝对路径。

**通过标准**：
- FXML / CSS 加载使用 `getClass().getResource("/fxml/xxx.fxml")` 或 `getClass().getResourceAsStream()`
- 资源文件置于 `src/main/resources` 下并通过 classpath 加载
- 以 `/` 开头的路径表示从 classpath 根加载
- 国际化资源使用 `ResourceBundle.getBundle("i18n.messages")` 加载

**失败标准**（任一即失败）：
- 使用文件系统绝对路径（如 `new File("C:/app/fxml/main.fxml")`）加载 FXML
- 使用相对路径 `new File("fxml/main.fxml")` 加载（打包后失效）
- 使用 `FileInputStream` 加载 classpath 资源
- 资源路径不以 `/` 开头，导致从当前包路径解析失败

**严重度基线**：重要

**错误示例**：
```java
// Using filesystem path, fails after packaging
FXMLLoader loader = new FXMLLoader(new File("fxml/main.fxml").toURI().toURL());
// Using FileInputStream
FXMLLoader loader = new FXMLLoader(new FileInputStream("fxml/main.fxml"));
```

**正确示例**：
```java
// Use getClass().getResource to load from classpath
FXMLLoader loader = new FXMLLoader(getClass().getResource("/fxml/main.fxml"));
Parent root = loader.load();
```

---

## 检查项 6：styleClass 一致性（styleClass Consistency）

**聚焦**：FXML 中引用的 `styleClass` 是否在对应 CSS 中定义。

**通过标准**：
- FXML 中 `styleClass="xxx"` 或 `styleClass="a b c"` 引用的每个样式类在对应 CSS 文件中定义
- CSS 样式表通过 `scene.getStylesheets().add()` 正确加载
- FXML 与 CSS 之间的样式类名一致（含大小写）

**失败标准**（任一即失败）：
- FXML 引用的 `styleClass` 在 CSS 中未定义（样式不生效）
- CSS 样式表未加载到 Scene 中，导致所有 styleClass 失效
- 样式类名拼写不一致（如 FXML 用 `button-primary`，CSS 定义 `.button_Primary`）

**严重度基线**：重要
- 降级条件：仅个别样式类未定义，不影响核心功能 → 次要

**错误示例**：
```xml
<!-- FXML references button-primary and card-shadow -->
<Button styleClass="button-primary"/>
<VBox styleClass="card-shadow"/>
```
```css
/* CSS only defines button-primary, missing card-shadow */
.button-primary { -fx-background-color: #2196f3; }
/* .card-shadow is not defined */
```

**正确示例**：
```xml
<Button styleClass="button-primary"/>
<VBox styleClass="card-shadow"/>
```
```css
/* Both style classes are defined in CSS */
.button-primary { -fx-background-color: #2196f3; }
.card-shadow { -fx-effect: dropshadow(gaussian, rgba(0,0,0,0.3), 10, 0, 0, 2); }
```

---

## 检查项 7：controllerFactory

**聚焦**：Spring Boot 场景下是否设置 `loader.setControllerFactory(springContext::getBean)`。

**通过标准**：
- 在 Spring Boot 集成项目中，FXMLLoader 设置了 `setControllerFactory(springContext::getBean)`
- Controller 注解 `@Component` 与 `@Scope("prototype")`，由 Spring 容器管理
- 通过 controllerFactory 注入的 Controller 可使用 `@Autowired` 依赖注入

**失败标准**（任一即失败）：
- Spring Boot 项目未设置 `controllerFactory`；Controller 由 FXMLLoader 默认的 `new` 创建，无法注入依赖
- `controllerFactory` 设置错误（如返回了错误的 Bean 类型）
- Controller 注解 `@Component` 但未设置 `controllerFactory`，导致 Spring 注入的依赖为 null

**严重度基线**：重要

**错误示例**：
```java
// Spring Boot project without controllerFactory, Controller dependencies cannot be injected
@FXMLLoader loader = new FXMLLoader(getClass().getResource("/fxml/main.fxml"));
// Missing loader.setControllerFactory(...)
Parent root = loader.load();
// @Autowired userService in UserController is null
```

**正确示例**：
```java
// Set controllerFactory, Controller created by Spring container
FXMLLoader loader = new FXMLLoader(getClass().getResource("/fxml/main.fxml"));
loader.setControllerFactory(springContext::getBean);
Parent root = loader.load();
// userService in UserController is injected
```

---

## 检查项 8：根元素命名空间（Root Element Namespace）

**聚焦**：是否声明 `xmlns:fx="http://javafx.com/fxml"`，FXML 版本是否与 JavaFX 版本匹配。

**通过标准**：
- 根元素声明 `xmlns:fx="http://javafx.com/fxml"`（或 `xmlns:fx="http://javafx.com/fxml/1"`）
- 若使用 JavaFX 特定版本的功能，声明对应的 `xmlns="http://javafx.com/javafx/XX"`（XX 为版本号）
- FXML 版本与项目的 JavaFX 版本兼容

**失败标准**（任一即失败）：
- 根元素未声明 `xmlns:fx` 命名空间，导致 `fx:id`、`fx:controller` 等标记解析失败
- FXML 声明的版本远高于项目实际 JavaFX 版本，使用了不支持的特性
- 缺少 XML 声明 `<?xml version="1.0" encoding="UTF-8"?>`

**严重度基线**：重要
- 降级条件：仅缺少版本声明但功能正常 → 次要

**错误示例**：
```xml
<!-- xmlns:fx namespace not declared -->
<VBox>
    <Button fx:id="btn" text="Button"/>  <!-- fx:id cannot be parsed -->
</VBox>
```

**正确示例**：
```xml
<?xml version="1.0" encoding="UTF-8"?>
<!-- Declare xmlns and xmlns:fx -->
<VBox xmlns="http://javafx.com/javafx/21"
      xmlns:fx="http://javafx.com/fxml"
      fx:controller="com.example.app.controller.MainController">
    <Button fx:id="btn" text="Button"/>
</VBox>
```
