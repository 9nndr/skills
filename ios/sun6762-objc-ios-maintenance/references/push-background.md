# 推送与后台任务

当任务涉及 APNs、推送证书迁移 p8 token、notification service extension、静默推送、`beginBackgroundTaskWithExpirationHandler:` 泄漏、后台下载上传或 `BGTaskScheduler` / BackgroundTasks 适配时读取本文件。推送和后台任务要重点校准环境、生命周期和系统限制。

## 快速目录

- 处理原则
- APNs 证书迁移到 p8
- 推送接收与扩展
- 静默推送边界
- beginBackgroundTask 治理
- BackgroundTasks 适配
- 后台 URLSession
- 验证清单

## 处理原则

1. 先区分推送发送端、APNs 配置、App 接收、扩展处理和后台执行，不要只改客户端。
2. 所有 token、topic、environment 和 bundle id 都要可追踪。
3. 后台执行要按系统授予时间设计，可被拒绝、延迟、截断或因 force-quit 不执行。
4. 每个 begin/end、schedule/complete 都要成对；泄漏会带来 watchdog 或后台耗电问题。
5. 用真机验证。模拟器和本地日志不能覆盖 APNs 与后台调度的全部行为。

## APNs 证书迁移到 p8

p8 token auth 通常比证书更适合长期维护：

- 一个 Auth Key 可服务同一 team 下多个 app topic。
- 不需要每年更新证书，但仍要保护私钥和 key id。
- 服务端用 team id、key id、p8 private key 生成 JWT，再调用 APNs HTTP/2 API。

迁移盘点：

- Apple Developer Team ID。
- APNs Auth Key ID。
- `.p8` 私钥保存位置和访问权限。
- App bundle id 对应的 APNs topic。
- sandbox 和 production endpoint。
- 主 App、extension、watch、voip、complication 等不同 topic。

客户端注意：

- 客户端不保存 p8 私钥。p8 只存在服务端或密钥管理系统。
- device token 按 environment、user、bundle id、安装版本和登录态上报。
- token 变化时重新上报；退出登录时解除 token 和账号绑定。
- sandbox token 不能发 production，production token 不能发 sandbox。

服务端验证：

- APNs 返回 `BadDeviceToken`、`DeviceTokenNotForTopic`、`Unregistered`、`BadCertificateEnvironment` 等错误要记录并处理。
- 对 `Unregistered` 清理失效 token；不要无限重试。
- 推送 payload 控制大小，敏感内容不要直接放 payload。

## 推送接收与扩展

客户端接收路径：

- `application:didRegisterForRemoteNotificationsWithDeviceToken:`
- `application:didFailToRegisterForRemoteNotificationsWithError:`
- `userNotificationCenter:willPresentNotification:withCompletionHandler:`
- `userNotificationCenter:didReceiveNotificationResponse:withCompletionHandler:`
- `application:didReceiveRemoteNotification:fetchCompletionHandler:`

规则：

- completion handler 必须调用一次。
- UI 更新切回主线程。
- notification 路由要校验 payload 类型、长度、业务权限和登录态。
- 不要把推送 payload 当可信命令；敏感操作回服务端拉取详情。
- 通知点击和冷启动路由要避免重复处理同一 notification id。

Notification Service Extension：

- 只用于下载附件、解密或改写展示内容，时间和内存都受限。
- `serviceExtensionTimeWillExpire` 必须返回当前 best attempt content。
- 共享数据通过 app group，注意文件保护和并发写入。
- extension target 的 entitlements、bundle id、provisioning 和 APNs topic 要单独验证。

## 静默推送边界

静默推送需要 `content-available: 1` 和合适 background mode，但不保证必达或立即执行。

适合：

- 轻量刷新、同步标记、触发后台下载、更新 badge 前置状态。

不适合：

- 可靠消息投递。
- 长时间计算。
- 用户退出登录后的敏感同步。
- force-quit 后仍要求执行的业务。

处理建议：

- 任务短小，尽快调用 fetch completion。
- 幂等设计，允许重复、丢失、延迟。
- 失败后交给下次启动、前台刷新或 BGTask 兜底。
- 记录收到时间、payload id、处理结果和耗时。

## beginBackgroundTask 治理

`beginBackgroundTaskWithExpirationHandler:` 常见泄漏是 token 未保存、重复 begin、异常路径没 end、expiration handler 中做重活。

正确模型：

- 每个 begin 返回的 identifier 必须保存。
- 每个 identifier 必须 exactly once 调用 `endBackgroundTask:`。
- 任务正常完成、失败、取消和 expiration 都要走同一 cleanup。
- expiration handler 只做取消和收尾，不做网络重试、数据库大事务或同步等待。
- 调用 end 后把 identifier 置为 `UIBackgroundTaskInvalid`。

示例形状：

```objc
__block UIBackgroundTaskIdentifier taskID = UIBackgroundTaskInvalid;
taskID = [[UIApplication sharedApplication] beginBackgroundTaskWithName:@"UploadFlush"
                                                       expirationHandler:^{
    [uploader cancel];
    if (taskID != UIBackgroundTaskInvalid) {
        [[UIApplication sharedApplication] endBackgroundTask:taskID];
        taskID = UIBackgroundTaskInvalid;
    }
}];

[uploader flushWithCompletion:^{
    if (taskID != UIBackgroundTaskInvalid) {
        [[UIApplication sharedApplication] endBackgroundTask:taskID];
        taskID = UIBackgroundTaskInvalid;
    }
}];
```

审查点：

- 是否把 background task 当成无限后台运行许可。
- 是否在主线程或 expiration handler 中同步等待。
- 是否多个任务共享同一个 identifier 导致漏 end 或重复 end。
- 是否在 app 进入后台后启动不可完成的大任务。

## BackgroundTasks 适配

适用于 iOS 13+ 的后台刷新和处理：

- `BGAppRefreshTaskRequest`：短刷新。
- `BGProcessingTaskRequest`：较长处理，可要求网络或外接电源。

配置：

- 开启 Background Modes capability。
- `Info.plist` 配置 `BGTaskSchedulerPermittedIdentifiers`。
- 启动早期注册 `BGTaskScheduler` handler。
- 每次执行后重新 schedule 下一次。

执行规则：

- `setTaskCompletedWithSuccess:` 必须调用一次。
- 设置 `expirationHandler`，取消 operation、network task 或数据库工作。
- 使用 `NSOperationQueue` 或明确 cancel token 表达可取消任务。
- 任务可能被延迟、合并、拒绝或根本不调度；业务要有前台补偿。

测试命令可用于开发机调试：

```lldb
e -l objc -- (void)[[BGTaskScheduler sharedScheduler] _simulateLaunchForTaskWithIdentifier:@"com.example.refresh"]
e -l objc -- (void)[[BGTaskScheduler sharedScheduler] _simulateExpirationForTaskWithIdentifier:@"com.example.refresh"]
```

不要把私有调试命令写入生产代码或自动化发布流程。

## 后台 URLSession

大文件上传/下载优先使用 background `NSURLSessionConfiguration`：

- 使用唯一 identifier。
- delegate 持久存活，App 重启后能重新绑定 session。
- upload task 使用 file URL，而不是内存 data。
- `application:handleEventsForBackgroundURLSession:completionHandler:` 保存 completion，并在 session events 完成后调用。
- 处理用户取消、网络切换、磁盘空间不足、登录态过期和服务端幂等。

## 验证清单

- APNs p8 是否只在服务端，team id、key id、topic、environment 是否清晰？
- sandbox / production token 是否分开存储和发送？
- token 上报、变化、退出登录解绑和失效清理是否完整？
- 所有推送回调 completion handler 是否 exactly once？
- 推送 payload 是否经过类型、权限、登录态和幂等校验？
- Notification Service Extension 是否处理超时、内存、app group 和 best attempt content？
- 静默推送是否允许丢失、延迟和重复，并有前台或 BGTask 补偿？
- 每个 `beginBackgroundTask` identifier 是否保存并 exactly once end？
- expiration handler 是否只做取消和轻量 cleanup？
- BackgroundTasks 是否配置 permitted identifiers、capability、注册、调度、取消和 complete？
- 后台 URLSession 是否用 file upload、持久 delegate 和系统 completion handler？
- 是否用真机覆盖前台、后台、锁屏、低电量、弱网、force-quit、重启和账号切换？
