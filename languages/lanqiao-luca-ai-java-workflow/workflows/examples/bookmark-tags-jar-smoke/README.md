**目的**：将现有 Spring 书签标签替换应用打包成 JAR，启动同一制品并通过真实 HTTP 请求验收业务行为。

**适用于**：在 POSIX 环境使用 Python 3.9+、JDK 17+ 与 Maven 3.6.3+ 的本地演练。数据和演示身份均为虚构，实例只监听本机回环地址。

# 书签标签 JAR 验收

沿[验证方法](../../../standards/verification.md)复用[现有书签标签替换应用](../../../examples/workflow-bookmark-tags/README.md)。原案例用 MockMvc 验证 Spring 请求链，本例另外启动打包后的制品并验证实际端口的 HTTP 行为。

从项目根运行。将三个目录参数替换为工具安装目录和仓库外的 Maven 缓存目录。

```sh
python3 -B workflows/examples/bookmark-tags-jar-smoke/run.py \
  --java-home "<JDK目录>" \
  --maven-home "<Maven目录>" \
  --repository "<仓库外Maven缓存目录>"
```

默认只从公开 Maven Central 获取依赖。缓存已满足构建要求时可加 `--offline`。构建和实例运行使用临时目录。

| 验收层 | 本例观察 |
| --- | --- |
| 制品 | 校验原应用相对路径和文件摘要，运行 Maven 测试并生成 Boot JAR。记录 JAR 摘要，核对 `Main-Class` 和 `Start-Class` |
| 实例 | 从此 JAR 启动 Spring Boot，绑定 `127.0.0.1` 并由系统分配端口，确认启动和监听结果来自本次启动的进程 |
| 接口 | 向该实例的实际端口发出 `PUT /bookmarks/{id}/tags` 请求。缺少版本的探测须返回 HTTP 400 和 `MISSING_VERSION`，通过后继续验证业务行为 |
| 业务正例 | 合法替换对标签去首尾空白并去重，版本增加 1，所有者、标题和收藏序号保持原样 |
| 业务反例 | 有效标签中混入空白时返回 HTTP 400 和 `INVALID_TAG`，旧版本返回 HTTP 409 和 `STALE_VERSION`。每次拒绝后在当前版本以等效标签集合再发请求，核对响应中的标签、版本和保留字段未变化 |
| 停止与回收 | 本次启动的进程退出，回收临时工作目录 |

实际运行在 Darwin arm64，使用 Azul JDK 17.0.21.1、Maven 3.9.11 和 Spring Boot 3.5.16。依赖来自预填的公开 Maven Central 缓存，验收以 `--offline` 执行。Maven 的 13 项测试全部通过，启动后的接口探测和 5 项 HTTP 业务观测均通过，进程已停止。

[运行回执](result.json)记录此次实际本地运行的制品摘要和逐项结果。脚本将本次验收的 JSON 摘要输出到标准输出，复跑以当次输出和退出状态为准。

拒绝之后用等效的替换请求核对可观察状态。应用以内存保存书签，本例覆盖单实例的 HTTP 行为。审计计数由原案例的服务断言覆盖。演示请求头只提供虚构身份，真实认证、生产部署和数据库持久化需各自验证。

返回：[Workflow 案例目录](../README.md)。
