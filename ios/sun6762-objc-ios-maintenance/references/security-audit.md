# 安全审计

当任务涉及 Objective-C iOS 安全审计、ATS 例外、明文 HTTP、SSL pinning、硬编码密钥、WKWebView JS bridge 注入面、URL scheme/deep link、Keychain、本地敏感数据或越狱检测时读取本文件。安全审计要区分“代码线索”“可利用路径”和“客户端无法单独保证的控制”。

## 快速目录

- 审计顺序
- ATS 与明文流量
- SSL Pinning
- 硬编码密钥与敏感配置
- WKWebView JS Bridge
- URL Scheme 与 Deep Link
- 本地敏感数据
- 越狱检测
- 扫描命令
- 验证清单

## 审计顺序

1. 先画数据流：敏感数据从哪里来、经过哪些网络/本地/JS/native 边界、最终到哪里。
2. 盘点攻击面：网络、WebView、deep link、剪贴板、文件、Keychain、日志、第三方 SDK。
3. 静态扫描只当线索。每条安全结论都要补调用路径、运行条件、可控输入和影响。
4. 优先修服务端或协议层根因；客户端保护是深度防御，不是唯一信任边界。
5. 对影响登录、支付、账号、安全风控的修改，要求灰度、回滚和监控。

## ATS 与明文流量

先扫描 `Info.plist` 和源码：

- `NSAppTransportSecurity`
- `NSAllowsArbitraryLoads`
- `NSExceptionDomains`
- `NSExceptionAllowsInsecureHTTPLoads`
- `http://`
- `setAllowsAnyHTTPSCertificate`

治理原则：

- 默认关闭全局 `NSAllowsArbitraryLoads`。
- 对确实无法立即迁移的域名使用最小 `NSExceptionDomains`，写清楚业务 owner、过期时间和迁移计划。
- 例外只给明确 host，不给通配大域。
- 内网、测试、抓包开关必须和生产配置隔离，避免 Release 包带出。
- 明文 HTTP 只允许非敏感、不可注入、可公开内容；登录态、token、支付、个人数据和配置开关都不能明文传输。

验证：

- 检查 Release 包实际 `Info.plist`，不要只看源码。
- 用 Charles/mitmproxy 或 Network Instruments 验证生产环境没有敏感明文请求。
- CI 对新增 `http://`、ATS 全局放开和测试证书信任做阻断或高优先级报警。

## SSL Pinning

Pinning 用来降低被中间人证书代理的风险，但会带来证书轮换、灾备和可用性风险。

设计选择：

- 优先 pin 公钥或 SPKI，而不是单张 leaf certificate。
- 支持主备 pin，至少覆盖下一张证书或备用 CA。
- pinning 只作用于明确业务域名，不要影响系统服务、CDN 第三方域名或 WebView 任意页面。
- 失败时记录域名、证书摘要、错误类型和网络环境；不要把详细敏感请求写日志。
- 提供远端开关或灰度策略时，要保证开关本身不能被明文或不可信配置劫持。

实现审查：

- 检查 `NSURLSessionDelegate` 的 `URLSession:didReceiveChallenge:completionHandler:` 是否总是调用 completion。
- 不允许生产代码无条件 `NSURLCredential credentialForTrust:`。
- 证书链验证和主机名验证不能被 pinning 逻辑绕过。
- WebView、NSURLSession、第三方网络库要分别确认；pinning 不会自动覆盖所有网络路径。

验证：

- 使用合法证书、错误 host、自签证书、过期证书、旧 pin、新 pin、无网络和 captive portal 分别测试。
- 验证证书轮换演练和回滚路径。

## 硬编码密钥与敏感配置

客户端包内任何 secret 都应视为可被提取。扫描目标：

- API key、client secret、private key、JWT signing secret、Basic auth、加密密钥、盐值、测试账号。
- `.m/.h/.mm/.plist/.xcconfig/.entitlements/.json/.pem/.p12/.mobileprovision`。
- Base64、hex、长随机字符串和带 `BEGIN PRIVATE KEY` 的内容。

治理原则：

- 不把服务端签名密钥、私钥或可提升权限的 secret 放客户端。
- 必须放客户端的 public API key 要做权限最小化、域名/bundle id 限制、速率限制和后端监控。
- 测试环境 secret 不进入生产 target，不提交到公开仓库。
- 日志、崩溃上报和 analytics 不输出 token、cookie、Authorization header、手机号、身份证或定位精度信息。

修复顺序：

1. 先判断 secret 是否真实可用、是否已泄漏到历史提交或发布包。
2. 真实 secret 立即轮换，撤销旧 key。
3. 把配置迁到后端、环境注入、Keychain 或受限配置服务，但不要把“远端配置”当作 secret 存储。
4. 增加扫描和提交前检查，避免回归。

## WKWebView JS Bridge

JS bridge 是高风险 native 能力入口。不要把 native API 暴露给任意网页。

审查点：

- `WKUserContentController addScriptMessageHandler:name:` 是否有 weak handler 或 teardown remove。
- message name 是否固定白名单。
- navigation 来源是否限定 `scheme`、`host`、path 和必要的 frame。
- payload 是否校验类型、必填字段、长度、枚举值和业务权限。
- 是否把 JS 传入字符串拼接进 `evaluateJavaScript:`，造成脚本注入。
- 是否把支付、分享、登录态、剪贴板、文件、相册等能力暴露给第三方页面。

建议：

- 使用统一 `WebSecurityPolicy` 做 host/scheme/message/payload 校验。
- native handler 不直接 perform selector；用明确 command enum 分发。
- 页面退出时取消加载、置空 delegate、移除 handler、停止观察 progress/title。
- 对第三方或不可信页面禁用 JS bridge，或使用隔离 web view configuration。

## URL Scheme 与 Deep Link

deep link 常把外部输入带进 native 路由：

- 自定义 scheme、Universal Links、push payload、剪贴板跳转、二维码、H5 唤端。
- 路由参数、redirect URL、回调 URL、页面 id、订单 id、活动配置。

审查点：

- 路由是否有白名单和登录/权限校验。
- 外部 URL 是否能打开内部调试、支付、账号、WebView 或文件页面。
- redirect 是否限制域名，避免 open redirect。
- 参数类型、长度、编码和重复 key 是否处理。
- URL 解码后是否拼接 SQL、JS、文件路径或 selector。

## 本地敏感数据

本地数据安全与 `references/data-persistence.md` 配合使用：

- token/password/session/private key 放 Keychain，并处理 accessibility、access group、账号隔离和退出登录清理。
- 后台 push 或 extension 读取 token 时确认 protected data 状态，不把 `errSecInteractionNotAllowed` 误判成登出。
- 敏感文件设置合适 `NSFileProtection`，不要放入可备份或可公开分享目录。
- 缓存、日志、crash breadcrumb 和数据库中避免明文个人敏感信息。
- 加密只保护静态数据，密钥管理和服务端撤销同样重要。

## 越狱检测

越狱检测只能作为风险信号，不能作为唯一安全边界。

常见信号：

- 可写系统路径、越狱文件路径、可疑动态库、调试器、注入框架、沙盒逃逸行为。
- `canOpenURL:` 检测 Cydia 等 scheme 需要 Info.plist 白名单，并且容易被绕过。

使用原则：

- 风险高时降级敏感能力、加强服务端二次校验或要求重新认证。
- 不把检测结果用于永久封禁，除非有服务端证据闭环。
- 检测逻辑不要导致审核风险、误伤企业/测试设备或崩溃。
- 所有关键安全决策仍应在服务端校验。

## 扫描命令

可先运行：

```bash
python3 scripts/scan_objc_risks.py /path/to/YourProject --category security
python3 scripts/scan_objc_risks.py /path/to/YourProject --category compliance
rg -n "NSAllowsArbitraryLoads|NSExceptionAllowsInsecureHTTPLoads|http://|setAllowsAnyHTTPSCertificate|credentialForTrust|addScriptMessageHandler|evaluateJavaScript|Authorization|api[_-]?key|secret|token|BEGIN .*PRIVATE KEY" /path/to/YourProject
```

扫描结果只表示需要人工复核。硬编码 key、ATS 例外和 JS bridge 命中是否可利用，取决于 target、configuration、运行环境、输入是否可控和服务端校验。

## 验证清单

- Release 包是否没有全局 ATS 放开和敏感明文 HTTP？
- 每个 ATS 例外是否有域名、owner、原因、过期时间和迁移计划？
- SSL pinning 是否保留系统信任链和主机名验证，并有主备 pin 与轮换演练？
- 生产代码是否不存在无条件信任证书或关闭校验？
- 客户端是否没有可提升权限的 secret；已泄漏 secret 是否完成轮换？
- 日志、crash、analytics 是否不包含 token、Authorization、cookie 和个人敏感信息？
- WKWebView JS bridge 是否有来源、message、payload 和权限白名单，并在 teardown 移除 handler？
- deep link 是否有路由白名单、登录态/权限校验和 redirect 限制？
- Keychain、文件保护、备份策略和退出登录清理是否覆盖敏感数据？
- 越狱检测是否只是风险信号，关键决策是否由服务端完成？
