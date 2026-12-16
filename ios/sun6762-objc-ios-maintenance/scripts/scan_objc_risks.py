#!/usr/bin/env python3
"""扫描 Objective-C iOS 项目中的高风险写法。

输出结果只是 review 线索，不代表确定缺陷。命中后应结合调用上下文人工判断。
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import re
import sys
from typing import Iterable


SCANNABLE_EXTENSIONS = {
    ".h",
    ".m",
    ".mm",
    ".plist",
    ".pbxproj",
    ".entitlements",
    ".storyboard",
    ".xib",
    ".xcprivacy",
    ".xcconfig",
    ".xcscheme",
    ".podspec",
    ".modulemap",
    ".pch",
    ".json",
    ".yaml",
    ".yml",
    ".sh",
    ".rb",
}
SCANNABLE_FILE_NAMES = {
    "Podfile",
    "Podfile.lock",
    "Package.swift",
    "Package.resolved",
    "Gemfile",
    ".oclint",
}
DEFAULT_EXCLUDED_DIRS = {
    ".git",
    "Pods",
    "Carthage",
    "DerivedData",
    "build",
    ".build",
    "node_modules",
}

LEVEL_ORDER = {"info": 0, "warning": 1, "error": 2}


@dataclass(frozen=True)
class Rule:
    category: str
    level: str
    pattern: re.Pattern[str]
    message: str
    window: int = 1
    file_pattern: re.Pattern[str] | None = None
    exclude_pattern: re.Pattern[str] | None = None


RULES = [
    Rule("build", "error", re.compile(r"^(?:<<<<<<<|=======|>>>>>>>)"), "项目或配置文件仍有合并冲突标记，会导致 Xcode/CocoaPods/SPM 配置解析失败。"),
    Rule("build", "warning", re.compile(r"@implementation\s+[A-Za-z_]\w*\s*\([^)]+\)"), "这是 Objective-C category。若它位于静态库、Pod 或闭源 .a 中，确认最终 App target 的 OTHER_LDFLAGS 包含 -ObjC；个别纯 category 静态库可能需要精确 -force_load。", window=2),
    Rule("build", "warning", re.compile(r"OTHER_LDFLAGS\s*=\s*(?!.*\$\((?:inherited|INHERITED)\))"), "OTHER_LDFLAGS 缺少 $(inherited) 时容易覆盖 CocoaPods/xcconfig 注入的 -ObjC、framework 或 library 标记。"),
    Rule("build", "info", re.compile(r"OTHER_LDFLAGS\s*=.*-ObjC"), "发现 -ObjC；确认只在需要加载 Objective-C category 的 App/Extension 最终链接 target 上设置，并避免多处漂移。"),
    Rule("build", "warning", re.compile(r"OTHER_LDFLAGS\s*=.*-all_load"), "-all_load 会加载所有静态库对象文件，容易引入重复符号和体积膨胀；优先使用 -ObjC 或对特定库 -force_load。"),
    Rule("build", "info", re.compile(r"OTHER_LDFLAGS\s*=.*-force_load"), "-force_load 应精确绑定到确实需要完整加载的静态库路径，并记录原因，避免变成全局兜底。"),
    Rule("build", "warning", re.compile(r"\bvendored_libraries\b.*\.a\b"), "Podspec 仍暴露闭源 .a。迁移到 xcframework 前需确认 slice、bitcode/BCSymbolMaps、dSYM、modulemap、资源和 license。", window=3),
    Rule("build", "info", re.compile(r"\bvendored_frameworks\b.*\.xcframework\b"), "发现 xcframework；确认每个 slice、Headers/Modules、dSYM/BCSymbolMaps 和资源 bundle 都随发布产物归档。", window=3),
    Rule("build", "info", re.compile(r"^\s*use_frameworks!"), "CocoaPods use_frameworks! 会影响静态/动态链接、Swift module、资源 bundle 和启动成本；与 SPM 混用时要统一 linkage 策略。"),
    Rule("build", "info", re.compile(r"\buse_modular_headers!|:modular_headers\s*=>\s*true"), "modular headers 会改变头文件可见性和 include 方式；迁移时检查 umbrella header、modulemap 和私有头泄漏。"),
    Rule("build", "info", re.compile(r"^\s*COCOAPODS:\s*[0-9]+(?:\.[0-9]+)*"), "Podfile.lock 锁定 CocoaPods 版本；团队应统一安装方式，并评估老版本与 Xcode、SPM、静态链接策略的兼容性。"),
    Rule("build", "info", re.compile(r"\.package\s*\("), "发现 Swift Package 依赖；与 CocoaPods/手动二进制混用时确认重复符号、资源 bundle、最低系统版本和构建缓存策略。", window=2),
    Rule("build", "warning", re.compile(r"(?:HEADER_SEARCH_PATHS|FRAMEWORK_SEARCH_PATHS|LIBRARY_SEARCH_PATHS)\s*=\s*(?!.*\$\((?:inherited|INHERITED)\))"), "搜索路径配置缺少 $(inherited) 容易覆盖 Pods、SPM 或上层 xcconfig 的路径。"),
    Rule("build", "warning", re.compile(r"HEADER_SEARCH_PATHS\s*=.*(?:/\*\*|\brecursive\b)"), "递归 Header Search Paths 会扩大头文件依赖图，增加误 include、模块冲突和编译时间。"),
    Rule("build", "warning", re.compile(r"ALWAYS_SEARCH_USER_PATHS\s*=\s*YES"), "ALWAYS_SEARCH_USER_PATHS=YES 是旧工程常见遗留项，可能让头文件解析顺序不可控。"),
    Rule("build", "info", re.compile(r"GCC_PREFIX_HEADER\s*="), "发现 PCH 配置；PCH 只应放稳定系统/基础头，不要放业务头、重型 SDK 或频繁变化的 header。"),
    Rule("build", "warning", re.compile(r"#\s*import\s+[\"<].+[\">]"), "PCH 中的 import 会放大编译依赖；确认只包含稳定、低变化频率的公共头。", file_pattern=re.compile(r"\.pch$")),
    Rule("build", "info", re.compile(r"CLANG_ENABLE_MODULES\s*=\s*NO"), "关闭 Clang modules 会影响模块化和 Swift/ObjC 混编体验；迁移 umbrella header/modulemap 时需重新评估。"),
    Rule("build", "info", re.compile(r"DEFINES_MODULE\s*=\s*YES"), "发现可导入 module；确认 public/umbrella header 只暴露稳定 API，不泄漏私有头。"),
    Rule("build", "info", re.compile(r"(?:PRODUCT_BUNDLE_IDENTIFIER|DEVELOPMENT_TEAM|PROVISIONING_PROFILE_SPECIFIER|CODE_SIGN_STYLE)\s*="), "签名或 bundle 配置可能在多 target/configuration 间漂移；合并冲突后要用 xcodebuild -showBuildSettings 对比。"),
    Rule("compliance", "error", re.compile(r"\bUIWebView\b"), "发现 UIWebView。提交前应彻底迁移到 WKWebView，并确认源码、storyboard/xib、静态库和第三方 SDK 中不再包含 UIWebView 符号。"),
    Rule("compliance", "warning", re.compile(r"\b(?:AddressBook|AddressBookUI|ABAddressBook(?:Ref)?|ABRecord(?:Ref)?|ABPeoplePicker|ABPersonViewController)\b"), "发现 AddressBook 相关旧 API。新维护代码应迁移到 Contacts / ContactsUI，并重新设计授权、keysToFetch 和联系人标识映射。"),
    Rule("compliance", "warning", re.compile(r"\b(?:AssetsLibrary|ALAssetsLibrary|ALAsset|ALAssetRepresentation)\b"), "发现 AssetsLibrary/ALAssetsLibrary 旧 API。应迁移到 Photos/PhotoKit 或 PHPicker，并适配 Limited Photos Library 和 addOnly/readWrite 授权。"),
    Rule("compliance", "warning", re.compile(r"\b(?:UIAlertView|UIActionSheet)\b"), "发现 UIAlertView/UIActionSheet。应迁移到 UIAlertController；iPad 上 action sheet 需要配置 popoverPresentationController。"),
    Rule("compliance", "warning", re.compile(r"\bopenURL\s*:"), "旧 openURL: 调用应迁移到 openURL:options:completionHandler:，并确认 LSApplicationQueriesSchemes 白名单和失败降级。"),
    Rule("compliance", "warning", re.compile(r"\baddScriptMessageHandler\s*:"), "WKWebView JS bridge 需要消息名和来源白名单、payload 类型/大小校验、弱代理或 teardown 时 remove handler，避免任意页面调用 native 能力。"),
    Rule("compliance", "info", re.compile(r"\b(?:evaluateJavaScript|WKScriptMessage|WKUserContentController)\b"), "复核 WKWebView JS 交互边界：只允许可信 host/scheme，避免拼接未转义脚本，并为 native handler 做最小能力暴露。"),
    Rule("compliance", "info", re.compile(r"\b(?:WKWebsiteDataStore|WKHTTPCookieStore|httpCookieStore|NSHTTPCookieStorage|WKProcessPool)\b"), "复核 WKWebView cookie/session 方案：通常共享 WKProcessPool 与 WKWebsiteDataStore，由独立协调器同步 cookie，不建议把 WKWebView 本身做全局单例。"),
    Rule("compliance", "warning", re.compile(r"\b(?:ASIdentifierManager|advertisingIdentifier)\b"), "发现 IDFA 访问。必须接入 App Tracking Transparency，声明 NSUserTrackingUsageDescription，并在未授权时提供非追踪降级路径。"),
    Rule("compliance", "info", re.compile(r"\bATTrackingManager\b"), "复核 ATT 请求时机、授权前降级体验、回调线程和 Privacy Manifest 中 tracking 声明是否一致。"),
    Rule("compliance", "info", re.compile(r"\b(?:NSUserDefaults|CFPreferences)\b"), "NSUserDefaults/CFPreferences 属于 Required Reason API 关注范围；PrivacyInfo.xcprivacy 中应按实际用途填写 NSPrivacyAccessedAPICategoryUserDefaults 和批准原因。"),
    Rule("compliance", "info", re.compile(r"(?:\b(?:stat|lstat|fstat|getattrlist)\s*\(|\battributesOfItemAtPath\s*:|\b(?:NSURLContentModificationDateKey|NSURLCreationDateKey)\b)"), "文件时间戳访问属于 Required Reason API 关注范围；PrivacyInfo.xcprivacy 中应填写对应 accessed API category 与批准原因。"),
    Rule("compliance", "info", re.compile(r"\b(?:statfs|fstatfs|NSFileSystemFreeSize|volumeAvailableCapacity(?:ForImportantUsage|ForOpportunisticUsage)?Key)\b"), "磁盘空间访问属于 Required Reason API 关注范围；PrivacyInfo.xcprivacy 中应填写对应 accessed API category 与批准原因。"),
    Rule("compliance", "info", re.compile(r"\b(?:systemUptime|mach_absolute_time)\b"), "系统启动时间相关 API 属于 Required Reason API 关注范围；PrivacyInfo.xcprivacy 中应填写对应 accessed API category 与批准原因。"),
    Rule("compliance", "info", re.compile(r"\bactiveInputModes\b"), "键盘输入模式访问属于 Required Reason API 关注范围；PrivacyInfo.xcprivacy 中应填写对应 accessed API category 与批准原因。"),
    Rule("compliance", "info", re.compile(r"\bNSPrivacyAccessedAPITypes\b"), "发现 Privacy Manifest 的 Required Reason API 声明；确认每个 API category 都使用 Apple 批准原因，并与代码和第三方 SDK 行为一致。", window=6, file_pattern=re.compile(r"\.xcprivacy$")),
    Rule("compliance", "info", re.compile(r"\bNSPrivacyTracking\b"), "发现 Privacy Manifest tracking 声明；确认 ATT、IDFA/跨 App 跟踪行为、tracking domains 与声明一致。", window=6, file_pattern=re.compile(r"\.xcprivacy$")),
    Rule("compliance", "warning", re.compile(r"\bPHPhotoLibrary\s+(?:authorizationStatus|requestAuthorization)\s*:"), "旧相册授权检查容易忽略 Limited/addOnly/readWrite。迁移时使用 authorizationStatusForAccessLevel:/requestAuthorizationForAccessLevel: 并提供 Limited 管理入口。"),
    Rule("compliance", "info", re.compile(r"\b(?:PHAuthorizationStatusLimited|PHPickerViewController|presentLimitedLibraryPickerFromViewController)\b"), "发现 Limited Photos Library/PHPicker 相关代码；确认用户选择、追加选择、取消和无权限路径都有降级 UI。"),
    Rule("compliance", "info", re.compile(r"\bCLLocationManager\b"), "复核定位权限：WhenInUse/Always 授权、accuracyAuthorization、Reduced Accuracy、临时精确定位 purpose key 和关闭精确定位后的降级。"),
    Rule("compliance", "info", re.compile(r"\b(?:accuracyAuthorization|requestTemporaryFullAccuracyAuthorizationWithPurposeKey|NSLocationTemporaryUsageDescriptionDictionary)\b"), "发现精确定位适配代码；确认 Info.plist purpose key、触发时机和 reduced accuracy 降级路径。"),
    Rule("compliance", "warning", re.compile(r"\b(?:topLayoutGuide|bottomLayoutGuide|automaticallyAdjustsScrollViewInsets|statusBarFrame)\b"), "发现旧安全区/状态栏适配写法。应迁移到 safeAreaLayoutGuide、adjustedContentInset 和基于 view/windowScene 的状态。"),
    Rule("compliance", "warning", re.compile(r"\b(?:keyWindow|delegate\.window)\b"), "keyWindow 或 AppDelegate window 在 iPad 多窗口/Scene 下可能取错窗口；应从当前 view.window.windowScene 或 connectedScenes 取上下文。"),
    Rule("compliance", "info", re.compile(r"\bUIUserInterfaceStyle\b"), "发现强制界面样式配置；确认这是产品决策，并复核 Dark Mode 下颜色、图片和第三方页面。"),
    Rule("compliance", "info", re.compile(r"\b(?:systemFontOfSize|boldSystemFontOfSize|fontWithName:size:)\b"), "固定字号需要复核 Dynamic Type；优先使用 preferredFontForTextStyle、UIFontMetrics 和 adjustsFontForContentSizeCategory。"),
    Rule("security", "error", re.compile(r"\bNSAllowsArbitraryLoads\b.*(?:true|TRUE|YES|1)|(?:true|TRUE|YES|1).*\bNSAllowsArbitraryLoads\b", re.DOTALL), "ATS 全局放开会允许非 HTTPS 流量；Release 包应收敛为最小域名例外并记录 owner、原因和过期时间。", window=4),
    Rule("security", "warning", re.compile(r"\bNSExceptionAllowsInsecureHTTPLoads\b.*(?:true|TRUE|YES|1)|(?:true|TRUE|YES|1).*\bNSExceptionAllowsInsecureHTTPLoads\b", re.DOTALL), "ATS 域名例外允许明文加载；确认只作用于明确 host，且不承载登录态、token、支付或个人数据。", window=4),
    Rule("security", "warning", re.compile(r"(?:@?\"|')http://[^\"']*|http:\\/\\/"), "发现明文 http:// URL；需确认没有敏感明文传输、脚本注入或 open redirect，生产路径优先迁移 HTTPS。", window=2),
    Rule("security", "warning", re.compile(r"\bsetAllowsAnyHTTPSCertificate\s*:"), "发现允许任意 HTTPS 证书的旧调试接口；生产代码不应无条件关闭证书校验。", window=3),
    Rule("security", "warning", re.compile(r"\bcredentialForTrust\s*:"), "发现 Server Trust credential；确认仍执行系统信任链、主机名校验和 pinning 白名单，不要无条件信任任意证书。", window=4),
    Rule("security", "info", re.compile(r"\bNSURLAuthenticationMethodServerTrust\b"), "发现 Server Trust challenge 处理；复核 completionHandler exactly once、证书链校验、主机名校验、pinning 主备和轮换策略。", window=5),
    Rule("security", "warning", re.compile(r"\baddScriptMessageHandler\s*:"), "WKWebView JS bridge 是 native 能力入口；需要 host/scheme/message/payload 白名单、弱代理或 teardown remove handler。", window=3),
    Rule("security", "warning", re.compile(r"\bevaluateJavaScript\s*:\s*(?:\[NSString\s+stringWithFormat:|[^;\n]*stringByAppendingString:)"), "evaluateJavaScript 拼接外部字符串可能造成脚本注入；传入 JS 前需要结构化编码和来源校验。", window=4),
    Rule("security", "error", re.compile(r"BEGIN (?:RSA |EC |OPENSSH |)PRIVATE KEY|BEGIN CERTIFICATE"), "发现疑似私钥或证书内容；客户端包和仓库不应包含可提升权限的 secret，真实泄漏需轮换。", window=2),
    Rule("security", "warning", re.compile(r"\b(?:api[_-]?key|apikey|client[_-]?secret|secret|access[_-]?token|auth[_-]?token|password)\b\s*[:=]\s*@?[\"'][A-Za-z0-9_./+=:-]{16,}[\"']", re.IGNORECASE), "发现疑似硬编码密钥、token 或密码；确认是否真实可用，真实 secret 应撤销轮换并移出客户端。", window=3),
    Rule("security", "info", re.compile(r"\b(?:Authorization|Bearer|Basic)\b"), "发现认证头或授权字符串；确认不会写入日志、crash、analytics 或明文缓存。", window=3),
    Rule("security", "info", re.compile(r"\b(?:Cydia|MobileSubstrate|Substrate|jailbreak|jailbroken|/Applications/Cydia\.app|/bin/bash|/usr/sbin/sshd|cydia://)\b", re.IGNORECASE), "发现越狱检测线索；越狱检测只能作为风险信号，关键安全决策仍应由服务端校验。", window=3),
    Rule("background", "info", re.compile(r"\bdidRegisterForRemoteNotificationsWithDeviceToken\s*:"), "发现 APNs device token 注册；确认 token 按环境、topic、用户和登录态上报，并在退出登录时解绑。", window=3),
    Rule("background", "warning", re.compile(r"\bdidReceiveRemoteNotification\s*:.*fetchCompletionHandler\s*:", re.DOTALL), "远程通知后台 fetch completion 必须 exactly once；静默推送要幂等，允许延迟、丢失和重复。", window=5),
    Rule("background", "info", re.compile(r"\b(?:willPresentNotification|didReceiveNotificationResponse)\s*:.*completionHandler\s*:", re.DOTALL), "发现通知展示/点击回调；确认 completionHandler exactly once，payload 路由校验登录态、权限和幂等。", window=5),
    Rule("background", "info", re.compile(r"\bcontent-available\b"), "发现静默推送 payload；静默推送不保证必达或立即执行，业务需要前台刷新或 BGTask 补偿。", window=3),
    Rule("background", "warning", re.compile(r"\bbeginBackgroundTask(?:WithName|WithExpirationHandler)?\s*:"), "beginBackgroundTask 返回的 identifier 必须保存，并在成功、失败、取消和 expiration 路径 exactly once end。", window=4),
    Rule("background", "info", re.compile(r"\bendBackgroundTask\s*:"), "发现 endBackgroundTask；确认不会重复 end、漏 end，并在 end 后置为 UIBackgroundTaskInvalid。", window=3),
    Rule("background", "warning", re.compile(r"(?:beginBackgroundTaskWithExpirationHandler|expirationHandler)\s*:\s*\^.*(?:dispatch_semaphore_wait|sleep\s*\(|dataWithContentsOf|sendSynchronousRequest)", re.DOTALL), "后台任务 expiration handler 中不应做重活、同步 IO 或长等待；只做取消和轻量 cleanup。", window=8),
    Rule("background", "info", re.compile(r"\bBGTaskScheduler\b|\bBG(?:AppRefresh|Processing)TaskRequest\b"), "发现 BackgroundTasks；确认 capability、BGTaskSchedulerPermittedIdentifiers、注册、调度、expiration 和 setTaskCompletedWithSuccess。", window=4),
    Rule("background", "info", re.compile(r"\bBGTaskSchedulerPermittedIdentifiers\b"), "发现 BackgroundTasks permitted identifiers；确认每个 identifier 与注册和调度代码一致。", window=5, file_pattern=re.compile(r"\.plist$")),
    Rule("background", "warning", re.compile(r"\bsetTaskCompletedWithSuccess\s*:"), "BGTask 必须在所有成功、失败、取消和 expiration 路径调用 setTaskCompletedWithSuccess: exactly once。", window=4),
    Rule("background", "info", re.compile(r"\bhandleEventsForBackgroundURLSession\s*:.*completionHandler\s*:", re.DOTALL), "后台 URLSession events completion handler 需要保存，并在 URLSession delegate 事件处理完后调用。", window=5),
    Rule("background", "info", re.compile(r"\bbackgroundSessionConfigurationWithIdentifier\s*:"), "后台 URLSession 适合文件上传/下载；确认唯一 identifier、持久 delegate、file upload 和 force-quit 边界。", window=3),
    Rule("background", "warning", re.compile(r"\bp8\b|AuthKey_[A-Z0-9]+\.p8|BEGIN PRIVATE KEY"), "发现 APNs p8 或私钥线索；p8 私钥只能在服务端/密钥管理系统，不应进入客户端仓库或包内。", window=3),
    Rule("toolchain", "warning", re.compile(r"\b(?:CLANG_WARN|GCC_WARN|WARNING_CFLAGS|GCC_TREAT_WARNINGS_AS_ERRORS)\b\s*=\s*(?:NO|0)|\bWARNING_CFLAGS\b.*(?:^|\s)-w(?:\s|$)"), "发现编译 warning 被关闭或整体压制；老项目应建立 baseline 和分级治理，不应静默吞掉新增高风险 warning。", window=3),
    Rule("toolchain", "warning", re.compile(r"#\s*pragma\s+clang\s+diagnostic\s+ignored"), "发现 clang diagnostic suppression；确认作用范围足够小、原因明确，且没有掩盖 P0/P1 风险。", window=3),
    Rule("toolchain", "info", re.compile(r"\bxcodebuild\s+analyze\b|\bRUN_CLANG_STATIC_ANALYZER\b|\bCLANG_ANALYZER\b"), "发现 clang static analyzer 线索；确认覆盖主 App、extension/framework target，并保存 baseline 或 xcresult。", window=4),
    Rule("toolchain", "info", re.compile(r"\binfer\s+(?:run|capture|analyze)\b|\bINFER\b"), "发现 Infer 线索；确认排除第三方/生成代码噪声，先以 nightly 或 baseline 模式落地。", window=4),
    Rule("toolchain", "info", re.compile(r"\boclint\b|\bOCLint\b"), "发现 OCLint 线索；建议先用于复杂度排行和重构候选，不要让风格噪声直接阻断主干。", window=4),
    Rule("toolchain", "info", re.compile(r"\bbaseline\b.*\bwarning\b|\bwarning\b.*\bbaseline\b", re.IGNORECASE), "发现 warning baseline 线索；确认 CI 只阻断新增或 P0/P1 高风险问题，且 baseline 不增长。", window=4),
    Rule("threading", "error", re.compile(r"dispatch_sync\s*\(\s*dispatch_get_main_queue\s*\("), "主线程调用时会死锁，UI 更新通常改为 dispatch_async 或重新设计同步依赖。"),
    Rule("threading", "warning", re.compile(r"dispatch_sync\s*\(\s*(?:self\.|_)?[A-Za-z_]\w*Queue\b"), "同步派发到自有队列时确认不会从同一串行队列重入；必要时用 dispatch_queue_set_specific/dispatch_get_specific 识别队列或改成异步 API。", window=6, exclude_pattern=re.compile(r"\bdispatch_get_specific\s*\(")),
    Rule("threading", "warning", re.compile(r"dispatch_sync\s*\(\s*dispatch_get_global_queue\s*\(\s*QOS_CLASS_(?:BACKGROUND|UTILITY)\b"), "高优先级路径同步等待 background/utility 队列容易造成 QoS 优先级反转；优先改为异步回调、预热或统一依赖链 QoS。", window=3),
    Rule("threading", "warning", re.compile(r"\bdispatch_semaphore_wait\s*\("), "semaphore wait 会阻塞当前线程；确认不在主线程或高 QoS 路径等待低 QoS 工作，避免优先级反转和线程膨胀。", window=3),
    Rule("threading", "warning", re.compile(r"\bOSSpinLock(?:Lock|Unlock|Try)?\b"), "OSSpinLock 已废弃且可能造成优先级反转；短临界区优先迁移到 os_unfair_lock，或使用 NSLock/串行队列表达更高层状态保护。"),
    Rule("threading", "info", re.compile(r"\bdispatch_async\s*\(\s*dispatch_get_global_queue\s*\("), "发现 global queue 派发；确认任务短小、非无界批量阻塞，复杂 CPU/IO 工作优先用有限并发队列或 NSOperationQueue。", window=3),
    Rule("threading", "warning", re.compile(r"for\s*\([^)]*\).*dispatch_async\s*\(\s*dispatch_get_global_queue\s*\(", re.DOTALL), "循环内无界提交 global queue 任务容易触发 GCD 线程膨胀；批量工作优先用 NSOperationQueue.maxConcurrentOperationCount、有限 worker 队列或分批处理。", window=6),
    Rule("threading", "warning", re.compile(r"dispatch_async\s*\(\s*dispatch_get_global_queue\s*\(.*(?:dataWithContentsOf(?:URL|File)\s*:|stringWithContentsOfURL\s*:|dispatch_semaphore_wait\s*\()", re.DOTALL), "global queue block 内存在同步 IO 或 semaphore wait，容易阻塞 libdispatch worker 并诱发线程膨胀；优先改为异步 API、有限并发或背压。", window=8),
    Rule("threading", "warning", re.compile(r"\bdispatch_apply\s*\("), "dispatch_apply 会同步等待所有迭代完成；不要在主线程或每次迭代会阻塞的任务中使用，必要时改为有限并发队列。", window=3),
    Rule("threading", "warning", re.compile(r"@property\s*\([^)]*\batomic\b[^)]*\)\s*[^;]*\bNSMutable(?:Array|Dictionary|Set)\b"), "atomic mutable collection 只保护属性 getter/setter，不保护集合内部 mutation 或读改写复合操作；共享状态仍需串行队列、锁或 barrier。", window=3),
    Rule("threading", "info", re.compile(r"@property\s*\([^)]*\batomic\b[^)]*\)"), "atomic 只保护单次 getter/setter；如果调用方依赖跨线程一致性，仍需复核状态边界、锁或队列保护。", window=3),
    Rule("threading", "warning", re.compile(r"completionHandler\s*:\s*\^.*\b(?:tableView|collectionView|navigationController|label|imageView|view)\b"), "URLSession completion 默认不在主线程，直接访问 UIKit 前需要切回主队列。", window=8),
    Rule("threading", "warning", re.compile(r"performSelector\s*:"), "动态 selector 需要确认 respondsToSelector 和方法签名，优先使用协议或类型化调用。", window=3),
    Rule("threading", "warning", re.compile(r"objc_msgSend"), "objc_msgSend 必须使用与真实方法完全匹配的函数指针签名。"),
    Rule("async", "warning", re.compile(r"dataWithContentsOfURL\s*:"), "疑似同步网络/文件读取，避免在主线程或滚动热路径调用。"),
    Rule("async", "warning", re.compile(r"stringWithContentsOfURL\s*:"), "疑似同步读取 URL 内容，避免阻塞主线程。"),
    Rule("async", "warning", re.compile(r"sendSynchronousRequest\s*:"), "同步网络请求会阻塞线程，启动和 UI 路径应替换为异步请求。"),
    Rule("network", "info", re.compile(r"(?:data|download|upload)TaskWith(?:URL|Request)\s*:"), "确认请求 owner、取消路径、回调队列和旧结果丢弃逻辑。", window=3),
    Rule("network", "info", re.compile(r"backgroundSessionConfigurationWithIdentifier\s*:"), "后台 URLSession 适合文件上传/下载，确认 delegate、文件型 upload 和 force-quit 边界。", window=3),
    Rule("network", "warning", re.compile(r"NSURLConnection"), "NSURLConnection 是旧网络 API，维护时确认同步请求、取消、回调队列和迁移边界。"),
    Rule("network", "info", re.compile(r"\[NSURLSession\s+sharedSession\]"), "生产网络层若需要超时、缓存、delegate 或连通性策略，应考虑注入配置好的 NSURLSession。"),
    Rule("network", "info", re.compile(r"\bresume\s*\]"), "确认 NSURLSessionTask 不会重复 resume，且页面退出或条件变化时可取消。"),
    Rule("persistence", "warning", re.compile(r"standardUserDefaults.*(?:password|passwd|token|secret|credential|session|auth)", re.IGNORECASE), "NSUserDefaults 不是安全存储，token/password/session 等敏感数据应放 Keychain，并明确迁移和退出登录清理。", window=4),
    Rule("persistence", "warning", re.compile(r"standardUserDefaults.*setObject\s*:.*(?:cache|payload|response|data|items|list)", re.IGNORECASE), "NSUserDefaults 不应承载大体积缓存、接口响应或复杂列表数据；应迁移到文件、Core Data 或 SQLite，并做好账号隔离。"),
    Rule("persistence", "warning", re.compile(r"\bsynchronize\s*\]"), "NSUserDefaults synchronize 通常不应在热路径频繁调用，确认是否真需要同步落盘且不会阻塞主线程。"),
    Rule("persistence", "warning", re.compile(r"kSecAttrAccessibleWhenUnlocked(?:ThisDeviceOnly)?"), "Keychain 使用 WhenUnlocked 时，锁屏后台任务、push 唤醒或 extension 读取可能失败；确认 protected data 可用性和 errSecInteractionNotAllowed 降级。"),
    Rule("persistence", "info", re.compile(r"errSecInteractionNotAllowed"), "发现 Keychain 后台/锁屏访问失败处理；确认不会误判为 token 丢失并触发错误登出。", window=3),
    Rule("persistence", "warning", re.compile(r"@interface\s+[A-Za-z_]\w*\s*:\s*[A-Za-z_]\w*\s*<[^>]*\bNSCoding\b"), "持久化模型若从磁盘恢复，优先实现 NSSecureCoding，并在反归档时限制 allowed classes。", window=2),
    Rule("persistence", "warning", re.compile(r"archivedDataWithRootObject\s*:"), "旧式归档不强制 secure coding；持久化 model 优先使用 requiringSecureCoding 并处理 NSError。", window=3),
    Rule("persistence", "warning", re.compile(r"unarchiveObjectWith(?:Data|File)\s*:"), "旧式反归档不会限制允许类；读取持久化数据时应使用 NSSecureCoding 和 allowed classes。", window=3),
    Rule("persistence", "warning", re.compile(r"\bdecodeObjectForKey\s*:"), "NSSecureCoding 迁移中避免裸 decodeObjectForKey:；应使用 decodeObjectOfClass:/decodeObjectOfClasses: 限制允许类。"),
    Rule("persistence", "warning", re.compile(r"(?:requiresSecureCoding\s*=\s*NO|setRequiresSecureCoding\s*:\s*NO)"), "反归档显式关闭 secure coding 会放大旧归档风险；只应作为受控旧数据迁移路径，并成功后重写为 secure archive。"),
    Rule("persistence", "warning", re.compile(r"writeTo(?:File|URL)\s*:.*atomically\s*:\s*NO"), "关键持久化文件非原子写可能在 crash 或进程被杀后留下半文件；优先使用原子写并处理错误。", window=3),
    Rule("persistence", "warning", re.compile(r"NSFileProtectionNone"), "NSFileProtectionNone 会降低本地文件保护级别；确认是否确实需要锁屏后可读且不包含敏感数据。"),
    Rule("persistence", "warning", re.compile(r"\bsave\s*:\s*nil\b"), "持久化 save 错误被忽略会掩盖磁盘、迁移或校验失败；应传入 NSError 并处理失败路径。"),
    Rule("persistence", "warning", re.compile(r"dispatch_(?:async|sync)\s*\(.*\b(?:NSManagedObjectContext|NSManagedObject|managedObjectContext|self\.context)\b"), "疑似在 GCD block 中跨队列访问 Core Data context/NSManagedObject；应使用 performBlock:，跨队列只传 objectID 或 DTO。", window=3),
    Rule("persistence", "warning", re.compile(r"@property\s*\([^)]*\b(?:strong|retain)\b[^)]*\)\s*[^;]*NSManagedObject\s*\*"), "长期持有 NSManagedObject 容易跨 context/queue 或生命周期访问；列表/UI 层优先持有 objectID 或不可变 view model。"),
    Rule("persistence", "warning", re.compile(r"addPersistentStoreWithType\s*:.*error\s*:\s*nil"), "Core Data 加载 store 或迁移失败不能忽略；应记录错误并区分可重建缓存库、quarantine 和不可重建用户数据恢复。", window=5),
    Rule("persistence", "info", re.compile(r"\b(?:NSMigratePersistentStoresAutomaticallyOption|NSInferMappingModelAutomaticallyOption)\b"), "发现 Core Data lightweight migration 选项；确认复杂迁移、失败兜底、旧 store 备份和 sanity check。", window=4),
    Rule("persistence", "warning", re.compile(r"(?:data|string)WithContentsOfFile\s*:"), "同步文件读取若出现在启动、主线程或滚动热路径会造成卡顿；确认读 IO 和解析不阻塞 UI。"),
    Rule("persistence", "info", re.compile(r"(?:NSSearchPathForDirectoriesInDomains\s*\(\s*NSDocumentDirectory|URLsForDirectory\s*:\s*NSDocumentDirectory)"), "Documents 默认会备份；缓存或可重建数据应放 Caches/Application Support 并明确备份策略。", window=2),
    Rule("persistence", "info", re.compile(r"(?:NSSearchPathForDirectoriesInDomains\s*\(\s*NSCachesDirectory|URLsForDirectory\s*:\s*NSCachesDirectory)"), "Caches 可被系统清理；不要把唯一业务数据或用户生成内容只存在 Caches。", window=2),
    Rule("persistence", "info", re.compile(r"NSURLIsExcludedFromBackupKey"), "发现排除备份标记；确认只用于可重建缓存，并保留用户生成数据的备份语义。", window=3),
    Rule("persistence", "info", re.compile(r"\b(?:NSPersistentContainer|NSManagedObjectContext)\b"), "Core Data 需要确认 context 队列、save 错误处理、合并策略和 model migration。", window=3),
    Rule("persistence", "warning", re.compile(r"FMDatabase\s*\*.*databaseWithPath\s*:"), "FMDatabase 实例不要跨线程共享；多线程读写优先使用 FMDatabaseQueue 或明确单连接串行队列。"),
    Rule("persistence", "info", re.compile(r"PRAGMA\s+journal_mode\s*=\s*WAL", re.IGNORECASE), "发现 SQLite WAL；确认 busy_timeout、checkpoint 策略，以及备份/迁移时同时处理 -wal 和 -shm 文件。", window=3),
    Rule("persistence", "info", re.compile(r"(?:sqlite3_busy_timeout|PRAGMA\s+busy_timeout)", re.IGNORECASE), "发现 SQLite busy timeout；确认写锁等待、重试边界和错误日志。", window=3),
    Rule("persistence", "info", re.compile(r"\b(?:beginTransaction|inTransaction|sqlite3_exec\s*\([^)]*BEGIN)\b"), "批量 SQLite/FMDB 写入应放在 transaction 中，并确保失败 rollback 和错误上报。", window=3),
    Rule("persistence", "info", re.compile(r"\b(?:sqlite3_(?:open|exec|prepare_v2)|FMDatabase(?:Queue)?|execute(?:Update|Query)\s*:)"), "SQLite/FMDB 访问需要确认串行队列、事务、绑定参数、schema version 和迁移失败处理。", window=3),
    Rule("memory", "warning", re.compile(r"@property\s*\([^)]*\bassign\b[^)]*\)[^;]*\*"), "Objective-C 对象属性使用 assign 可能造成悬垂指针，确认是否应为 weak/strong/copy。", window=3),
    Rule("memory", "warning", re.compile(r"__unsafe_unretained"), "__unsafe_unretained 不会置 nil，容易形成悬垂引用，需确认生命周期绝对受控。"),
    Rule("memory", "warning", re.compile(r"@property\s*\([^)]*\b(?:strong|retain)\b[^)]*\)\s*[^;]*\(\s*\^"), "block 属性必须使用 copy，strong/retain 不能表达 block 从栈复制到堆的语义。", window=3),
    Rule("memory", "warning", re.compile(r"@property\s*\([^)]*\b(?:strong|retain)\b[^)]*\)\s*[^;]*(?:delegate|dataSource)\b", re.IGNORECASE), "delegate/dataSource 通常应为 weak，strong/retain 容易形成循环引用。", window=3),
    Rule("memory", "warning", re.compile(r"scheduledTimerWithTimeInterval\s*:"), "NSTimer 会持有 target，确认 invalidate 路径或 weak proxy。"),
    Rule("memory", "warning", re.compile(r"displayLinkWithTarget\s*:"), "CADisplayLink 会持有 target，确认 invalidate 路径或 weak proxy。"),
    Rule("memory", "warning", re.compile(r"addObserverForName\s*:"), "block observer 会返回 token，确认保存并移除 token。", window=3),
    Rule("memory", "info", re.compile(r"\bimageNamed\s*:"), "imageNamed: 使用 UIKit 命名缓存；复核是否只用于 bundle/asset catalog 中小型复用资源。大图、一次性图、下载图或动态路径优先文件读取、ImageIO downsampling 和业务缓存。", window=3),
    Rule("memory", "info", re.compile(r"\bimageWithData\s*:"), "imageWithData: 可能在显示时按原图解码；若用于大图缩略图，优先使用 CGImageSourceCreateThumbnailAtIndex 按展示尺寸 downsample。", window=3),
    Rule("memory", "info", re.compile(r"\bimageWithContentsOfFile\s*:"), "imageWithContentsOfFile: 不走 imageNamed 命名缓存，但大图仍可能按原图解码；缩略图场景优先 ImageIO downsampling。", window=3),
    Rule("memory", "info", re.compile(r"\bCGImageSourceCreateThumbnailAtIndex\s*\("), "发现 ImageIO downsampling；确认设置目标 max pixel size、方向 transform、source 不提前缓存原图，并正确释放 CGImageSource/CGImage。", window=5),
    Rule("memory", "info", re.compile(r"\bNSCache\b"), "NSCache 只适合可重建内存缓存；确认 countLimit/totalCostLimit、cost 估算、缓存 key 维度和 memory warning 清理策略。", window=5),
    Rule("memory", "warning", re.compile(r"(?:NSMutableDictionary<[^>]*(?:UIImage|NSAttributedString)|\bNSMutableDictionary\s*\*[^;]*(?:cache|Cache|image|Image|height|Height|text|Text))"), "NSMutableDictionary 作为图片、高度或富文本缓存时要确认上限、淘汰策略和 memory warning 清理；多数内存缓存优先 NSCache。", window=3),
    Rule("memory", "warning", re.compile(r"for\s*\([^)]*\).*?(?:imageWithData\s*:|imageWithContentsOfFile\s*:|JSONObjectWithData\s*:|NSJSONSerialization|drawInRect\s*:|UIGraphics)", re.DOTALL), "批量循环内创建图片、JSON、字符串或绘图临时对象时，确认是否需要局部 @autoreleasepool 和分批处理来控制峰值。", window=8),
    Rule("memory", "warning", re.compile(r"\bobjc_setAssociatedObject\s*\("), "associated object 会制造隐藏所有权；确认 static key、association policy、block copy、ASSIGN 非 weak，以及对象是否反向持有 owner。", window=4),
    Rule("memory", "warning", re.compile(r"\bOBJC_ASSOCIATION_ASSIGN\b"), "OBJC_ASSOCIATION_ASSIGN 不是 zeroing weak，对象释放后不会自动置 nil；确认生命周期绝对受控或改用 weak wrapper。", window=3),
    Rule("memory", "warning", re.compile(r"\bobjc_removeAssociatedObjects\s*\("), "不要用 objc_removeAssociatedObjects 清空宿主对象上的所有关联状态；通常只应对自己的 key set nil。", window=2),
    Rule("runtime", "warning", re.compile(r"addObserver\s*:.*forKeyPath\s*:"), "KVO 需要唯一 context，并确认所有 teardown 路径 remove 平衡。", window=5),
    Rule("runtime", "warning", re.compile(r"addObserver\s*:.*forKeyPath\s*:.*context\s*:\s*NULL"), "KVO 使用 NULL context 难以区分来源，建议使用唯一 static context。", window=6),
    Rule("runtime", "warning", re.compile(r"removeObserver\s*:.*forKeyPath\s*:"), "KVO remove 前确认 observation 已添加且只移除一次。", window=5),
    Rule("runtime", "info", re.compile(r"observeValueForKeyPath\s*:"), "KVO 回调需要先判断 context，只处理自己的 observation，其他事件交给 super。", window=6),
    Rule("runtime", "warning", re.compile(r"\bvalueForKey(?:Path)?\s*:"), "KVC key 若来自动态输入可能抛异常，优先白名单或类型化访问。", window=3),
    Rule("runtime", "warning", re.compile(r"\bsetValue\s*:.*forKey(?:Path)?\s*:"), "KVC setValue 需处理 nil、标量和未知 key 边界。", window=5),
    Rule("runtime", "warning", re.compile(r"\bsetValuesForKeysWithDictionary\s*:"), "批量 KVC 赋值需要先做 key 白名单和 NSNull/类型收敛，避免 undefined key 或标量 nil 崩溃。", window=3),
    Rule("runtime", "warning", re.compile(r"\+\s*\(void\)\s*load\b"), "+load 会在启动早期自动执行，确认没有顺序依赖、重活或隐式 hook；普通业务初始化应迁到显式 bootstrap。"),
    Rule("runtime", "warning", re.compile(r"method_exchangeImplementations\s*\("), "swizzling 会改变全局行为，确认 dispatch_once、签名兼容、原实现调用，以及是否存在多处 hook 冲突。"),
    Rule("runtime", "warning", re.compile(r"class_(?:add|replace)Method\s*\("), "动态方法注入常和 swizzling/hook 绑定，确认 selector 签名、覆盖顺序和失败分支都可审计。"),
    Rule("runtime", "warning", re.compile(r"\+\s*\([^)]*\)\s*\w*resolveInstanceMethod\s*:"), "动态方法解析会改变消息查找路径，确认是否与 swizzling 或消息转发链叠加。"),
    Rule("runtime", "warning", re.compile(r"[-+]\s*\([^)]*\)\s*\w*forwardingTargetForSelector\s*:"), "发现消息快速转发入口，确认只用于明确代理/路由，不要依赖它吞掉未知 selector。"),
    Rule("runtime", "warning", re.compile(r"[-+]\s*\([^)]*\)\s*\w*methodSignatureForSelector\s*:"), "发现消息转发签名入口，伪造签名会影响返回值 ABI，需确认 selector 白名单和返回类型边界。"),
    Rule("runtime", "warning", re.compile(r"[-+]\s*\([^)]*\)\s*\w*forwardInvocation\s*:"), "发现完整消息转发入口，确认 forwardInvocation 不吞真实错误，并记录 target、selector、调用栈和降级动作。"),
    Rule("runtime", "warning", re.compile(r"\bNSClassFromString\s*\("), "NSClassFromString 硬编码类名易受模块名、重命名和链接裁剪影响，需有存在性判断和降级路径。"),
    Rule("rendering", "warning", re.compile(r"masksToBounds\s*=\s*YES"), "masksToBounds 可能触发裁剪/离屏问题；若同层还有阴影应拆分内外层。"),
    Rule("rendering", "warning", re.compile(r"shouldRasterize\s*=\s*YES"), "rasterize 只适合复杂但静态内容，确认 rasterizationScale 和缓存失效成本。"),
    Rule("rendering", "info", re.compile(r"shadowOpacity\s*="), "设置阴影时检查是否有稳定 shadowPath，尤其是列表 cell。"),
    Rule("layout", "warning", re.compile(r"(?:mas_)?remakeConstraints\s*:"), "remakeConstraints 会移除并重建约束，避免在滚动热路径高频调用。", window=3),
    Rule("layout", "info", re.compile(r"activateConstraints\s*:"), "确认固定约束只创建一次，不在 configure/layoutSubviews 中重复创建。"),
    Rule("layout", "info", re.compile(r"layoutSubviews"), "确认 layoutSubviews 中没有重复添加约束、同步 IO 或复杂计算。"),
    Rule("layout", "info", re.compile(r"layoutIfNeeded\s*\]"), "确认 layoutIfNeeded 不在循环或滚动热路径中高频触发。"),
    Rule("scrolling", "warning", re.compile(r"\breloadData\s*\]"), "reloadData 命中滚动热路径时可能卡顿；确认是否可改为局部刷新或 diff。"),
    Rule("scrolling", "info", re.compile(r"dequeueReusableCellWithIdentifier\s*:"), "确认 reuse identifier 稳定、已 register，且 cell 配置幂等。", window=3),
    Rule("scrolling", "info", re.compile(r"estimatedRowHeight\s*="), "确认 estimatedRowHeight 与高度策略匹配，偏差过大会导致滚动条跳动和布局修正。"),
    Rule("scrolling", "info", re.compile(r"prefetch(?:Rows|Items)AtIndexPaths\s*:"), "prefetch 必须只做可取消的预热工作，避免 completion 直接更新 UI。", window=3),
    Rule("crash", "warning", re.compile(r"\b(?:arrayWithObjects|dictionaryWithObjectsAndKeys)\s*:"), "可变参数集合构造遇到 nil 会截断或异常，传入可空值前先过滤或提供降级值。", window=3),
    Rule("crash", "info", re.compile(r"\b(?:addObject|insertObject)\s*:"), "向数组插入外部数据前确认非 nil；若上一行已校验可忽略。"),
    Rule("crash", "warning", re.compile(r"\bsetObject\s*:.*?\bforKey\s*:"), "向字典写入 nil key/value 会崩溃，外部数据入库前需要显式校验。"),
    Rule("crash", "warning", re.compile(r"\b(?:self\.)?[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)?\s*\[\s*(?:index|idx|row|section|i|indexPath\.(?:row|section|item)|\w+Index)\s*\]"), "数组下标访问需要边界保护，尤其是异步更新或服务端数据变化后。"),
    Rule("crash", "warning", re.compile(r"\bobjectAtIndexedSubscript\s*:"), "数组下标访问需要边界保护，尤其是异步更新或服务端数据变化后。"),
    Rule("crash", "warning", re.compile(r"objectAtIndex\s*:"), "数组访问需要边界检查，尤其是服务端数据或异步更新后。"),
    Rule("crash", "warning", re.compile(r"objectForKey\s*:"), "字典值来自外部数据时需要类型校验，避免后续 unrecognized selector。"),
    Rule("crash", "warning", re.compile(r"performBatchUpdates\s*:"), "列表批量更新前后数据源数量必须和 insert/delete/reload 操作一致。", window=3),
    Rule("crash", "warning", re.compile(r"\b(?:insert|delete|reload)(?:Rows|Items)AtIndexPaths\s*:|\bmove(?:Row|Item)AtIndexPath\s*:|\b(?:insert|delete|reload)Sections\s*:"), "列表局部更新必须保证数据源先完成对应变更，且 indexPath/section 与更新前后数量一致。", window=3),
    Rule("crash", "info", re.compile(r"beginUpdates|endUpdates"), "UITableView begin/end updates 需要先更新数据源，并保证 indexPath 与数量变化一致。"),
    Rule("crash", "info", re.compile(r"@catch\s*\("), "不要用 @try/@catch 作为常规防崩溃方案；捕获异常后继续运行可能隐藏状态损坏。", window=3),
]

PROJECT_PRIVACY_MANIFEST_RULE = Rule(
    "compliance",
    "warning",
    re.compile(r"$^"),
    "疑似 iOS 工程但未发现 PrivacyInfo.xcprivacy。App、framework 和第三方 SDK target 都应盘点隐私清单、Required Reason API、tracking 和采集数据声明。",
)


@dataclass(frozen=True)
class Finding:
    path: Path
    line_number: int
    end_line_number: int
    rule: Rule
    text: str


def is_scannable_file(path: Path) -> bool:
    return path.suffix in SCANNABLE_EXTENSIONS or path.name in SCANNABLE_FILE_NAMES


def is_excluded_path(path: Path) -> bool:
    return bool(set(path.parts) & DEFAULT_EXCLUDED_DIRS)


def iter_scannable_files(root: Path, include_tests: bool) -> Iterable[Path]:
    if root.is_file():
        if is_scannable_file(root):
            yield root
        return

    for path in root.rglob("*"):
        if path.is_dir():
            continue
        if not is_scannable_file(path):
            continue
        if is_excluded_path(path):
            continue
        if not include_tests and any(part.lower().endswith("tests") or part.lower().endswith("uitests") for part in path.parts):
            continue
        yield path


def looks_like_ios_project(root: Path) -> bool:
    if root.is_file():
        return False

    for path in root.rglob("*"):
        if is_excluded_path(path):
            continue
        if path.suffix in {".xcodeproj", ".xcworkspace"}:
            return True
        if path.name == "Info.plist":
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if "CFBundleIdentifier" in text or "UIApplicationSceneManifest" in text:
                return True
    return False


def has_privacy_manifest(root: Path) -> bool:
    if root.is_file():
        return root.name == "PrivacyInfo.xcprivacy"

    for path in root.rglob("PrivacyInfo.xcprivacy"):
        if not is_excluded_path(path):
            return True
    return False


def iter_project_findings(root: Path, selected_rules: list[Rule], min_level: str) -> Iterable[Finding]:
    if root.is_file():
        return
    if LEVEL_ORDER[PROJECT_PRIVACY_MANIFEST_RULE.level] < LEVEL_ORDER[min_level]:
        return
    if PROJECT_PRIVACY_MANIFEST_RULE.category not in {rule.category for rule in selected_rules}:
        return
    if looks_like_ios_project(root) and not has_privacy_manifest(root):
        yield Finding(
            root / "PrivacyInfo.xcprivacy",
            1,
            1,
            PROJECT_PRIVACY_MANIFEST_RULE,
            "未找到 PrivacyInfo.xcprivacy",
        )


def strip_block_comments(lines: list[str]) -> list[str]:
    cleaned: list[str] = []
    in_block_comment = False
    for line in lines:
        result = []
        index = 0
        string_delimiter: str | None = None
        escaped = False
        while index < len(line):
            if in_block_comment:
                end = line.find("*/", index)
                if end == -1:
                    index = len(line)
                    continue
                in_block_comment = False
                index = end + 2
                continue

            char = line[index]
            if string_delimiter:
                result.append(char)
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == string_delimiter:
                    string_delimiter = None
                index += 1
                continue

            if char in {'"', "'"}:
                string_delimiter = char
                result.append(char)
                index += 1
                continue

            if line.startswith("//", index):
                index = len(line)
                continue
            if line.startswith("/*", index):
                in_block_comment = True
                index += 2
                continue

            result.append(char)
            index += 1
        cleaned.append("".join(result))
    return cleaned


def normalized_window(lines: list[str], start_index: int, window: int) -> tuple[str, int]:
    selected = lines[start_index:start_index + window]
    non_empty = [line.strip() for line in selected if line.strip()]
    text = " ".join(non_empty)
    text = re.sub(r"\s+", " ", text)
    end_line = start_index + max(len(selected), 1)
    return text, end_line


def normalized_context(lines: list[str], center_index: int, radius: int) -> str:
    start_index = max(center_index - radius, 0)
    end_index = min(center_index + radius + 1, len(lines))
    selected = lines[start_index:end_index]
    non_empty = [line.strip() for line in selected if line.strip()]
    text = " ".join(non_empty)
    return re.sub(r"\s+", " ", text)


def scan_file(path: Path, rules: list[Rule], min_level: str) -> Iterable[Finding]:
    min_order = LEVEL_ORDER[min_level]
    try:
        raw_lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError as exc:
        print(f"无法读取 {path}: {exc}", file=sys.stderr)
        return

    lines = strip_block_comments(raw_lines)
    emitted: set[tuple[int, str, str]] = set()

    for line_number, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not stripped:
            continue
        for rule in rules:
            if LEVEL_ORDER[rule.level] < min_order:
                continue
            if rule.file_pattern and not rule.file_pattern.search(path.name):
                continue
            search_text, end_line = normalized_window(lines, line_number - 1, rule.window)
            if not search_text:
                continue
            if rule.exclude_pattern and rule.exclude_pattern.search(normalized_context(lines, line_number - 1, rule.window)):
                continue
            key = (line_number, rule.category, rule.message)
            if key in emitted:
                continue
            if rule.pattern.search(search_text):
                emitted.add(key)
                yield Finding(path, line_number, end_line, rule, stripped)


def select_rules(category: str | None) -> list[Rule]:
    if category is None:
        return RULES
    return [rule for rule in RULES if rule.category == category]


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="扫描 Objective-C iOS 项目中的性能、崩溃、运行时、持久化、构建、安全、后台和静态工具链风险模式。")
    parser.add_argument("path", type=Path, help="要扫描的项目目录或单个源码/配置文件")
    parser.add_argument("--category", choices=sorted({rule.category for rule in RULES}), help="只扫描指定分类")
    parser.add_argument("--min-level", choices=sorted(LEVEL_ORDER, key=LEVEL_ORDER.get), default="info", help="最低输出级别")
    parser.add_argument("--format", choices=("text", "json"), default="text", help="输出格式")
    parser.add_argument("--max-findings", type=int, default=0, help="最多输出多少条；0 表示不限制")
    parser.add_argument("--include-tests", action="store_true", help="包含 Tests / UITests 目录")
    parser.add_argument("--fail-on-finding", action="store_true", help="发现风险提示时返回非 0 状态码，适合接入 CI")
    return parser.parse_args(argv)


def finding_to_dict(root: Path, finding: Finding) -> dict[str, object]:
    relative = finding.path.relative_to(root) if root.is_dir() else Path(finding.path.name)
    return {
        "path": str(relative),
        "line": finding.line_number,
        "end_line": finding.end_line_number,
        "category": finding.rule.category,
        "level": finding.rule.level,
        "message": finding.rule.message,
        "text": finding.text,
    }


def print_findings(root: Path, findings: list[Finding], output_format: str) -> None:
    if output_format == "json":
        payload = {
            "count": len(findings),
            "findings": [finding_to_dict(root, finding) for finding in findings],
            "note": "这些结果是人工 review 线索，不代表确定缺陷。",
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return

    for finding in findings:
        relative = finding.path.relative_to(root) if root.is_dir() else finding.path.name
        line_range = f"{finding.line_number}" if finding.end_line_number == finding.line_number else f"{finding.line_number}-{finding.end_line_number}"
        print(f"[{finding.rule.level}] {finding.rule.category} {relative}:{line_range}")
        print(f"  {finding.rule.message}")
        print(f"  {finding.text}")

    print()
    print(f"共发现 {len(findings)} 条风险提示。请结合上下文人工复核，不要机械替换。")


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    root = args.path.expanduser().resolve()
    if not root.exists():
        print(f"路径不存在: {root}", file=sys.stderr)
        return 2

    rules = select_rules(args.category)
    findings: list[Finding] = []
    findings.extend(iter_project_findings(root, rules, args.min_level))
    for scannable_file in iter_scannable_files(root, include_tests=args.include_tests):
        findings.extend(scan_file(scannable_file, rules, args.min_level))
        if args.max_findings > 0 and len(findings) >= args.max_findings:
            findings = findings[:args.max_findings]
            break

    if not findings:
        if args.format == "json":
            print(json.dumps({"count": 0, "findings": [], "note": "未发现匹配的风险模式。"}, ensure_ascii=False, indent=2))
        else:
            print("未发现匹配的风险模式。")
        return 0

    print_findings(root, findings, args.format)
    return 1 if args.fail_on_finding else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
