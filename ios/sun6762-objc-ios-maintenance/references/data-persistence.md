# 数据持久化、本地存储与迁移

当任务涉及 Objective-C iOS 的 `NSUserDefaults`、Keychain、文件读写、归档/反归档、Core Data、SQLite/FMDB、离线数据、缓存落盘、App Group 容器、数据迁移、备份策略或本地敏感数据保护时读取本文件。

## 快速目录

- 先区分数据类型
- `NSUserDefaults` 滥用
- Keychain 与后台访问时机
- 文件存储
- `NSCoding` 到 `NSSecureCoding` 迁移
- Core Data 跨线程 crash
- Core Data 迁移失败兜底
- SQLite / FMDB 线程安全与 WAL
- 缓存、离线与迁移
- 线程、错误与验证
- 审查清单

## 先区分数据类型

持久化方案先按数据语义选，不要把所有本地数据都塞进同一个工具：

- 用户偏好：少量开关、排序方式、最近选项，可用 `NSUserDefaults`。
- 敏感凭据：token、session、password、refresh token、私钥，只放 Keychain。
- 可重建缓存：图片、接口响应、首屏 snapshot、预计算结果，放 `Caches` 或自有磁盘缓存，并允许被清理。
- 用户生成或不可重建数据：草稿、下载文件、离线业务数据，放 `Documents` / `Application Support`，并明确备份策略。
- 结构化大量数据：关系查询、离线列表、增量同步，可用 Core Data 或 SQLite/FMDB。

缓存不是 source of truth。维护旧代码时，先确认数据丢失、串号、错账号、升级后打不开或退出登录残留属于哪一类问题。

## `NSUserDefaults` 滥用

`NSUserDefaults` 适合小体积、非敏感、可覆盖的偏好数据。它不适合保存 token、密码、大数组、大字典、图片二进制或复杂 model。

```objc
static NSString * const OCMFeedSortOrderDefaultsKey = @"OCMFeedSortOrder";

- (void)saveSortOrder:(NSString *)sortOrder {
    if (sortOrder.length == 0) {
        [[NSUserDefaults standardUserDefaults] removeObjectForKey:OCMFeedSortOrderDefaultsKey];
        return;
    }
    [[NSUserDefaults standardUserDefaults] setObject:sortOrder forKey:OCMFeedSortOrderDefaultsKey];
}
```

避免在热路径频繁调用 `synchronize`。现代系统会自动周期性同步；只有在 App 即将终止、extension 共享状态等少数场景才需要评估同步成本。

老项目常把 defaults 当成“小数据库”，这会带来启动变慢、跨账号串数据、Required Reason API 说明困难和退出登录残留。维护时优先收敛：

- token、session、password、refresh token、私钥迁移到 Keychain。
- 接口响应、草稿、大数组、大字典迁移到文件、Core Data 或 SQLite。
- key 加上用户、环境、版本和业务命名空间；退出登录清理账号级 key。
- 只在设置变化时写入，不在滚动、网络 completion 或频繁状态同步里反复写 defaults。

## Keychain 与后台访问时机

敏感数据应进 Keychain，并明确：

- `kSecAttrAccessible` 策略，例如是否允许锁屏后访问、是否迁移到新设备。
- access group / App Group 是否和 extension 共用。
- 退出登录时是否删除 token、refresh token 和账号隔离 key。
- `SecItemAdd` / `SecItemUpdate` / `SecItemCopyMatching` / `SecItemDelete` 的 `OSStatus` 是否完整处理。

不要把 token 先写入 `NSUserDefaults` 或普通文件再“稍后迁移”。如果旧版本已经这样做，迁移逻辑要一次性读取、写入 Keychain、校验成功后清理旧位置，并对失败路径留日志。

后台任务、push 唤醒、后台 URLSession 回调和 extension 常在设备锁定时运行。若 item 使用 `kSecAttrAccessibleWhenUnlocked`，锁屏期间读取可能返回 `errSecInteractionNotAllowed`。不要把这类失败当成“token 丢失”并触发登出。

```objc
- (BOOL)canReadProtectedKeychainItem {
    if (!UIApplication.sharedApplication.isProtectedDataAvailable) {
        return NO;
    }
    return YES;
}
```

选择 `kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly` 时，要确认业务确实需要锁屏后后台访问，并接受“不可迁移到新设备”的语义。使用 `kSecAttrAccessibleWhenUnlockedThisDeviceOnly` 时，要确认后台路径会延迟到 protected data 可用后再读取。无论选择哪种，都要记录 `OSStatus` 并区分 `errSecItemNotFound`、`errSecInteractionNotAllowed` 和权限/access group 配置错误。

## 文件存储

文件持久化要同时考虑目录、原子写、保护等级、备份和错误处理。

```objc
- (BOOL)writeSnapshot:(NSData *)snapshot toURL:(NSURL *)URL error:(NSError * _Nullable * _Nullable)error {
    if (snapshot.length == 0) {
        return NO;
    }

    NSDictionary<NSFileAttributeKey, id> *attributes = @{
        NSFileProtectionKey: NSFileProtectionCompleteUntilFirstUserAuthentication
    };
    return [snapshot writeToURL:URL
                        options:NSDataWritingAtomic
                          error:error]
        && [[NSFileManager defaultManager] setAttributes:attributes
                                             ofItemAtPath:URL.path
                                                    error:error];
}
```

关键边界：

- `Documents` 默认会被备份，缓存或可重建数据不要放进去。
- `Caches` 可被系统清理，不能存唯一副本。
- 大文件读写和 JSON 解析放后台队列，避免启动、滚动和主线程生命周期路径同步 IO。
- 写入业务关键文件时使用原子写；旧 API 的 `atomically:NO` 在 crash 或进程被杀时可能留下半文件。
- 需要排除 iCloud backup 的文件设置 `NSURLIsExcludedFromBackupKey`。

## `NSCoding` 到 `NSSecureCoding` 迁移

持久化 model 优先实现 `NSSecureCoding`，反归档时指定允许类。老式 `unarchiveObjectWithData:` / `unarchiveObjectWithFile:` 不校验类，遇到篡改数据、旧版本结构或不可信输入时风险更高。

```objc
@interface OCMDraft : NSObject <NSSecureCoding>
@property (class, nonatomic, readonly) BOOL supportsSecureCoding;
@property (nonatomic, copy, readonly) NSString *identifier;
@end

+ (BOOL)supportsSecureCoding {
    return YES;
}

- (instancetype)initWithCoder:(NSCoder *)coder {
    NSString *identifier = [coder decodeObjectOfClass:NSString.class forKey:@"identifier"];
    if (identifier.length == 0) {
        return nil;
    }
    return [self initWithIdentifier:identifier];
}
```

迁移旧归档格式时，不要一次性切掉老数据读取。推荐双读单写：

- 新版本优先用 `unarchivedObjectOfClasses:fromData:error:` 读取。
- 如果 secure unarchive 失败，再按白名单路径尝试旧 reader，并把成功结果重新写成 secure archive。
- archive 内保存 schema version，兼容字段缺失、类型变化和旧 enum 值。
- 失败时返回错误或清空可重建缓存；用户草稿等不可重建数据要保留原文件并上报，不能把半解析对象继续交给 UI。

在 `initWithCoder:` 内避免继续使用裸 `decodeObjectForKey:` 读取对象。使用 `decodeObjectOfClass:forKey:` 或 `decodeObjectOfClasses:forKey:`，集合内容也要限制成员类。

## Core Data

Core Data 维护重点不是“能 save”，而是 context 队列、迁移和错误处理：

- 只在 context 自己的队列里访问 `NSManagedObject` 和 `NSManagedObjectContext`。
- 后台导入使用 private queue context，保存后合并到主 context。
- 每次 `save:` 都处理 `NSError`，不要写 `[context save:nil]`。
- model 升级前确认 lightweight migration 是否足够；复杂迁移要有 mapping 或分步迁移。
- 列表 UI 持有 objectID 或 view model，不要跨队列持有 managed object 后异步使用。

### 跨线程 crash Top 3

老项目 Core Data crash 常见前三类：

- 在后台队列直接读写主队列 context，或在主线程直接读写 private queue context。
- 把 `NSManagedObject` 从一个 context/queue 传到另一个队列，在异步 block、cell 回调或通知里继续访问属性。
- migration/load store 失败后仍继续使用空 context 或旧 store，后续 save/fetch 变成随机崩溃。

修复原则是“传 objectID，不传 managed object；所有 context 操作进 `performBlock:` / `performBlockAndWait:`；load store 失败先进入降级状态”。

```objc
- (void)loadDraftWithObjectID:(NSManagedObjectID *)objectID completion:(void (^)(DraftDTO * _Nullable dto, NSError * _Nullable error))completion {
    NSManagedObjectContext *context = self.persistentContainer.newBackgroundContext;
    [context performBlock:^{
        NSError *error = nil;
        Draft *draft = (Draft *)[context existingObjectWithID:objectID error:&error];
        DraftDTO *dto = draft ? [[DraftDTO alloc] initWithDraft:draft] : nil;
        dispatch_async(dispatch_get_main_queue(), ^{
            completion(dto, error);
        });
    }];
}
```

Debug 阶段建议启用 Core Data concurrency debug 参数 `-com.apple.CoreData.ConcurrencyDebug 1`，让跨队列访问尽早 crash 在本地，而不是在线上以 Top crash 出现。

### 轻量迁移失败兜底

Lightweight migration 只能处理可推断的 model 变化。重命名、拆表、合并实体、数据修正、关系语义变化通常需要 mapping model 或分步迁移。

加载 store 前先区分数据属性：

- 可重建缓存库：迁移失败时可以备份旧 store、删除当前 store、重建并重新同步。
- 用户生成数据或离线唯一副本：不能静默删除。应保留旧 store、阻止写入、提示升级失败或走专门修复迁移。
- 账号级离线数据：key/path 带 user id；失败只影响当前账号，不污染其他账号。

兜底流程：

1. 加载 store 失败时记录 model version、store URL、error domain/code 和 underlying error。
2. 对可重建 store，先移动到带版本和时间戳的 quarantine 路径，再创建新 store。
3. 对不可重建 store，停止使用该 persistent stack，展示降级 UI 或只读恢复入口。
4. 迁移成功后跑一次轻量 sanity check，例如关键 entity 是否可 fetch、schema version 是否更新。
5. 不要在失败后继续复用旧 context；也不要在同一路径反复删除/创建造成数据抖动。

## SQLite / FMDB 线程安全与 WAL

SQLite/FMDB 适合明确 schema、查询和事务的场景。维护时检查：

- 所有数据库访问是否经过同一个串行队列或 `FMDatabaseQueue`。
- 写入批量数据是否放在 transaction 中。
- schema version、迁移顺序和失败回滚是否明确。
- `sqlite3_open`、`executeUpdate`、`executeQuery` 的错误是否记录。
- 不要拼接未转义 SQL；使用绑定参数。

FMDB 中不要把同一个 `FMDatabase` 实例暴露给多个线程。多线程场景优先用 `FMDatabaseQueue`，所有读写都进入同一个 queue block。裸 SQLite 也要明确连接模型：单连接串行最容易维护；多连接读写必须理解锁、busy timeout 和 WAL checkpoint。

WAL 可以提升读写并发，但不是“打开就完事”：

- 初始化时设置 `PRAGMA journal_mode=WAL`，并确认旧系统和备份/拷贝流程能处理 `-wal`、`-shm` 文件。
- 设置 `sqlite3_busy_timeout` 或 `PRAGMA busy_timeout`，避免短暂写锁直接失败。
- 大批量写入用 transaction，避免每条 SQL 都触发 fsync。
- 设计 checkpoint 策略，防止 WAL 文件长期膨胀；退出、后台、批量同步完成后可评估 checkpoint。
- 崩溃恢复和迁移脚本要同时处理 db、wal、shm 三个文件。

## 缓存、离线与迁移

本地持久化常见事故来自 key 和 owner 不清楚：

- key 包含用户、环境、语言、权限、schema 版本和影响结果的业务参数。
- 账号切换、退出登录、AB 实验切换时清理或隔离旧数据。
- 离线数据要记录更新时间、来源、过期策略和冲突合并规则。
- 迁移要可重复、可中断恢复；失败时不能让新旧 schema 混用。
- 可重建缓存可以清空重建，用户生成数据必须保留并提供降级路径。

## 线程、错误与验证

持久化 API 要明确回调队列。读写完成后更新 UIKit 必须切回主线程；后台写入失败不能静默吞掉。

验证时至少覆盖：

- 首次安装、升级安装、降级或旧数据迁移。
- 账号切换、退出登录、Keychain 清理。
- 弱网/离线启动、缓存命中、缓存过期。
- 写入中 kill app、磁盘空间不足、文件损坏或归档类变更。
- Core Data/SQLite 并发读写、批量导入和 schema migration。

## 审查清单

- 数据类型是否区分偏好、敏感凭据、可重建缓存、用户数据和结构化离线数据？
- `NSUserDefaults` 是否只存小体积非敏感偏好，是否避免频繁 `synchronize`？
- token/password/session 是否进入 Keychain，并处理 `OSStatus`、accessibility、账号隔离和退出登录清理？
- Keychain 后台读取是否考虑 protected data 不可用、`errSecInteractionNotAllowed` 和 `kSecAttrAccessible` 语义？
- 文件目录是否符合备份和可清理语义，关键写入是否原子，错误是否返回给调用方？
- 本地文件是否设置合适 `NSFileProtection`，可重建缓存是否排除 iCloud backup？
- 归档 model 是否使用 `NSSecureCoding` 和 allowed classes，旧 `NSCoding` 数据是否双读单写迁移？
- Core Data context 是否遵守队列约束，是否只跨队列传 `objectID`，`save:` 是否处理错误？
- Core Data 迁移失败是否区分可重建缓存库和不可重建用户数据，是否有 quarantine/只读恢复路径？
- SQLite/FMDB 是否串行访问、使用事务、绑定参数、busy timeout、WAL checkpoint 并记录错误？
- cache key 是否包含用户、版本、语言、权限和业务参数，账号切换是否隔离或清理？
- 持久化 IO、解析和迁移是否避开启动和主线程热路径？
