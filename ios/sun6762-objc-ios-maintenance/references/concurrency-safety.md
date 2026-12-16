# 并发、队列与线程安全

当任务涉及 GCD、NSOperation、异步回调、取消、共享 mutable state、dispatch barrier、死锁、竞态、后台处理后更新 UI 或多请求时序问题时读取本文件。

## 快速目录

- 线程安全原则
- 主队列与死锁
- 串行队列重入
- 共享状态保护
- 锁与优先级反转
- QoS 与队列优先级
- GCD 线程爆炸
- 异步结果时序
- 取消语义
- NSOperation
- 回调队列契约
- 审查清单
- 验证方式

## 线程安全原则

`atomic` 属性不等于对象线程安全。它只保证单次 getter/setter 的原子性，不能保护“读取后修改再写回”的组合操作。

```objc
@property (atomic, strong) NSMutableArray<Item *> *items;

- (void)appendItem:(Item *)item {
    NSMutableArray<Item *> *items = self.items;
    [items addObject:item]; // atomic getter 不保护 mutable array 内部 mutation。
}
```

真正的线程安全要明确状态归属：同一份 mutable state 只在一个串行队列、同一把锁、同一个 actor-like 对象或同一个 concurrent queue + barrier 里读写。`atomic` 可以避免 getter/setter 返回半初始化指针，但不能让 `NSMutableArray`、`NSMutableDictionary`、计数器递增、缓存读后写等复合操作安全。

旧 Objective-C 项目里，线程问题通常来自：

- 多个回调同时改 `NSMutableArray` / `NSMutableDictionary`。
- 后台队列更新 UIKit。
- 搜索、分页、图片请求返回顺序不稳定，旧结果覆盖新结果。
- 主线程调用 `dispatch_sync(dispatch_get_main_queue(), ...)`。
- 在串行队列内部再次 `dispatch_sync` 到同一个队列。
- 高优先级 UI/交互路径同步等待低 QoS 队列、锁或 semaphore。
- 用 `OSSpinLock` 保护共享状态，锁持有者被低优先级线程占住后造成优先级反转。
- 大量任务丢到 global queue，每个任务又做同步 IO、锁等待或 semaphore wait，触发 GCD 线程膨胀。
- cancellation 只取消网络，不取消 completion 中的后续解析或 UI 更新。

## 主队列与死锁

切回主线程要判断当前线程：

```objc
static inline void OCMDispatchOnMain(dispatch_block_t block) {
    if (NSThread.isMainThread) {
        block();
    } else {
        dispatch_async(dispatch_get_main_queue(), block);
    }
}
```

避免：

```objc
dispatch_sync(dispatch_get_main_queue(), ^{
    [self.tableView reloadData];
});
```

这段如果从主线程调用会死锁。UI 更新通常使用 `dispatch_async`，需要同步返回值时应重新设计调用方，不要在后台强行同步取 UI 状态。

## 串行队列重入

串行队列不是递归锁。已经运行在某个串行队列上时，再同步派发到同一个队列会等待自己结束，形成死锁：

```objc
dispatch_queue_t stateQueue = dispatch_queue_create("com.example.store.state", DISPATCH_QUEUE_SERIAL);

dispatch_async(stateQueue, ^{
    dispatch_sync(stateQueue, ^{
        [self.items removeAllObjects];
    });
});
```

维护旧代码时，不要用 `dispatch_get_current_queue()` 判断当前队列；它早已不适合作为同步逻辑依据。需要同步读写时，可以用 queue-specific key 标记自己的队列：

```objc
static void *OCMStateQueueKey = &OCMStateQueueKey;

_stateQueue = dispatch_queue_create("com.example.store.state", DISPATCH_QUEUE_SERIAL);
dispatch_queue_set_specific(_stateQueue, OCMStateQueueKey, OCMStateQueueKey, NULL);

- (void)performOnStateQueue:(dispatch_block_t)block {
    if (dispatch_get_specific(OCMStateQueueKey) == OCMStateQueueKey) {
        block();
    } else {
        dispatch_sync(self.stateQueue, block);
    }
}
```

更推荐的边界是：对外暴露异步 API，内部所有状态读写只进 `stateQueue`；只有必须同步返回快照时，才用上面的 helper，并保证 block 很短、不调用外部回调、不触发 UI 更新。

## 共享状态保护

共享 mutable collection 要么只在一个串行队列访问，要么用锁/队列保护。不要在多个 URLSession completion 里直接修改同一个 `NSMutableDictionary`。

```objc
@interface Store ()
@property (nonatomic) dispatch_queue_t stateQueue;
@property (nonatomic, strong) NSMutableDictionary<NSString *, Item *> *itemsByID;
@end

- (instancetype)init {
    self = [super init];
    if (self) {
        _stateQueue = dispatch_queue_create("com.example.store.state", DISPATCH_QUEUE_SERIAL);
        _itemsByID = [NSMutableDictionary dictionary];
    }
    return self;
}

- (void)updateItem:(Item *)item {
    dispatch_async(self.stateQueue, ^{
        self.itemsByID[item.identifier] = item;
    });
}
```

读多写少时可以使用 concurrent queue + barrier，但要保证所有读写都通过同一个队列。

## 锁与优先级反转

`OSSpinLock` 已经不适合现代 iOS 代码。它会自旋等待，如果低优先级线程持有锁，高优先级线程会持续占 CPU 等锁，反而让锁持有者更难得到调度机会，形成优先级反转。旧项目中看到 `OSSpinLock`、`OSSpinLockLock`、`OSSpinLockUnlock`，优先迁移到 `os_unfair_lock`、`NSLock` 或串行队列。

```objc
#import <os/lock.h>

@interface Store ()
@property (nonatomic) os_unfair_lock stateLock;
@property (nonatomic, strong) NSMutableDictionary<NSString *, Item *> *itemsByID;
@end

- (instancetype)init {
    self = [super init];
    if (self) {
        _stateLock = OS_UNFAIR_LOCK_INIT;
        _itemsByID = [NSMutableDictionary dictionary];
    }
    return self;
}

- (nullable Item *)itemForIdentifier:(NSString *)identifier {
    os_unfair_lock_lock(&_stateLock);
    Item *item = self.itemsByID[identifier];
    os_unfair_lock_unlock(&_stateLock);
    return item;
}
```

`os_unfair_lock` 适合很短的临界区：只读写内存状态，不在持锁期间做 IO、网络、数据库、日志重活、同步派发或调用外部 block/delegate。它不是递归锁；同一线程重复加锁也会死锁。需要递归语义、条件等待或跨 Objective-C 对象协作时，优先考虑 `NSRecursiveLock`、`NSConditionLock`、`pthread_mutex` 或重新收窄状态边界。

## QoS 与队列优先级

QoS 不是“越高越好”。高优先级路径同步等待低优先级工作，会造成可见卡顿：

```objc
dispatch_queue_t backgroundQueue = dispatch_get_global_queue(QOS_CLASS_BACKGROUND, 0);

dispatch_async(dispatch_get_global_queue(QOS_CLASS_USER_INITIATED, 0), ^{
    dispatch_sync(backgroundQueue, ^{
        [self rebuildCache];
    });
});
```

常见治理原则：

- UI 交互路径不要同步等待 background / utility 队列结果；改成异步回调、预热或缓存快照。
- 队列 QoS 要贴合真实工作：用户正在等待的解析用 `USER_INITIATED`，预取、清理和索引用 `UTILITY` 或 `BACKGROUND`。
- `NSOperation` 依赖链要统一检查 `qualityOfService`。高 QoS operation 依赖低 QoS operation 时，要么调整依赖工作 QoS，要么让结果提前准备好。
- 不要为“保险”把所有队列都设为 `USER_INTERACTIVE`；这会挤占主线程、动画和系统服务。

如果遇到间歇性卡顿，结合 Time Profiler、System Trace 或线程栈看主线程是否在等锁、semaphore、`dispatch_sync`、`performBlockAndWait:` 或某个低 QoS 队列。

## GCD 线程爆炸

GCD 适合派发小块异步工作，不适合把大量阻塞任务无限丢进 global queue。下面这类代码会让 libdispatch 看到大量线程被阻塞，从而继续补线程，造成 CPU 抖动、内存上涨和调度成本增加：

```objc
for (NSURL *url in urls) {
    dispatch_async(dispatch_get_global_queue(QOS_CLASS_DEFAULT, 0), ^{
        NSData *data = [NSData dataWithContentsOfURL:url];
        dispatch_semaphore_wait(self.parseSemaphore, DISPATCH_TIME_FOREVER);
        [self parseData:data];
        dispatch_semaphore_signal(self.parseSemaphore);
    });
}
```

治理方式：

- IO 和网络优先使用 `NSURLSession`、数据库自己的队列或专门的串行/有限并发队列，不要在 global queue 上做无界同步阻塞。
- 批量 CPU 工作用 `NSOperationQueue.maxConcurrentOperationCount`、有限 worker 队列或分页分批处理。
- 不要在每个对象里创建私有 concurrent queue；共享 subsystem queue，并用 label 命名，方便 Instruments 识别。
- `dispatch_apply` 不要直接跑在主线程，也不要用于每个迭代都会阻塞的任务。
- semaphore 更适合作为短边界限流；如果大量任务都在 wait，说明并发模型需要改成有限队列或异步背压。

## 异步结果时序

搜索、筛选、分页、图片加载等场景要防旧结果覆盖新状态。常用做法是 generation token：

```objc
@property (nonatomic, assign) NSUInteger requestGeneration;

- (void)reloadWithQuery:(NSString *)query {
    self.requestGeneration += 1;
    NSUInteger generation = self.requestGeneration;

    __weak typeof(self) weakSelf = self;
    [self.service search:query completion:^(NSArray<Item *> *items, NSError *error) {
        dispatch_async(dispatch_get_main_queue(), ^{
            __strong typeof(weakSelf) self = weakSelf;
            if (!self || generation != self.requestGeneration) {
                return;
            }
            self.items = items;
            [self.tableView reloadData];
        });
    }];
}
```

列表 cell 图片加载则优先使用稳定 model identifier，而不是 indexPath。

## 取消语义

取消要贯穿整个链路：

- 取消网络 task。
- 后台解析前检查 cancellation。
- 回主线程前检查 owner 是否存在、generation 是否仍匹配。
- 页面销毁时取消页面拥有的任务。

```objc
- (void)cancelLoading {
    [self.dataTask cancel];
    self.dataTask = nil;
    self.requestGeneration += 1;
}
```

不要只依赖 weak self；它不能取消已经占用 CPU、网络或 IO 的工作。

## NSOperation

如果项目已经使用 `NSOperationQueue`，优先沿用：

- 用 dependency 表达任务顺序。
- 给 operation 命名，便于 Instruments 和日志定位。
- 异步 operation 必须正确维护 `isExecuting` / `isFinished` 的 KVO。
- completion 中检查 `isCancelled`。
- 避免 operation 内再无限套 GCD，导致取消和依赖失效。

## 回调队列契约

API 要明确 completion 在哪个队列调用。面向 UI 的 manager 可以保证主队列；底层 service 可以保持后台队列，但要写清楚。

```objc
typedef void (^ItemsCompletion)(NSArray<Item *> * _Nullable items, NSError * _Nullable error);

- (void)loadItemsWithCompletion:(ItemsCompletion)completion {
    [self loadItemsOnQueue:self.callbackQueue completion:completion];
}
```

不要让调用方猜 completion 队列；这会把线程 bug 扩散到每个调用点。

## 审查清单

- 是否把 `atomic` 当成线程安全方案？
- mutable collection 是否只在受控队列/锁内读写？
- UI 是否只在主线程更新，且没有主线程 `dispatch_sync`？
- 是否存在串行队列内部重入 `dispatch_sync` 到同一队列？
- 高 QoS 队列或主线程是否同步等待低 QoS 队列、锁、semaphore 或 operation？
- 是否仍在使用 `OSSpinLock`，或持锁期间执行外部回调、IO、数据库和同步派发？
- 是否把大量阻塞任务无界丢到 global queue，造成 GCD 线程膨胀？
- 多个异步结果是否有 generation/model identifier 防旧结果覆盖？
- 取消是否覆盖网络、解析、回调和 UI 更新？
- API completion 队列是否明确且一致？
- NSOperation 的状态和取消是否 KVO-compliant？

## 验证方式

并发问题不要只靠代码搜索下结论。先用静态扫描找线索，再按症状选择工具确认：

- Main Thread Checker：确认 UIKit、Core Animation 和部分主线程限定 API 是否被后台线程调用。
- Thread Sanitizer：在可复现路径上查 data race、锁顺序问题和未保护共享状态；它会放慢运行，适合 Debug 和自动化场景，不适合作为线上判断依据。
- Time Profiler / System Trace：查看主线程是否卡在锁、semaphore、`dispatch_sync`、`performBlockAndWait:`、数据库或低 QoS 队列；System Trace 更适合看线程数量、唤醒和调度。
- 线程栈与队列 label：给自有队列设置清晰 label，卡顿或死锁时抓取所有线程栈，确认等待链路和持锁/持队列的一端。
- 压力测试：快速搜索、快速进出页面、快速滚动、批量请求、弱网、取消后立即重新发起，验证 generation token、取消和共享状态边界。
- 日志与断言：Debug 下对关键状态队列使用 `dispatch_get_specific` 断言；对 completion 队列、request generation、取消状态和 owner 生命周期打轻量日志。
