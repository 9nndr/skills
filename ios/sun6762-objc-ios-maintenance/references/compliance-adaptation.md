# 废弃 API 与合规适配

当任务涉及 App Store 审核、隐私清单、Required Reason API、ATT/IDFA、权限体系、UIWebView/WKWebView、AddressBook、ALAssetsLibrary、UIAlertView、安全区、Dark Mode、Dynamic Type 或 iPad 多窗口时读取本文件。

## 快速目录

- 处理顺序
- UIWebView 迁移到 WKWebView
- WKWebView JS 交互与 cookie
- AddressBook 迁移到 Contacts
- ALAssetsLibrary 迁移到 Photos / PHPicker
- UIAlertView / UIActionSheet 迁移
- PrivacyInfo.xcprivacy 与 Required Reason API
- ATT / IDFA
- 相册 Limited 与精确定位
- 安全区、Dark Mode、Dynamic Type 与多窗口
- 验证清单

## 处理顺序

合规适配要先盘点，再迁移，不要只修编译错误：

1. 扫源码、storyboard/xib、Pod、静态库、闭源 framework 和最终包里的符号。
2. 按审核风险排序：`UIWebView`、隐私清单/Required Reason API、ATT/IDFA、权限文案和第三方 SDK 声明优先。
3. 对废弃 API 做小步替换，每类迁移都保留业务行为验证路径。
4. 每个 App target、extension target、framework/SDK target 都单独核对隐私清单、Info.plist 权限 key、entitlements 和链接产物。
5. 用真机覆盖权限矩阵、深色模式、字体放大、刘海屏/灵动岛、安全区、iPad 分屏和多窗口。

可先运行：

```bash
python3 scripts/scan_objc_risks.py /path/to/YourProject --category compliance
rg -n "UIWebView|AddressBook|ALAssetsLibrary|UIAlertView|UIActionSheet|ASIdentifierManager|advertisingIdentifier" /path/to/YourProject
```

脚本结果只是 review 线索。最终是否违规要结合二进制、第三方 SDK、App Store Connect 提示和业务行为判断。

## UIWebView 迁移到 WKWebView

`UIWebView` 是历史拒审高风险项。迁移时不仅要替换业务代码，也要检查 storyboard/xib、自研静态库、闭源 SDK 和最终二进制中是否仍有 `UIWebView` 字符串或符号。

迁移要点：

- 用 `WKWebView`、`WKWebViewConfiguration`、`WKNavigationDelegate`、`WKUIDelegate` 替代 `UIWebViewDelegate`。
- `stringByEvaluatingJavaScriptFromString:` 改为 `evaluateJavaScript:completionHandler:`，并处理异步返回和错误。
- `shouldStartLoadWithRequest:navigationType:` 改为 `webView:decidePolicyForNavigationAction:decisionHandler:`；`decisionHandler` 必须调用一次。
- `scalesPageToFit`、同步 JS 返回、共享 cookie、表单上传、页面 title/progress 等行为需要逐项对齐。
- storyboard/xib 里不能保留 `UIWebView` class；第三方 SDK 若仍引用，需要升级或替换。

不要把 `WKWebView` 本身做全局单例。`WKWebView` 是 view，有导航栈、delegate、scrollView、脚本 handler、页面生命周期、内存占用和当前页面状态；跨页面复用容易造成状态串扰、handler 泄漏、返回栈污染和释放困难。

可以做共享对象：

- 页面级 `OCMWebView : WKWebView`：封装加载、progress/title、teardown 和白名单拦截。
- `OCMWebViewFactory`：统一创建配置好的 web view。
- 共享 `WKProcessPool`：让同一登录态下的 web view 共享进程池和 cookie/session 边界。
- `OCMWebCookieCoordinator`：负责 `NSHTTPCookieStorage` 与 `WKHTTPCookieStore` 同步。
- `OCMWebSecurityPolicy`：统一 host、scheme、JS message name 和 payload 边界。
- `OCMWeakScriptMessageDelegate`：避免 `WKUserContentController` 强持有 handler。

本 skill 提供可复制模板：

```text
assets/snippets/webview/
├── OCMWebView.h/.m
├── OCMWebViewFactory.h/.m
├── OCMWebCookieCoordinator.h/.m
├── OCMWebSecurityPolicy.h/.m
└── OCMWeakScriptMessageDelegate.h/.m
```

每个页面持有自己的 `OCMWebView`。页面退出时取消加载、置空 delegate、移除 script message handler，并释放页面级状态。复制到业务项目后替换 `OCM` 前缀，按业务域名和 message name 配置白名单。

## WKWebView JS 交互与 cookie

JS bridge 是合规和安全边界，不要把 native 能力暴露给任意网页。

JS 交互建议：

- 只允许业务白名单内的 `scheme`、`host` 和必要 path 调用 native。
- message name 使用固定白名单，例如 `openPage`、`share`、`pay`，不要透传任意 selector。
- payload 做类型、字段、长度和来源校验；外部字符串进入 JS 前必须转义，避免拼接脚本。
- `WKUserContentController` 的 handler 会持有对象；使用 weak proxy，或在 `dealloc`/页面关闭时 `removeScriptMessageHandlerForName:`。
- `decidePolicyForNavigationAction` 中对外链、下载、唤端、支付回跳做明确 allow/deny/cancel；不要默认放行未知 scheme。
- 对高风险页面可考虑 App-Bound Domains；只有业务域名稳定、第三方跳转边界清楚时再启用。

Cookie 建议：

- iOS 11 以后优先通过 `WKWebsiteDataStore.defaultDataStore.httpCookieStore` 写入和读取 web cookie。
- 同一登录态使用同一个 `WKProcessPool` 和同一个 data store；隐私浏览或临时授权页使用 `nonPersistentDataStore`。
- 首次 load 前完成必要 cookie 同步；必要时同时给首个 `NSMutableURLRequest` 加 `Cookie` header，避免首跳丢 cookie。
- 不要假设 `NSHTTPCookieStorage` 和 `WKWebView` 自动完全同步。把同步做成独立协调器，并限制 cookie domain/path/secure/httpOnly。
- 退出登录时清理 `WKWebsiteDataStore` 中的 cookie、localStorage、IndexedDB 和缓存，同时清理 native cookie/session。

## AddressBook 迁移到 Contacts

`AddressBook` / `AddressBookUI` 迁移到 `Contacts` / `ContactsUI` 时，要重新确认授权和数据模型：

- `ABAddressBookRef` 改为 `CNContactStore`。
- `ABPeoplePickerNavigationController` 改为 `CNContactPickerViewController`。
- 按需声明 `keysToFetch`，不要一次拉取全部字段。
- `Info.plist` 保留准确的 `NSContactsUsageDescription`。
- `ABRecordID` 不要直接映射为长期业务主键；迁移后使用 `CNContact.identifier`，并准备联系人合并、删除、系统重建后的失效处理。
- 监听 `CNContactStoreDidChangeNotification` 后要重新 fetch，不要继续使用旧 contact 对象假设。

## ALAssetsLibrary 迁移到 Photos / PHPicker

`ALAssetsLibrary` / `ALAsset` 迁移时先区分业务需要：

- 只是让用户选图/视频：优先使用 `PHPickerViewController`。它不要求完整相册权限，更适合现代隐私模型。
- 需要管理用户相册、读取资源元数据或写入：使用 PhotoKit 的 `PHPhotoLibrary`、`PHAsset`、`PHImageManager`。
- 只保存图片/视频：评估 `PHAccessLevelAddOnly`，不要默认申请完整读取权限。
- 需要读取相册：使用 `PHAccessLevelReadWrite`，并处理 `PHAuthorizationStatusLimited`。

Limited 模式下不要假设“授权了就能看到全量相册”。UI 要允许用户继续选择更多照片，或明确展示当前只处理已授权资源。旧的 `assets-library://` URL 迁移后要做兼容解析和数据回填，不要把 URL 字符串当长期稳定 ID。

## UIAlertView / UIActionSheet 迁移

`UIAlertView` 和 `UIActionSheet` 改为 `UIAlertController`：

- alert 使用 `UIAlertControllerStyleAlert`。
- action sheet 使用 `UIAlertControllerStyleActionSheet`。
- iPad 上 action sheet 必须设置 `popoverPresentationController.sourceView/sourceRect` 或 `barButtonItem`，否则可能崩溃。
- 所有展示都在主线程，并确认当前 view controller 仍在 window 层级中。
- delegate 回调改为 action block，注意 block 捕获 `self` 的生命周期。

## PrivacyInfo.xcprivacy 与 Required Reason API

从 2024 年 App Store Connect 的审核要求开始，包含 Required Reason API 使用的 App 和 SDK 需要在隐私清单中声明 approved reason。维护旧工程时，应把 `PrivacyInfo.xcprivacy` 当成 target 级交付物，而不是只给主 App 随便补一个文件。

每个相关 target 盘点：

- `NSPrivacyCollectedDataTypes`：采集哪些数据、是否 linked to user、是否用于 tracking。
- `NSPrivacyTracking` 和 `NSPrivacyTrackingDomains`：是否跨 App/网站跟踪。
- `NSPrivacyAccessedAPITypes`：是否使用 Required Reason API，并填写批准原因。
- 第三方 SDK 的隐私清单、签名、版本和声明是否与实际集成一致。

常见 Required Reason API 类别：

- User Defaults：`NSUserDefaults`、`CFPreferences`。
- File Timestamp：`stat`、`lstat`、`fstat`、`getattrlist`、文件属性时间戳。
- Disk Space：`statfs`、`fstatfs`、文件系统容量相关 API。
- System Boot Time：`systemUptime`、部分启动时间相关 API。
- Active Keyboards：输入模式相关 API。

不要为通过审核而填写不真实 reason。若某个调用只是历史遗留、埋点或 fingerprinting 旁路，优先删除或改设计。

## ATT / IDFA

只要访问 `ASIdentifierManager.advertisingIdentifier` 或进行跨 App/网站跟踪，就要按 ATT 设计完整路径：

- `Info.plist` 写清楚 `NSUserTrackingUsageDescription`。
- 通过 `ATTrackingManager requestTrackingAuthorizationWithCompletionHandler:` 请求授权。
- 未授权、受限、未决定时都必须有非 IDFA 降级路径。
- 不要在用户还不知道价值时冷启动弹 ATT；结合业务时机，但不能用功能硬阻塞逼授权。
- 隐私清单中的 tracking 声明、SDK 行为、广告/归因 SDK 配置要一致。

授权回调后更新 UI 时切回主线程。不要在 ATT 之前缓存、上传或拼接可用于跟踪的替代标识。

## 相册 Limited 与精确定位

相册：

- 使用 `authorizationStatusForAccessLevel:` 和 `requestAuthorizationForAccessLevel:handler:`。
- 处理 `PHAuthorizationStatusLimited`，提供 `presentLimitedLibraryPickerFromViewController:` 或自定义“继续选择”入口。
- 选择器优先用 `PHPickerViewController`，避免不必要的全库权限。
- 保存类功能优先评估 add-only，不要默认 read-write。

定位：

- 同时处理授权状态和 `accuracyAuthorization`。
- 用户关闭精确定位时，业务要能用 reduced accuracy 降级，例如城市级、附近区域或手动选择。
- 只在确有必要的瞬间调用 `requestTemporaryFullAccuracyAuthorizationWithPurposeKey:`。
- `Info.plist` 的 temporary usage purpose key 要和弹窗场景一致。
- 不要把 `desiredAccuracy = kCLLocationAccuracyBest` 当成一定能得到精确坐标。

## 安全区、Dark Mode、Dynamic Type 与多窗口

安全区：

- 用 `safeAreaLayoutGuide`、`additionalSafeAreaInsets`、`adjustedContentInset`，不要硬编码状态栏、导航栏、TabBar 或刘海高度。
- 旧的 `topLayoutGuide`、`bottomLayoutGuide`、`automaticallyAdjustsScrollViewInsets` 要逐步替换。
- 横竖屏、来电/热点状态栏、灵动岛、底部 Home indicator 和弹窗容器都要验证。

Dark Mode：

- 颜色使用 semantic color 或 asset catalog 的 light/dark variant。
- 图片、阴影、分割线、web 容器背景、启动图和第三方页面都要复核。
- 不要全局强制 Light，除非这是明确产品策略；即使强制，也要确认系统弹窗、WebView 和 SDK 页面表现。

Dynamic Type：

- 文本使用 `preferredFontForTextStyle:`、`UIFontMetrics` 和 `adjustsFontForContentSizeCategory`。
- 约束要允许内容变高、换行和按钮尺寸变化。
- 列表高度缓存 key 要包含字体环境；字体变化后刷新缓存。

iPad 多窗口：

- 不要依赖 `keyWindow` 或 `AppDelegate.window` 找当前窗口。
- 从当前 `view.window.windowScene`、presenting view controller 或 scene delegate 取得上下文。
- 支持多个 scene 同时登录态、路由、弹窗、web 页面和文档状态互不串扰。
- iPad action sheet、分享面板、图片选择、文档选择都要配置 popover 锚点。

## 验证清单

- 源码、xib/storyboard、Pod、静态库和最终包都没有 `UIWebView`。
- WKWebView 每页独立持有；共享的是 factory、process pool、data store/cookie coordinator 和白名单策略。
- JS bridge 有 host/scheme/message/payload 白名单，handler 生命周期可释放。
- AddressBook、ALAssetsLibrary、UIAlertView、UIActionSheet 全部有替代路径和手工回归。
- 每个 target 都有正确的 `PrivacyInfo.xcprivacy`，Required Reason API reason 与代码一致。
- IDFA 只在 ATT 授权后使用，未授权路径可用。
- 相册 Limited、add-only、无权限、取消选择、继续选择都可用。
- 定位 reduced accuracy 和临时精确定位 purpose key 都经过真机验证。
- 刘海屏、安全区、深色模式、超大字体、iPad 分屏/多窗口、popover 都有覆盖。
- App Store Connect 上传后的 privacy/SDK/required reason 提示已清零或有明确解释。

## 官方资料

- Apple: [Privacy manifest files](https://developer.apple.com/documentation/bundleresources/privacy-manifest-files)
- Apple: [Describing use of required reason API](https://developer.apple.com/documentation/bundleresources/describing-use-of-required-reason-api)
- Apple: [App Tracking Transparency](https://developer.apple.com/documentation/apptrackingtransparency)
- Apple: [WKWebView](https://developer.apple.com/documentation/webkit/wkwebview)
- Apple: [Contacts](https://developer.apple.com/documentation/contacts)
- Apple: [PhotoKit](https://developer.apple.com/documentation/photokit)
- Apple: [Delivering an enhanced privacy experience in your Photos app](https://developer.apple.com/documentation/photokit/delivering-an-enhanced-privacy-experience-in-your-photos-app)
- Apple: [Requesting authorization to use location services](https://developer.apple.com/documentation/corelocation/requesting-authorization-to-use-location-services)
- Apple: [Supporting dark mode in your interface](https://developer.apple.com/documentation/uikit/supporting-dark-mode-in-your-interface)
- Apple: [Scaling fonts automatically](https://developer.apple.com/documentation/uikit/scaling-fonts-automatically)
- Apple: [Scenes](https://developer.apple.com/documentation/uikit/scenes)
