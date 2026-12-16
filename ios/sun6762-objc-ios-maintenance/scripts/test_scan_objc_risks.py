#!/usr/bin/env python3
"""scan_objc_risks.py 的轻量自测。

该测试只验证脚本能力边界，不代表业务项目中每个命中都是真实缺陷。
"""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap


SCRIPT = Path(__file__).with_name("scan_objc_risks.py")


def run_scan(project: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(project), *args],
        check=False,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )


def write_fixture(project: Path) -> None:
    source = textwrap.dedent(
        """
        #import <UIKit/UIKit.h>

        @interface FeedController : UIViewController
        @property (nonatomic, strong) void (^completion)(void);
        @property (nonatomic, strong) id<UITableViewDelegate> delegate;
        @property (nonatomic, assign) NSString *selectedTitle;
        @property (nonatomic, strong) UIWebView *legacyWebView;
        @property (atomic, strong) NSMutableArray *atomicItems;
        @end

        @implementation FeedController

        - (void)viewDidLoad {
            [super viewDidLoad];

            [self.model addObserver:self
                         forKeyPath:@"status"
                            options:NSKeyValueObservingOptionNew
                            context:NULL];

            [self.cardView mas_remakeConstraints:^(MASConstraintMaker *make) {
                make.edges.equalTo(self.view);
            }];

            NSURLSessionDataTask *task = [[NSURLSession sharedSession]
                dataTaskWithURL:self.URL
               completionHandler:^(NSData *data, NSURLResponse *response, NSError *error) {
                   [self.tableView reloadData];
               }];
            [task resume];

            dispatch_sync(dispatch_get_main_queue(), ^{
                [self.tableView reloadData];
            });
            dispatch_sync(self.stateQueue, ^{
                [self.atomicItems removeAllObjects];
            });
            dispatch_sync(dispatch_get_global_queue(QOS_CLASS_BACKGROUND, 0), ^{
                [self rebuildCache];
            });
            dispatch_semaphore_wait(self.parseSemaphore, DISPATCH_TIME_FOREVER);
            OSSpinLock legacyLock = OS_SPINLOCK_INIT;
            OSSpinLockLock(&legacyLock);
            OSSpinLockUnlock(&legacyLock);
            for (NSURL *url in self.pendingURLs) {
                dispatch_async(dispatch_get_global_queue(QOS_CLASS_DEFAULT, 0), ^{
                    NSData *payload = [NSData dataWithContentsOfURL:url];
                    dispatch_semaphore_wait(self.parseSemaphore, DISPATCH_TIME_FOREVER);
                    [self parsePayload:payload];
                    dispatch_semaphore_signal(self.parseSemaphore);
                });
            }
            dispatch_apply(self.payloads.count, dispatch_get_global_queue(QOS_CLASS_UTILITY, 0), ^(size_t index) {
                [self parsePayload:self.payloads[index]];
            });

            __unsafe_unretained id unsafeTarget = self.target;
            NSArray *titles = [NSArray arrayWithObjects:self.selectedTitle, self.fallbackTitle, nil];
            id item = self.items[indexPath.row];
            [self.items addObject:item];
            [self.payload setObject:self.selectedTitle forKey:@"title"];
            [self.tableView deleteRowsAtIndexPaths:@[indexPath]
                                  withRowAnimation:UITableViewRowAnimationAutomatic];
            [self.user setValuesForKeysWithDictionary:self.payload];

            UIAlertView *alert = [[UIAlertView alloc] initWithTitle:@"Legacy"
                                                            message:@"Deprecated"
                                                           delegate:nil
                                                  cancelButtonTitle:@"OK"
                                                  otherButtonTitles:nil];
            [alert show];

            ABAddressBookRef addressBook = ABAddressBookCreateWithOptions(NULL, NULL);
            ALAssetsLibrary *library = [[ALAssetsLibrary alloc] init];
            [library description];
            [self.webView.configuration.userContentController addScriptMessageHandler:self name:@"open"];
            [self.webView evaluateJavaScript:[NSString stringWithFormat:@"window.open('%@')", self.selectedTitle]
                            completionHandler:nil];
            NSURL *plainURL = [NSURL URLWithString:@"http://api.example.com/login"];
            [plainURL description];
            NSString *client_secret = @"ABCDEF1234567890SECRET";
            NSString *privateKey = @"-----BEGIN PRIVATE KEY-----ABCDEF-----END PRIVATE KEY-----";
            NSDictionary *headers = @{@"Authorization": @"Bearer abcdefghijklmnop"};
            [headers description];
            [[UIApplication sharedApplication] canOpenURL:[NSURL URLWithString:@"cydia://package/com.example"]];
            [NSURLRequest setAllowsAnyHTTPSCertificate:YES forHost:@"api.example.com"];
            NSURLCredential *credential = [NSURLCredential credentialForTrust:self.serverTrust];
            [credential description];
            NSString *authMethod = NSURLAuthenticationMethodServerTrust;
            [authMethod description];
            NSUUID *idfa = [ASIdentifierManager sharedManager].advertisingIdentifier;
            [idfa UUIDString];
            [PHPhotoLibrary requestAuthorization:^(PHAuthorizationStatus status) {
            }];
            [[UIApplication sharedApplication] openURL:self.legacyURL];
            UIWindow *window = [UIApplication sharedApplication].keyWindow;
            CGFloat top = self.topLayoutGuide.length;
            [window description];
            (void)top;

            UIImage *namedImage = [UIImage imageNamed:@"huge_banner"];
            UIImage *fileImage = [UIImage imageWithContentsOfFile:path];
            UIImage *dataImage = [UIImage imageWithData:data];
            CGImageSourceRef source = CGImageSourceCreateWithData((__bridge CFDataRef)data, NULL);
            CGImageRef thumbnail = CGImageSourceCreateThumbnailAtIndex(source, 0, NULL);
            NSCache *transientCache = [[NSCache alloc] init];
            NSMutableDictionary *imageCache = [NSMutableDictionary dictionary];
            [imageCache setObject:dataImage forKey:@"avatar"];
            for (NSData *imageData in self.imageDataList) {
                UIImage *loopImage = [UIImage imageWithData:imageData];
                [loopImage description];
            }
            objc_setAssociatedObject(self, @selector(namedImage), namedImage, OBJC_ASSOCIATION_ASSIGN);
            objc_removeAssociatedObjects(self);
            if (thumbnail) {
                CGImageRelease(thumbnail);
            }
            if (source) {
                CFRelease(source);
            }
            [fileImage description];
            [transientCache description];
        }

        @end

        @implementation FeedController (LegacyHook)

        + (void)load {
            static dispatch_once_t onceToken;
            dispatch_once(&onceToken, ^{
                Class hookedClass = NSClassFromString(@"FeedController");
                Method original = class_getInstanceMethod(hookedClass, @selector(viewDidAppear:));
                Method replacement = class_getInstanceMethod(hookedClass, @selector(ocm_viewDidAppear:));
                BOOL added = class_addMethod(hookedClass,
                                             @selector(viewDidAppear:),
                                             method_getImplementation(replacement),
                                             method_getTypeEncoding(replacement));
                if (!added) {
                    class_replaceMethod(hookedClass,
                                        @selector(ocm_viewDidAppear:),
                                        method_getImplementation(original),
                                        method_getTypeEncoding(original));
                }
                method_exchangeImplementations(original, replacement);
            });
        }

        @end

        @interface LegacyForwarder : NSProxy
        @end

        @implementation LegacyForwarder

        + (BOOL)resolveInstanceMethod:(SEL)selector {
            return [super resolveInstanceMethod:selector];
        }

        - (id)forwardingTargetForSelector:(SEL)selector {
            return nil;
        }

        - (NSMethodSignature *)methodSignatureForSelector:(SEL)selector {
            return [NSMethodSignature signatureWithObjCTypes:"@@:"];
        }

        - (void)forwardInvocation:(NSInvocation *)invocation {
        }

        @end

        @interface DraftStore : NSObject <NSCoding>
        @property (nonatomic, copy) NSString *authToken;
        @property (nonatomic, strong) NSManagedObjectContext *context;
        @property (nonatomic, strong) NSManagedObject *draftObject;
        @property (nonatomic, strong) NSPersistentStoreCoordinator *persistentStoreCoordinator;
        @property (nonatomic, copy) NSURL *storeURL;
        @end

        @implementation DraftStore

        - (instancetype)initWithCoder:(NSCoder *)coder {
            NSString *title = [coder decodeObjectForKey:@"title"];
            [title description];
            return [self init];
        }

        - (void)persistDraft:(NSData *)payload path:(NSString *)path databasePath:(NSString *)databasePath {
            [[NSUserDefaults standardUserDefaults] setObject:self.authToken forKey:@"authToken"];
            [[NSUserDefaults standardUserDefaults] setObject:payload forKey:@"cachedResponseData"];
            [[NSUserDefaults standardUserDefaults] synchronize];
            NSDictionary *keychainQuery = @{
                (__bridge id)kSecAttrAccessible: (__bridge id)kSecAttrAccessibleWhenUnlocked
            };
            OSStatus status = SecItemCopyMatching((__bridge CFDictionaryRef)keychainQuery, NULL);
            if (status == errSecInteractionNotAllowed && UIApplication.sharedApplication.isProtectedDataAvailable) {
                [self.authToken description];
            }
            [payload writeToFile:path atomically:NO];
            [NSData dataWithContentsOfFile:path];
            id restored = [NSKeyedUnarchiver unarchiveObjectWithFile:path];
            NSKeyedUnarchiver *unarchiver = [[NSKeyedUnarchiver alloc] initForReadingWithData:payload];
            [unarchiver setRequiresSecureCoding:NO];
            NSData *archive = [NSKeyedArchiver archivedDataWithRootObject:restored];
            NSFileProtectionType protection = NSFileProtectionNone;
            [self.context save:nil];
            dispatch_async(dispatch_get_global_queue(QOS_CLASS_BACKGROUND, 0), ^{
                [self.context save:nil];
                [self.draftObject valueForKey:@"title"];
            });
            NSDictionary *options = @{
                NSMigratePersistentStoresAutomaticallyOption: @YES,
                NSInferMappingModelAutomaticallyOption: @YES
            };
            [self.persistentStoreCoordinator addPersistentStoreWithType:NSSQLiteStoreType
                                                          configuration:nil
                                                                    URL:self.storeURL
                                                                options:options
                                                                  error:nil];
            FMDatabase *database = [FMDatabase databaseWithPath:databasePath];
            [database executeUpdate:@"PRAGMA journal_mode=WAL"];
            [database executeUpdate:@"PRAGMA busy_timeout=5000"];
            [database beginTransaction];
            sqlite3_open(databasePath.UTF8String, NULL);
        }

        @end

        @interface BackgroundCoordinator : NSObject <NSURLSessionDelegate, UNUserNotificationCenterDelegate>
        @property (nonatomic) UIBackgroundTaskIdentifier backgroundTask;
        @end

        @implementation BackgroundCoordinator

        - (void)application:(UIApplication *)application didRegisterForRemoteNotificationsWithDeviceToken:(NSData *)deviceToken {
            [deviceToken description];
        }

        - (void)application:(UIApplication *)application
        didReceiveRemoteNotification:(NSDictionary *)userInfo
              fetchCompletionHandler:(void (^)(UIBackgroundFetchResult result))completionHandler {
            [userInfo description];
        }

        - (void)userNotificationCenter:(UNUserNotificationCenter *)center
               willPresentNotification:(UNNotification *)notification
                 withCompletionHandler:(void (^)(UNNotificationPresentationOptions options))completionHandler {
            [notification description];
        }

        - (void)startBackgroundWork {
            self.backgroundTask = [[UIApplication sharedApplication] beginBackgroundTaskWithExpirationHandler:^{
                dispatch_semaphore_wait(self.semaphore, DISPATCH_TIME_FOREVER);
            }];
            [[UIApplication sharedApplication] endBackgroundTask:self.backgroundTask];
            BGAppRefreshTaskRequest *request = [[BGAppRefreshTaskRequest alloc] initWithIdentifier:@"com.example.refresh"];
            [[BGTaskScheduler sharedScheduler] submitTaskRequest:request error:nil];
        }

        - (void)handleTask:(BGTask *)task {
            [task setTaskCompletedWithSuccess:YES];
        }

        - (void)application:(UIApplication *)application
        handleEventsForBackgroundURLSession:(NSString *)identifier
                          completionHandler:(void (^)(void))completionHandler {
            NSURLSessionConfiguration *configuration = [NSURLSessionConfiguration backgroundSessionConfigurationWithIdentifier:identifier];
            [configuration description];
        }

        @end

        @implementation NSString (FeedFormatting)
        - (NSString *)ocm_feed_trimmedTitle {
            return [self stringByTrimmingCharactersInSet:NSCharacterSet.whitespaceCharacterSet];
        }
        @end
        """
    ).strip()
    (project / "FeedController.m").write_text(source, encoding="utf-8")

    xcodeproj = project / "App.xcodeproj"
    xcodeproj.mkdir()
    (xcodeproj / "project.pbxproj").write_text(
        textwrap.dedent(
            """
            <<<<<<< HEAD
            OTHER_LDFLAGS = "-ObjC";
            =======
            OTHER_LDFLAGS = "-all_load";
            >>>>>>> feature/build
            HEADER_SEARCH_PATHS = "$(SRCROOT)/Vendor/**";
            ALWAYS_SEARCH_USER_PATHS = YES;
            GCC_PREFIX_HEADER = App/App-Prefix.pch;
            CLANG_ENABLE_MODULES = NO;
            PRODUCT_BUNDLE_IDENTIFIER = com.example.app;
            """
        ).strip(),
        encoding="utf-8",
    )

    (project / "App.xcconfig").write_text(
        'FRAMEWORK_SEARCH_PATHS = "$(PROJECT_DIR)/Vendor"\nCLANG_WARN_OBJC_IMPLICIT_RETAIN_SELF = NO\nWARNING_CFLAGS = -w\n',
        encoding="utf-8",
    )
    (project / "App-Prefix.pch").write_text(
        '#import <UIKit/UIKit.h>\n#import "LegacyBusinessHeader.h"\n',
        encoding="utf-8",
    )
    (project / "Podfile").write_text(
        "use_frameworks! :linkage => :static\nuse_modular_headers!\n",
        encoding="utf-8",
    )
    (project / "Podfile.lock").write_text(
        "COCOAPODS: 1.8.4\n",
        encoding="utf-8",
    )
    (project / "LegacySDK.podspec").write_text(
        "s.vendored_libraries = 'libLegacySDK.a'\ns.vendored_frameworks = 'ModernSDK.xcframework'\n",
        encoding="utf-8",
    )
    (project / "Package.swift").write_text(
        "let package = Package(dependencies: [.package(url: \"https://example.com/lib.git\", from: \"1.0.0\")])\n",
        encoding="utf-8",
    )
    (project / "Info.plist").write_text(
        textwrap.dedent(
            """
            <?xml version="1.0" encoding="UTF-8"?>
            <plist version="1.0">
            <dict>
                <key>CFBundleIdentifier</key>
                <string>com.example.app</string>
                <key>NSAppTransportSecurity</key>
                <dict>
                    <key>NSAllowsArbitraryLoads</key>
                    <true/>
                    <key>NSExceptionDomains</key>
                    <dict>
                        <key>api.example.com</key>
                        <dict>
                            <key>NSExceptionAllowsInsecureHTTPLoads</key>
                            <true/>
                        </dict>
                    </dict>
                </dict>
                <key>BGTaskSchedulerPermittedIdentifiers</key>
                <array>
                    <string>com.example.refresh</string>
                </array>
                <key>content-available</key>
                <true/>
            </dict>
            </plist>
            """
        ).strip(),
        encoding="utf-8",
    )
    (project / "quality.sh").write_text(
        textwrap.dedent(
            """
            #!/bin/sh
            xcodebuild analyze -workspace App.xcworkspace -scheme App
            infer run -- xcodebuild -workspace App.xcworkspace -scheme App build
            oclint -report-type json compile_commands.json
            # warning baseline is checked in CI.
            """
        ).strip(),
        encoding="utf-8",
    )
    (project / "Suppression.m").write_text(
        '#pragma clang diagnostic ignored "-Wdeprecated-declarations"\n',
        encoding="utf-8",
    )


def write_threading_false_positive_fixture(project: Path) -> None:
    source = textwrap.dedent(
        """
        #import <Foundation/Foundation.h>

        static void *OCMSafeStateQueueKey = &OCMSafeStateQueueKey;

        @interface SafeStore : NSObject
        @property (atomic, copy, readonly) NSString *legacyIdentifier;
        @property (nonatomic) dispatch_queue_t stateQueue;
        @end

        @implementation SafeStore

        - (instancetype)init {
            self = [super init];
            if (self) {
                _stateQueue = dispatch_queue_create("com.example.safe.state", DISPATCH_QUEUE_SERIAL);
                dispatch_queue_set_specific(_stateQueue, OCMSafeStateQueueKey, OCMSafeStateQueueKey, NULL);
            }
            return self;
        }

        - (void)performOnStateQueue:(dispatch_block_t)block {
            if (dispatch_get_specific(OCMSafeStateQueueKey) == OCMSafeStateQueueKey) {
                block();
            } else {
                dispatch_sync(self.stateQueue, block);
            }
        }

        - (void)prewarmSmallValue {
            dispatch_async(dispatch_get_global_queue(QOS_CLASS_UTILITY, 0), ^{
                [self.legacyIdentifier lowercaseString];
            });
        }

        @end
        """
    ).strip()
    (project / "SafeStore.m").write_text(source, encoding="utf-8")


def assert_contains(output: str, needle: str) -> None:
    if needle not in output:
        raise AssertionError(f"输出中缺少 {needle!r}\\n实际输出:\\n{output}")


def assert_not_contains(output: str, needle: str) -> None:
    if needle in output:
        raise AssertionError(f"输出中不应包含 {needle!r}\\n实际输出:\\n{output}")


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp)
        write_fixture(project)

        text_result = run_scan(project, "--min-level", "warning")
        if text_result.returncode != 0:
            raise AssertionError(text_result.stderr)
        assert_contains(text_result.stdout, "block 属性必须使用 copy")
        assert_contains(text_result.stdout, "delegate/dataSource 通常应为 weak")
        assert_contains(text_result.stdout, "Objective-C 对象属性使用 assign")
        assert_contains(text_result.stdout, "__unsafe_unretained 不会置 nil")
        assert_contains(text_result.stdout, "atomic mutable collection")
        assert_contains(text_result.stdout, "主线程调用时会死锁")
        assert_contains(text_result.stdout, "同步派发到自有队列")
        assert_contains(text_result.stdout, "QoS 优先级反转")
        assert_contains(text_result.stdout, "semaphore wait 会阻塞当前线程")
        assert_contains(text_result.stdout, "OSSpinLock 已废弃")
        assert_contains(text_result.stdout, "循环内无界提交 global queue")
        assert_contains(text_result.stdout, "global queue block 内存在同步 IO")
        assert_contains(text_result.stdout, "dispatch_apply 会同步等待")
        assert_contains(text_result.stdout, "URLSession completion 默认不在主线程")
        assert_contains(text_result.stdout, "KVO 需要唯一 context")
        assert_contains(text_result.stdout, "KVO 使用 NULL context")
        assert_contains(text_result.stdout, "批量 KVC 赋值需要先做 key 白名单")
        assert_contains(text_result.stdout, "NSMutableDictionary 作为图片、高度或富文本缓存")
        assert_contains(text_result.stdout, "批量循环内创建图片、JSON、字符串或绘图临时对象")
        assert_contains(text_result.stdout, "associated object 会制造隐藏所有权")
        assert_contains(text_result.stdout, "OBJC_ASSOCIATION_ASSIGN 不是 zeroing weak")
        assert_contains(text_result.stdout, "不要用 objc_removeAssociatedObjects")
        assert_contains(text_result.stdout, "+load 会在启动早期自动执行")
        assert_contains(text_result.stdout, "swizzling 会改变全局行为")
        assert_contains(text_result.stdout, "动态方法注入常和 swizzling/hook 绑定")
        assert_contains(text_result.stdout, "动态方法解析会改变消息查找路径")
        assert_contains(text_result.stdout, "发现消息快速转发入口")
        assert_contains(text_result.stdout, "发现消息转发签名入口")
        assert_contains(text_result.stdout, "发现完整消息转发入口")
        assert_contains(text_result.stdout, "NSClassFromString 硬编码类名")
        assert_contains(text_result.stdout, "remakeConstraints 会移除并重建约束")
        assert_contains(text_result.stdout, "reloadData 命中滚动热路径")
        assert_contains(text_result.stdout, "可变参数集合构造遇到 nil")
        assert_contains(text_result.stdout, "向字典写入 nil key/value 会崩溃")
        assert_contains(text_result.stdout, "数组下标访问需要边界保护")
        assert_contains(text_result.stdout, "列表局部更新必须保证数据源")
        assert_contains(text_result.stdout, "项目或配置文件仍有合并冲突标记")
        assert_contains(text_result.stdout, "这是 Objective-C category")
        assert_contains(text_result.stdout, "OTHER_LDFLAGS 缺少 $(inherited)")
        assert_contains(text_result.stdout, "-all_load 会加载所有静态库对象文件")
        assert_contains(text_result.stdout, "递归 Header Search Paths")
        assert_contains(text_result.stdout, "ALWAYS_SEARCH_USER_PATHS=YES")
        assert_contains(text_result.stdout, "PCH 中的 import 会放大编译依赖")
        assert_contains(text_result.stdout, "搜索路径配置缺少 $(inherited)")
        assert_contains(text_result.stdout, "Podspec 仍暴露闭源 .a")
        assert_contains(text_result.stdout, "发现 UIWebView")
        assert_contains(text_result.stdout, "发现 AddressBook")
        assert_contains(text_result.stdout, "发现 AssetsLibrary/ALAssetsLibrary")
        assert_contains(text_result.stdout, "发现 UIAlertView/UIActionSheet")
        assert_contains(text_result.stdout, "WKWebView JS bridge 需要消息名和来源白名单")
        assert_contains(text_result.stdout, "发现 IDFA 访问")
        assert_contains(text_result.stdout, "旧相册授权检查容易忽略 Limited")
        assert_contains(text_result.stdout, "旧 openURL: 调用应迁移")
        assert_contains(text_result.stdout, "keyWindow 或 AppDelegate window")
        assert_contains(text_result.stdout, "旧安全区/状态栏适配写法")
        assert_contains(text_result.stdout, "未发现 PrivacyInfo.xcprivacy")
        assert_contains(text_result.stdout, "ATS 全局放开")
        assert_contains(text_result.stdout, "ATS 域名例外允许明文加载")
        assert_contains(text_result.stdout, "发现明文 http:// URL")
        assert_contains(text_result.stdout, "允许任意 HTTPS 证书")
        assert_contains(text_result.stdout, "Server Trust credential")
        assert_contains(text_result.stdout, "WKWebView JS bridge 是 native 能力入口")
        assert_contains(text_result.stdout, "evaluateJavaScript 拼接外部字符串")
        assert_contains(text_result.stdout, "发现疑似私钥或证书内容")
        assert_contains(text_result.stdout, "疑似硬编码密钥")
        assert_contains(text_result.stdout, "fetch completion 必须 exactly once")
        assert_contains(text_result.stdout, "beginBackgroundTask 返回的 identifier")
        assert_contains(text_result.stdout, "expiration handler 中不应做重活")
        assert_contains(text_result.stdout, "BGTask 必须在所有成功")
        assert_contains(text_result.stdout, "APNs p8 或私钥线索")
        assert_contains(text_result.stdout, "编译 warning 被关闭或整体压制")
        assert_contains(text_result.stdout, "clang diagnostic suppression")
        assert_contains(text_result.stdout, "NSUserDefaults 不是安全存储")
        assert_contains(text_result.stdout, "NSUserDefaults 不应承载大体积缓存")
        assert_contains(text_result.stdout, "NSUserDefaults synchronize")
        assert_contains(text_result.stdout, "Keychain 使用 WhenUnlocked")
        assert_contains(text_result.stdout, "持久化模型若从磁盘恢复")
        assert_contains(text_result.stdout, "旧式归档不强制 secure coding")
        assert_contains(text_result.stdout, "旧式反归档不会限制允许类")
        assert_contains(text_result.stdout, "避免裸 decodeObjectForKey")
        assert_contains(text_result.stdout, "反归档显式关闭 secure coding")
        assert_contains(text_result.stdout, "关键持久化文件非原子写")
        assert_contains(text_result.stdout, "NSFileProtectionNone 会降低本地文件保护级别")
        assert_contains(text_result.stdout, "持久化 save 错误被忽略")
        assert_contains(text_result.stdout, "跨队列访问 Core Data context/NSManagedObject")
        assert_contains(text_result.stdout, "长期持有 NSManagedObject")
        assert_contains(text_result.stdout, "Core Data 加载 store 或迁移失败不能忽略")
        assert_contains(text_result.stdout, "同步文件读取若出现在启动")
        assert_contains(text_result.stdout, "FMDatabase 实例不要跨线程共享")

        json_result = run_scan(project, "--format", "json", "--category", "runtime")
        if json_result.returncode != 0:
            raise AssertionError(json_result.stderr)
        payload = json.loads(json_result.stdout)
        if payload["count"] < 1:
            raise AssertionError("JSON 输出应包含 runtime 命中")

        crash_result = run_scan(project, "--format", "json", "--category", "crash", "--min-level", "warning")
        if crash_result.returncode != 0:
            raise AssertionError(crash_result.stderr)
        crash_payload = json.loads(crash_result.stdout)
        if crash_payload["count"] < 4:
            raise AssertionError("JSON 输出应包含新增 crash 命中")

        threading_result = run_scan(project, "--format", "json", "--category", "threading", "--min-level", "warning")
        if threading_result.returncode != 0:
            raise AssertionError(threading_result.stderr)
        threading_payload = json.loads(threading_result.stdout)
        if threading_payload["count"] < 12:
            raise AssertionError("JSON 输出应包含 threading 深水区命中")
        threading_messages = "\n".join(finding["message"] for finding in threading_payload["findings"])
        assert_contains(threading_messages, "atomic mutable collection")
        assert_contains(threading_messages, "同步派发到自有队列")
        assert_contains(threading_messages, "QoS 优先级反转")
        assert_contains(threading_messages, "OSSpinLock 已废弃")
        assert_contains(threading_messages, "GCD 线程膨胀")
        assert_contains(threading_messages, "global queue block 内存在同步 IO")

        build_result = run_scan(project, "--format", "json", "--category", "build")
        if build_result.returncode != 0:
            raise AssertionError(build_result.stderr)
        build_payload = json.loads(build_result.stdout)
        if build_payload["count"] < 10:
            raise AssertionError("JSON 输出应包含 build 配置命中")

        compliance_result = run_scan(project, "--format", "json", "--category", "compliance", "--min-level", "warning")
        if compliance_result.returncode != 0:
            raise AssertionError(compliance_result.stderr)
        compliance_payload = json.loads(compliance_result.stdout)
        if compliance_payload["count"] < 10:
            raise AssertionError("JSON 输出应包含 compliance 合规适配命中")

        security_result = run_scan(project, "--format", "json", "--category", "security")
        if security_result.returncode != 0:
            raise AssertionError(security_result.stderr)
        security_payload = json.loads(security_result.stdout)
        if security_payload["count"] < 12:
            raise AssertionError("JSON 输出应包含 security 安全审计命中")
        security_messages = "\n".join(finding["message"] for finding in security_payload["findings"])
        assert_contains(security_messages, "ATS 全局放开")
        assert_contains(security_messages, "ATS 域名例外允许明文加载")
        assert_contains(security_messages, "发现明文 http:// URL")
        assert_contains(security_messages, "允许任意 HTTPS 证书")
        assert_contains(security_messages, "发现疑似私钥或证书内容")
        assert_contains(security_messages, "越狱检测线索")

        background_result = run_scan(project, "--format", "json", "--category", "background")
        if background_result.returncode != 0:
            raise AssertionError(background_result.stderr)
        background_payload = json.loads(background_result.stdout)
        if background_payload["count"] < 12:
            raise AssertionError("JSON 输出应包含 background 推送后台命中")
        background_messages = "\n".join(finding["message"] for finding in background_payload["findings"])
        assert_contains(background_messages, "APNs device token 注册")
        assert_contains(background_messages, "fetch completion 必须 exactly once")
        assert_contains(background_messages, "beginBackgroundTask 返回的 identifier")
        assert_contains(background_messages, "BackgroundTasks")
        assert_contains(background_messages, "后台 URLSession")

        toolchain_result = run_scan(project, "--format", "json", "--category", "toolchain")
        if toolchain_result.returncode != 0:
            raise AssertionError(toolchain_result.stderr)
        toolchain_payload = json.loads(toolchain_result.stdout)
        if toolchain_payload["count"] < 6:
            raise AssertionError("JSON 输出应包含 toolchain 静态工具链命中")
        toolchain_messages = "\n".join(finding["message"] for finding in toolchain_payload["findings"])
        assert_contains(toolchain_messages, "编译 warning 被关闭或整体压制")
        assert_contains(toolchain_messages, "clang diagnostic suppression")
        assert_contains(toolchain_messages, "clang static analyzer")
        assert_contains(toolchain_messages, "Infer")
        assert_contains(toolchain_messages, "OCLint")
        assert_contains(toolchain_messages, "warning baseline")

        persistence_result = run_scan(project, "--format", "json", "--category", "persistence")
        if persistence_result.returncode != 0:
            raise AssertionError(persistence_result.stderr)
        persistence_payload = json.loads(persistence_result.stdout)
        if persistence_payload["count"] < 22:
            raise AssertionError("JSON 输出应包含 persistence 持久化命中")
        persistence_messages = "\n".join(finding["message"] for finding in persistence_payload["findings"])
        assert_contains(persistence_messages, "Keychain 后台/锁屏访问失败处理")
        assert_contains(persistence_messages, "Core Data lightweight migration")
        assert_contains(persistence_messages, "发现 SQLite WAL")
        assert_contains(persistence_messages, "发现 SQLite busy timeout")
        assert_contains(persistence_messages, "批量 SQLite/FMDB 写入应放在 transaction")

        memory_result = run_scan(project, "--format", "json", "--category", "memory")
        if memory_result.returncode != 0:
            raise AssertionError(memory_result.stderr)
        memory_payload = json.loads(memory_result.stdout)
        if memory_payload["count"] < 16:
            raise AssertionError("JSON 输出应包含 memory 深水区命中")
        memory_messages = "\n".join(finding["message"] for finding in memory_payload["findings"])
        assert_contains(memory_messages, "imageNamed: 使用 UIKit 命名缓存")
        assert_contains(memory_messages, "imageWithData: 可能在显示时按原图解码")
        assert_contains(memory_messages, "imageWithContentsOfFile: 不走 imageNamed 命名缓存")
        assert_contains(memory_messages, "发现 ImageIO downsampling")
        assert_contains(memory_messages, "NSCache 只适合可重建内存缓存")

        failing_result = run_scan(project, "--min-level", "warning", "--fail-on-finding")
        if failing_result.returncode != 1:
            raise AssertionError("--fail-on-finding 发现风险时应返回 1")

    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp)
        write_threading_false_positive_fixture(project)

        benign_result = run_scan(project, "--format", "json", "--category", "threading", "--min-level", "warning")
        if benign_result.returncode != 0:
            raise AssertionError(benign_result.stderr)
        benign_payload = json.loads(benign_result.stdout)
        if benign_payload["count"] != 0:
            raise AssertionError(f"threading benign fixture 不应产生 warning 命中:\n{benign_result.stdout}")

        info_result = run_scan(project, "--format", "json", "--category", "threading", "--min-level", "info")
        if info_result.returncode != 0:
            raise AssertionError(info_result.stderr)
        info_messages = "\n".join(finding["message"] for finding in json.loads(info_result.stdout)["findings"])
        assert_contains(info_messages, "发现 global queue 派发")
        assert_contains(info_messages, "atomic 只保护单次 getter/setter")
        assert_not_contains(info_messages, "同步派发到自有队列")

    print("scan_objc_risks.py tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
