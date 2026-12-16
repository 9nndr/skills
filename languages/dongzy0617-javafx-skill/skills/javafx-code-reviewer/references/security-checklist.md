# 安全合规检查清单（Security Compliance Checklist）

本文档是"深度合规审计"维度中安全规则的判定标准，涵盖 4 个检查项：SQL 注入防护、路径遍历防护、硬编码密钥检测与 WebView 安全。默认严重度基线：重要（安全漏洞）。与 `javafx-developer` 的安全规则同源。

> **安全优先原则**：安全问题绝不可降级为次要。SQL 注入与路径遍历可能导致数据泄露或系统损坏，硬编码密钥可能导致凭据泄露，不安全的 WebView 配置可能导致任意代码执行。

---

## 检查项 1：SQL 注入防护（SQL Injection Prevention）

**聚焦**：SQL 是否使用预处理语句（PreparedStatement）防注入，是否未拼接 SQL 字符串。

**通过标准**：
- 所有 SQL 查询使用 `PreparedStatement` + 参数化查询（`?` 占位符）
- 使用 MyBatis 时，用 `#{param}` 而非 `${param}`（后者是字符串拼接，有注入风险）
- 使用 JPA / Hibernate 时，用命名参数或位置参数，不拼接 JPQL / HQL
- 用户输入不被直接拼接到 SQL 语句中

**失败标准**（任一即失败）：
- 使用 `Statement` + 字符串拼接 SQL（如 `"SELECT * FROM users WHERE name = '" + input + "'"`）
- MyBatis XML 使用 `${param}` 接收用户输入（字符串拼接，SQL 注入）
- JPA 使用字符串拼接 JPQL（`"FROM User WHERE name = '" + input + "'"`）
- 排序字段、表名等动态 SQL 无白名单校验

**严重度基线**：严重（SQL 注入导致数据泄露/篡改/删除）

**错误示例**：
```java
// Statement + string concatenation, SQL injection
Statement stmt = conn.createStatement();
String sql = "SELECT * FROM users WHERE name = '" + userName + "'";
ResultSet rs = stmt.executeQuery(sql);  // If userName = "'; DROP TABLE users; --" then disaster
```
```xml
<!-- MyBatis using ${} to receive user input, SQL injection -->
<select id="findByName" resultType="User">
    SELECT * FROM users WHERE name = '${name}'
</select>
```

**正确示例**：
```java
// PreparedStatement parameterized query
PreparedStatement ps = conn.prepareStatement("SELECT * FROM users WHERE name = ?");
ps.setString(1, userName);  // Parameterized, automatic escaping
ResultSet rs = ps.executeQuery();
```
```xml
<!-- MyBatis using #{} parameterization -->
<select id="findByName" resultType="User">
    SELECT * FROM users WHERE name = #{name}
</select>
```

---

## 检查项 2：路径遍历防护（Path Traversal Prevention）

**聚焦**：文件路径是否使用 `normalize()` 防遍历，是否未直接拼接用户输入路径。

**通过标准**：
- 文件操作使用 `Paths.get()` + `Path.normalize()` 处理路径
- 用户输入的文件名/路径经过校验，拒绝包含 `../` 或 `..\` 的路径
- 使用 `Path.toAbsolutePath()` 后，验证路径位于允许的根目录内
- 文件下载/上传场景对文件名进行白名单校验或随机重命名

**失败标准**（任一即失败）：
- 直接拼接用户输入路径到文件系统路径（如 `new File("uploads/" + fileName)`）
- 无 `../` 路径遍历校验
- 未使用 `normalize()` 规范化路径
- 允许绝对路径输入（如用户输入 `/etc/passwd`）

**严重度基线**：严重（路径遍历导致任意文件读/写）

**错误示例**：
```java
// Directly concatenating user-input file name, path traversal
String fileName = request.getParameter("file");
File file = new File("uploads/" + fileName);  // fileName = "../../etc/passwd" -> path traversal
FileInputStream fis = new FileInputStream(file);
```

**正确示例**：
```java
// normalize() + path validation
String fileName = request.getParameter("file");
Path basePath = Paths.get("uploads/").toAbsolutePath().normalize();
Path targetPath = basePath.resolve(fileName).normalize();

// Verify that the resolved path is still within the allowed root directory
if (!targetPath.startsWith(basePath)) {
    throw new SecurityException("Illegal path access");
}
FileInputStream fis = new FileInputStream(targetPath.toFile());
```

---

## 检查项 3：硬编码密钥检测（Hardcoded Secrets Detection）

**聚焦**：是否存在硬编码密钥（数据库密码、API 密钥、加密密钥等），是否使用配置文件或环境变量。

**通过标准**：
- 数据库密码、API 密钥、加密密钥、JWT 密钥等敏感信息不硬编码在源代码中
- 敏感信息通过配置文件（`application.yml` / `application.properties`）或环境变量注入
- 配置文件中的敏感信息使用占位符（如 `${DB_PASSWORD}`）引用环境变量
- 密钥管理使用专业方案（如 Spring Cloud Config、Vault）

**失败标准**（任一即失败）：
- 源代码中硬编码数据库密码（如 `DriverManager.getConnection("jdbc:...", "admin", "password123")`）
- 源代码中硬编码 API 密钥/密文
- 源代码中硬编码加密密钥（如 `AES` 密钥直接写在代码中）
- 配置文件中明文存储密码而未使用占位符

**严重度基线**：严重（密钥泄露导致系统被攻破）

**错误示例**：
```java
// Hardcoded database password
Connection conn = DriverManager.getConnection(
    "jdbc:mysql://localhost:3306/mydb",
    "admin",
    "P@ssw0rd123"  // Hardcoded password
);

// Hardcoded API key
private static final String API_KEY = "sk-1234567890abcdef";  // Hardcoded
```

**正确示例**：
```java
// Read from environment variables / config
@Value("${spring.datasource.password}")
private String dbPassword;

Connection conn = DriverManager.getConnection(dbUrl, dbUser, dbPassword);
```
```yaml
# application.yml using environment variable placeholders
spring:
  datasource:
    url: ${DB_URL:jdbc:mysql://localhost:3306/mydb}
    username: ${DB_USER:admin}
    password: ${DB_PASSWORD}  # Read from environment variable, no default value provided
```

---

## 检查项 4：WebView 安全（WebView Security）

**聚焦**：WebView 是否限制 JavaScript，是否限制内容来源，是否禁用不必要功能。

**通过标准**：
- `WebView` 的 `WebEngine` 在加载不受信任内容时禁用 JavaScript（`setJavaScriptEnabled(false)`）
- 或仅加载受信任的 HTTPS 内容，并限制在已知域名内
- 禁用 `WebEngine` 本地文件访问（`setAllowFileAccess(false)`，JavaFX 24+）
- 不通过 `WebEngine.loadContent()` 加载用户输入的 HTML（XSS 风险）
- 通过 `setCreatePopupHandler` 控制或禁用 `WebView` 弹窗

**失败标准**（任一即失败）：
- `WebView` 在未禁用 JavaScript 的情况下加载用户输入或不受信任的 URL
- 通过 `loadContent()` 加载用户输入的 HTML 字符串（XSS）
- `WebView` 可访问的内容来源不受限制
- `WebView` 未经校验即允许访问本地文件系统

**严重度基线**：重要（不安全的 WebView 配置可能导致 XSS 或任意代码执行）
- 升级条件：启用 JavaScript 加载完全不受信任的外部内容 → 严重

**错误示例**：
```java
// WebView loading user-input URL with JavaScript enabled
WebView webView = new WebView();
WebEngine engine = webView.getEngine();
engine.setJavaScriptEnabled(true);  // JS enabled
String userInput = urlField.getText();
engine.load(userInput);  // Loading user-input URL, may access malicious pages

// loadContent loading user-input HTML (XSS)
String html = userInput;  // User-input HTML
engine.loadContent(html);  // May execute malicious JS
```

**正确示例**：
```java
// Restrict JavaScript + only load trusted HTTPS
WebView webView = new WebView();
WebEngine engine = webView.getEngine();
engine.setJavaScriptEnabled(false);  // Disable JS (for untrusted content)

// Only allow loading trusted domains
String url = urlField.getText().trim();
if (isTrustedDomain(url)) {  // Whitelist validation
    engine.load(url);
} else {
    showError("Access to this address is not allowed");
}

// Safe content loading (trusted HTML only)
engine.loadContent(sanitizedHtml);  // HTML after escaping
```
