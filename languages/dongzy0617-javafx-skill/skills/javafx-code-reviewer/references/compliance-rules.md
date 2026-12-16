# 编码 / 命名 / Spring Boot / 版本 / API 合规（Coding / Naming / Spring Boot / Version / API Compliance）

本文档是"深度合规审计"维度（对应设计规格 3.6 节）的主要参考文档之一，涵盖 5 类检查项：命名规范、编码标准、Spring Boot 陷阱、版本兼容性与 API 误用检测。默认严重度基线：次要。安全规则参见 `security-checklist.md`；CSS 合规参见 `css-compliance.md`；Properties 空值安全参见 `binding-compliance.md`。

---

## 检查项 1：命名规范（Naming Conventions）

**聚焦**：类名使用 PascalCase，方法/变量名使用 camelCase，常量使用 SCREAMING_SNAKE_CASE。

**通过标准**：
- 类名、接口名、枚举名使用 PascalCase（如 `UserController`、`UserService`）
- 方法名、变量名、字段名使用 camelCase（如 `handleSave`、`userName`）
- 常量（`static final`）使用 SCREAMING_SNAKE_CASE（如 `MAX_RETRY_COUNT`、`DEFAULT_TIMEOUT`）
- 包名全部小写，不含下划线或特殊字符（如 `com.example.app.controller`）
- 泛型类型参数使用单个大写字母（如 `T`、`E`、`K`、`V`）

**失败标准**（任一即失败）：
- 类名使用 camelCase 或 snake_case（如 `userController`、`user_controller`）
- 方法名/变量名使用 PascalCase 或 SCREAMING_SNAKE_CASE
- 常量使用 camelCase（如 `maxRetryCount`）
- 包名包含大写字母或下划线

**严重度基线**：次要
- 升级条件：公共 API 命名违反规范并影响调用方 → 重要

**错误示例**：
```java
// Non-standard naming
public class userController {        // Class name should be PascalCase
    private int Max_count = 100;     // Constant should be SCREAMING_SNAKE_CASE
    private String UserName;         // Field should be camelCase

    public void HandleSave() { }     // Method should be camelCase
}
```

**正确示例**：
```java
// Standard naming
public class UserController {
    private static final int MAX_COUNT = 100;  // Constant SCREAMING_SNAKE_CASE
    private String userName;                    // Field camelCase

    public void handleSave() { }                // Method camelCase
}
```

---

## 检查项 2：编码标准（Coding Standards）

**聚焦**：UTF-8 编码、4 空格缩进、显式导入（不使用通配符）、公共 API 带 Javadoc。

**通过标准**：
- 所有源文件使用 UTF-8 编码
- 缩进使用 4 个空格，不使用制表符
- 使用显式导入（如 `import javafx.scene.control.Button;`），不使用通配符（`import javafx.scene.control.*;`）
- 公共 API（公共方法、公共类）带 Javadoc 注释
- 复杂逻辑使用行内注释说明

**失败标准**（任一即失败）：
- 文件编码不是 UTF-8（如 GBK、ISO-8859-1），导致乱码
- 使用制表符缩进或缩进不一致
- 使用通配符导入（`import ...*;`）
- 公共 API 缺少 Javadoc

**严重度基线**：次要（通配符导入、缺少 Javadoc 等不影响运行时）

**错误示例**：
```java
// Wildcard imports
import javafx.scene.control.*;
import javafx.collections.*;

// Tab indentation + missing Javadoc
public class UserService {
	public User findById(Long id) {  // Tab indentation
		return repository.findById(id);  // Public method without Javadoc
	}
}
```

**正确示例**：
```java
// Explicit imports
import javafx.scene.control.Button;
import javafx.scene.control.Label;
import javafx.collections.FXCollections;
import javafx.collections.ObservableList;

// 4-space indentation + Javadoc
public class UserService {
    /**
     * Find a user by ID.
     * @param id the user ID, must not be null
     * @return the user object, or null if not found
     */
    public User findById(Long id) {
        return repository.findById(id);
    }
}
```

---

## 检查项 3：Spring Boot 陷阱（Spring Boot Pitfalls）

**聚焦**：主类是否未直接继承 `Application`，Controller 是否注解 `@Scope("prototype")`，是否配置 `web-application-type: none`。

**通过标准**：
- Spring Boot 启动类（包含 `main` 方法的类）不直接继承 `Application`，拆分为启动类 + JavaFX 入口类
- Controller 注解 `@Component` 与 `@Scope("prototype")`，避免单例状态污染
- `application.yml` 将 `spring.main.web-application-type` 设为 `none`（JavaFX 应用无需 Web 服务器）
- 不引入 `spring-boot-devtools`（或设为 optional 并禁用 restart）

**失败标准**（任一即失败）：
- 启动类直接 `extends Application`（引发 "JavaFX runtime components are missing" 错误）
- Controller 只注解 `@Component` 而未注解 `@Scope("prototype")`，单例 Controller 持有 @FXML 状态字段
- 未配置 `web-application-type: none`，启动时尝试初始化 Web 服务器
- 引入 `spring-boot-devtools` 而未禁用 restart（与 JavaFX Application 冲突）

**严重度基线**：
- 启动类直接继承 Application：严重（不可降级；引发 Spring 容器初始化异常）
- Controller 缺少 @Scope("prototype")：重要
  - 降级条件：单例 Controller 无状态字段 → 次要
  - 升级条件：单例 Controller 持有 @FXML 状态字段 → 保持重要

**错误示例**：
```java
// Startup class directly extends Application, causing runtime error
@SpringBootApplication
public class MyApp extends Application {
    @Override
    public void start(Stage stage) { /* ... */ }
    public static void main(String[] args) { launch(args); }
}
```
```java
// Controller is singleton but holds state fields
@Component
// Missing @Scope("prototype")
public class UserController implements Initializable {
    @FXML private TextField nameField;  // State pollution under singleton
}
```

**正确示例**：
```java
// Startup class does not extend Application
@SpringBootApplication
public class MyApp {
    static ConfigurableApplicationContext springContext;
    public static void main(String[] args) {
        springContext = SpringApplication.run(MyApp.class, args);
        Application.launch(JavaFXApp.class, args);
    }
}
// JavaFX entry class separately extends Application
public class JavaFXApp extends Application {
    @Override
    public void start(Stage stage) throws IOException {
        FXMLLoader loader = new FXMLLoader(getClass().getResource("/fxml/main.fxml"));
        loader.setControllerFactory(MyApp.springContext::getBean);
        stage.setScene(new Scene(loader.load()));
        stage.show();
    }
}
```
```java
// Controller annotated with @Scope("prototype")
@Component
@Scope("prototype")
public class UserController implements Initializable {
    @FXML private TextField nameField;
}
```
```yaml
# application.yml configuration
spring:
  main:
    web-application-type: none
```

---

## 检查项 4：版本兼容性（Version Compatibility）

**聚焦**：JavaFX 24+ 是否配置 `--enable-native-access=javafx.graphics`，版本选择是否遵循 LTS 路线图。

**通过标准**：
- JavaFX 24+ 项目在 `module-info.java` 或 JVM 参数中配置 `--enable-native-access=javafx.graphics`
- 版本选择遵循 LTS 路线图：JavaFX 21 LTS（JDK 17+）或 JavaFX 25 LTS（JDK 23+）
- JavaFX 17 LTS 标注为支持至 2026.10
- JavaFX 26 标注为已发布（非"计划中"/"预期"）
- JDK 版本与 JavaFX 版本兼容

**失败标准**（任一即失败）：
- JavaFX 24+ 项目未配置 `--enable-native-access=javafx.graphics`
- 推荐已过期的版本（如 JavaFX 17 LTS 而未注明 2026.10 停止支持）
- 将 JavaFX 25 标注为"计划中"或"预期"（实际已是已发布的 LTS）
- 将 JavaFX 26 标注为"计划中"（实际已发布）
- JDK 版本与 JavaFX 版本不兼容

**严重度基线**：重要（版本配置错误导致运行时警告或功能缺失）

**错误示例**：
```java
// JavaFX 24+ without --enable-native-access configured
// Runtime will output warning: WARNING: A restricted method in java.lang.foreign.Linker has been called
```
```
// Version recommendation error
// "JavaFX 25 planned for release in 2025"  <- Actually already released, should not be marked as "planned"
```

**正确示例**：
```xml
<!-- Configure JVM arguments in pom.xml (JavaFX 24+) -->
<plugin>
    <groupId>org.openjfx</groupId>
    <artifactId>javafx-maven-plugin</artifactId>
    <configuration>
        <options>
            <option>--enable-native-access=javafx.graphics</option>
        </options>
    </configuration>
</plugin>
```
```
// Accurate version matrix
// JavaFX 21 LTS - JDK 17+, mature and stable, recommended
// JavaFX 25 LTS - JDK 23+, latest LTS
// JavaFX 26 - released, latest features
// JavaFX 17 LTS - supported until 2026.10
```

---

## 检查项 5：API 误用检测（API Misuse Detection）

**聚焦**：是否使用了不存在的 API（如 `select()`、`@FXML dispose()`），是否使用了已弃用的 ControlsFX `Dialogs.create()`。

**通过标准**：
- 不使用 `ObservableValue.select()`（此 API 不存在；正确用法是 `Bindings.select()` 或 `SelectBinding`）
- 不宣称存在 `@FXML dispose()` 生命周期方法（JavaFX 没有此类自动回调；必须自定义 `dispose()` 并手动调用）
- 不使用已弃用的 ControlsFX `Dialogs.create()` API（改用 JavaFX 原生 `Alert` / `Dialog`）
- 不使用不存在的流式属性选择 API（如 `Person.select(p -> ...)`）
- 不使用已弃用的 API（如 `javafx.scene.web.HTMLEditor` 的过时方法）

**失败标准**（任一即失败）：
- 使用不存在的 `observableValue.select(func)` API
- 注解 `@FXML private void dispose()` 并期望框架自动调用它
- 使用已弃用的 ControlsFX `Dialogs.create().owner(stage).message("...").showInformation()` API
- 使用不存在的流式属性选择 API

**严重度基线**：重要（使用不存在的 API 导致编译错误或运行时异常）

**错误示例**：
```java
// Using the nonexistent select() API
StringBinding name = person.select(p -> p.getName());  // select() does not exist

// Claiming @FXML dispose() is a lifecycle method
@FXML
private void dispose() {  // @FXML dispose() does not exist, will not be automatically called
    model.removeListener(listener);
}

// Using deprecated ControlsFX Dialogs API
Dialogs.create()
    .owner(stage)
    .title("Notice")
    .message("Saved successfully")
    .showInformation();
```

**正确示例**：
```java
// Use Bindings.select or direct property access
StringBinding name = Bindings.selectString(person, "name");

// Custom dispose() method (without @FXML), called manually
public void dispose() {  // Regular public method
    model.removeListener(listener);
}
// Manually call in view-switching callback: oldController.dispose();

// Use JavaFX native Alert
Alert alert = new Alert(Alert.AlertType.INFORMATION);
alert.setTitle("Notice");
alert.setHeaderText(null);
alert.setContentText("Saved successfully");
alert.showAndWait();
```
